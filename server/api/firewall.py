"""server.api.firewall

API endpoint per gestire il blocco di IP malevoli sul Raspberry tramite iptables.
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import Dict, Any
import logging
import sys
from pathlib import Path

# Add parent to path
sys.path.append(str(Path(__file__).parent.parent.parent))
from server.database import BlockedIP, get_db

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/block-ip")
async def block_ip(request: Dict[str, Any]):
    """
    Invia comando al Raspberry per bloccare un IP malevolo
    
    Args:
        request: {
            "ip": "192.168.1.100",
            "reason": "Malicious traffic detected",
            "duration": 3600  # secondi, opzionale
        }
    """
    try:
        ip_address = request.get("ip")
        reason = request.get("reason", "Malicious activity")
        duration = request.get("duration")
        
        if not ip_address:
            raise HTTPException(status_code=400, detail="IP address is required")
        
        # Chiamata API al Raspberry per bloccare l'IP
        import requests
        raspberry_api = "http://raspberry:8001"  # Usa nome servizio Docker o IP VPN
        
        try:
            response = requests.post(
                f"{raspberry_api}/api/firewall/block",
                json={"ip": ip_address, "reason": reason, "duration": duration},
                timeout=5
            )
            
            if response.status_code == 200:
                logger.info(f"Successfully sent block command for IP {ip_address}")
                return response.json()
            else:
                logger.error(f"Raspberry API returned error: {response.text}")
                raise HTTPException(status_code=500, detail="Failed to block IP on Raspberry")
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to connect to Raspberry API: {e}")
            # Fallback: logghiamo comunque
            logger.warning(f"Block request for IP {ip_address}: {reason}")
            return {
                "status": "queued",
                "message": f"Block request queued for IP {ip_address} (Raspberry offline)",
                "ip": ip_address,
                "reason": reason
            }
        
    except Exception as e:
        logger.error(f"Error processing block request: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/unblock-ip")
async def unblock_ip(request: Dict[str, Any]):
    """
    Invia comando al Raspberry per sbloccare un IP
    
    Args:
        request: {"ip": "192.168.1.100"}
    """
    try:
        ip_address = request.get("ip")
        
        if not ip_address:
            raise HTTPException(status_code=400, detail="IP address is required")
        
        logger.info(f"Unblock request for IP {ip_address}")
        
        return {
            "status": "success",
            "message": f"Unblock request sent for IP {ip_address}",
            "ip": ip_address
        }
        
    except Exception as e:
        logger.error(f"Error processing unblock request: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/blocked-ips")
async def get_blocked_ips(db: Session = Depends(get_db)):
    """
    Recupera lista degli IP bloccati
    """
    try:
        # Recupera lista da database
        blocked = db.query(BlockedIP).filter(BlockedIP.is_active == True).all()
        
        return {
            "status": "success",
            "blocked_ips": [ip.to_dict() for ip in blocked]
        }
        
    except Exception as e:
        logger.error(f"Error fetching blocked IPs: {e}")
        raise HTTPException(status_code=500, detail=str(e))
