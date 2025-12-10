"""server.api.routes

API routes for packet reception, alerts, and data queries.
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func
import logging
from pathlib import Path
import sys

# Add parent to path
sys.path.append(str(Path(__file__).parent.parent.parent))
from shared.models import NetworkPacket, Alert, HoneypotEvent
from server.ai.anomaly_detector import AnomalyDetector
from server.database import Packet, Alert as AlertModel, BlockedIP, get_db

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize AI detector
detector = AnomalyDetector()


@router.post("/packets")
async def receive_packet(packet: Dict[str, Any], db: Session = Depends(get_db)):
    """
    Receive network packet from Raspberry Pi
    Analyze with AI and generate alert if malicious
    """
    try:
        logger.info(f"Received packet from {packet.get('src_ip')}")
        
        # Save packet to database
        db_packet = Packet(
            src_ip=packet.get('src_ip', 'unknown'),
            dst_ip=packet.get('dst_ip', 'unknown'),
            protocol=packet.get('protocol', 'TCP'),
            src_port=packet.get('src_port'),
            dst_port=packet.get('dst_port'),
            length=packet.get('length', 0),
            flags=packet.get('flags', ''),
            info=packet.get('info', ''),
            timestamp=datetime.fromisoformat(packet.get('timestamp')) if packet.get('timestamp') else datetime.utcnow()
        )
        
        # Run AI detection
        alert = detector.detect(packet)
        
        if alert:
            logger.warning(f"Malicious traffic detected: {alert['description']}")
            
            # Mark packet as malicious
            db_packet.is_malicious = True
            db_packet.prediction_score = alert.get('confidence', 0.0)
            
            # Save alert to database
            db_alert = AlertModel(
                source_ip=alert.get('source_ip', 'unknown'),
                dest_ip=alert.get('dest_ip'),
                description=alert['description'],
                severity=alert.get('severity', 'medium'),
                timestamp=datetime.utcnow(),
                action_taken='notified'
            )
            db.add(db_alert)
            
            # Blocca l'IP sorgente tramite API firewall
            src_ip = alert.get('source_ip')
            if src_ip and src_ip not in ['unknown', '0.0.0.0']:
                try:
                    logger.info(f"Blocking malicious IP: {src_ip}")
                    import requests
                    
                    # Add to blocked IPs in database
                    blocked_ip = BlockedIP(
                        ip_address=src_ip,
                        reason=alert['description'],
                        blocked_at=datetime.utcnow(),
                        is_active=True
                    )
                    db.add(blocked_ip)
                    
                    # Chiamata all'endpoint firewall interno
                    firewall_url = "http://localhost:8000/api/firewall/block-ip"
                    requests.post(
                        firewall_url,
                        json={
                            "ip": src_ip,
                            "reason": alert['description'],
                            "duration": 3600  # Blocco di 1 ora
                        },
                        timeout=5
                    )
                    db_alert.action_taken = 'blocked'
                except Exception as e:
                    logger.error(f"Error blocking IP {src_ip}: {e}")
            
            # Invio notifica a n8n tramite webhook
            import requests
            try:
                n8n_url = "http://localhost:5678/webhook/send-alert"
                requests.post(n8n_url, json=alert, timeout=5)
                logger.info("Alert inviato a n8n")
            except Exception as e:
                logger.error(f"Errore invio alert a n8n: {e}")
        
        # Save packet
        db.add(db_packet)
        db.commit()
        
        if alert:
            return {"status": "alert", "alert": alert}
        return {"status": "ok"}
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error processing packet: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/honeypot")
async def receive_honeypot_event(event: Dict[str, Any], db: Session = Depends(get_db)):
    """
    Receive honeypot event from Raspberry Pi
    Log and potentially block source IP
    """
    try:
        logger.info(f"Honeypot event: {event.get('event_type')} from {event.get('src_ip')}")
        
        # Save as alert in database
        db_alert = AlertModel(
            source_ip=event.get('src_ip', 'unknown'),
            dest_ip=event.get('dst_ip'),
            description=f"Honeypot {event.get('event_type')}: {event.get('details', '')}",
            severity='high',  # Honeypot events are always suspicious
            timestamp=datetime.utcnow(),
            action_taken='logged'
        )
        db.add(db_alert)
        db.commit()
        
        return {"status": "ok", "action": "logged"}
    except Exception as e:
        db.rollback()
        logger.error(f"Error processing honeypot event: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/alerts")
async def get_alerts(
    limit: int = 100,
    severity: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Get list of alerts with optional filters
    """
    try:
        # Load from database
        query = db.query(AlertModel)
        
        # Apply filters
        if severity:
            query = query.filter(AlertModel.severity == severity)
        if status:
            if status == 'resolved':
                query = query.filter(AlertModel.resolved == True)
            else:
                query = query.filter(AlertModel.resolved == False)
        
        # Order by timestamp desc and limit
        alerts = query.order_by(AlertModel.timestamp.desc()).limit(limit).all()
        
        return [alert.to_dict() for alert in alerts]
    except Exception as e:
        logger.error(f"Error fetching alerts: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/statistics")
async def get_statistics(db: Session = Depends(get_db)):
    """
    Get network traffic statistics
    """
    try:
        # Calculate real statistics from database
        total_packets = db.query(Packet).count()
        total_alerts = db.query(AlertModel).count()
        malicious_packets = db.query(Packet).filter(Packet.is_malicious == True).count()
        blocked_ips = db.query(BlockedIP).filter(BlockedIP.is_active == True).count()
        
        # Unique devices (unique source IPs in last 24 hours)
        from sqlalchemy import func
        from datetime import timedelta
        yesterday = datetime.utcnow() - timedelta(days=1)
        active_devices = db.query(func.count(func.distinct(Packet.src_ip)))\
            .filter(Packet.timestamp >= yesterday)\
            .scalar()
        
        return {
            "total_packets": total_packets,
            "total_alerts": total_alerts,
            "malicious_packets": malicious_packets,
            "active_devices": active_devices or 0,
            "blocked_ips": blocked_ips
        }
    except Exception as e:
        logger.error(f"Error fetching statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/devices")
async def get_devices(db: Session = Depends(get_db)):
    """
    Get list of connected devices
    """
    try:
        # Get unique devices from packets in last 24 hours
        from datetime import timedelta
        yesterday = datetime.utcnow() - timedelta(days=1)
        
        devices = db.query(
            Packet.src_ip,
            func.count(Packet.id).label('packet_count'),
            func.max(Packet.timestamp).label('last_seen')
        ).filter(
            Packet.timestamp >= yesterday
        ).group_by(
            Packet.src_ip
        ).all()
        
        return [
            {
                "ip": device.src_ip,
                "packet_count": device.packet_count,
                "last_seen": device.last_seen.isoformat() if device.last_seen else None
            }
            for device in devices
        ]
    except Exception as e:
        logger.error(f"Error fetching devices: {e}")
        raise HTTPException(status_code=500, detail=str(e))
