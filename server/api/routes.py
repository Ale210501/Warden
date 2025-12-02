"""server.api.routes

API routes for packet reception, alerts, and data queries.
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging
from pathlib import Path
import sys

# Add parent to path
sys.path.append(str(Path(__file__).parent.parent.parent))
from shared.models import NetworkPacket, Alert, HoneypotEvent
from server.ai.anomaly_detector import AnomalyDetector

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize AI detector
detector = AnomalyDetector()


@router.post("/packets")
async def receive_packet(packet: Dict[str, Any]):
    """
    Receive network packet from Raspberry Pi
    Analyze with AI and generate alert if malicious
    """
    try:
        logger.info(f"Received packet from {packet.get('id_orig_h')}")
        
        # Run AI detection
        alert = detector.detect(packet)
        
        if alert:
            logger.warning(f"Malicious traffic detected: {alert['description']}")
            
            # Blocca l'IP sorgente tramite API firewall
            src_ip = alert.get('source_ip')
            if src_ip and src_ip not in ['unknown', '0.0.0.0']:
                try:
                    logger.info(f"Blocking malicious IP: {src_ip}")
                    import requests
                    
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
            return {"status": "alert", "alert": alert}
        
        return {"status": "ok"}
    except Exception as e:
        logger.error(f"Error processing packet: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/honeypot")
async def receive_honeypot_event(event: Dict[str, Any]):
    """
    Receive honeypot event from Raspberry Pi
    Log and potentially block source IP
    """
    try:
        logger.info(f"Honeypot event: {event.get('event_type')} from {event.get('src_ip')}")
        
        # TODO: Save to database
        # TODO: Check if IP should be blocked
        # TODO: Send notification via N8N
        
        return {"status": "ok", "action": "logged"}
    except Exception as e:
        logger.error(f"Error processing honeypot event: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/alerts")
async def get_alerts(
    limit: int = 100,
    severity: Optional[str] = None,
    status: Optional[str] = None
):
    """
    Get list of alerts with optional filters
    """
    try:
        # TODO: Load from database instead of JSON file
        import json
        alert_log_path = Path(__file__).parent.parent.parent / 'data' / 'alert_log.json'
        
        if not alert_log_path.exists():
            return []
        
        with open(alert_log_path, 'r') as f:
            alerts = json.load(f)
        
        # Apply filters
        if severity:
            alerts = [a for a in alerts if a.get('severity') == severity]
        if status:
            alerts = [a for a in alerts if a.get('status') == status]
        
        # Limit results
        alerts = alerts[-limit:]
        
        return alerts
    except Exception as e:
        logger.error(f"Error fetching alerts: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/statistics")
async def get_statistics():
    """
    Get network traffic statistics
    """
    try:
        # TODO: Calculate real statistics from database
        return {
            "total_packets": 0,
            "total_alerts": 0,
            "active_devices": 0,
            "blocked_ips": 0
        }
    except Exception as e:
        logger.error(f"Error fetching statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/devices")
async def get_devices():
    """
    Get list of connected devices
    """
    try:
        # TODO: Load from database
        return []
    except Exception as e:
        logger.error(f"Error fetching devices: {e}")
        raise HTTPException(status_code=500, detail=str(e))
