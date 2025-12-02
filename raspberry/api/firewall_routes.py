"""raspberry.api.firewall_routes

API routes per ricevere comandi di blocco/sblocco IP dal server.
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any
import logging
import sys
from pathlib import Path

# Add parent to path
sys.path.append(str(Path(__file__).parent.parent.parent))
from raspberry.firewall import get_firewall_manager

router = APIRouter()
logger = logging.getLogger(__name__)

# Get firewall manager instance
firewall = get_firewall_manager()


@router.post("/block")
async def block_ip(request: Dict[str, Any]):
    """
    Blocca un IP usando iptables
    
    Body: {
        "ip": "192.168.1.100",
        "reason": "Malicious traffic",
        "duration": 3600  # opzionale, in secondi
    }
    """
    try:
        ip_address = request.get("ip")
        reason = request.get("reason", "Malicious activity")
        duration = request.get("duration")
        
        if not ip_address:
            raise HTTPException(status_code=400, detail="IP address required")
        
        success = firewall.block_ip(ip_address, reason, duration)
        
        if success:
            return {
                "status": "success",
                "message": f"IP {ip_address} blocked",
                "ip": ip_address,
                "reason": reason
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to block IP")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in block_ip: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/unblock")
async def unblock_ip(request: Dict[str, Any]):
    """
    Sblocca un IP
    
    Body: {"ip": "192.168.1.100"}
    """
    try:
        ip_address = request.get("ip")
        
        if not ip_address:
            raise HTTPException(status_code=400, detail="IP address required")
        
        success = firewall.unblock_ip(ip_address)
        
        if success:
            return {
                "status": "success",
                "message": f"IP {ip_address} unblocked",
                "ip": ip_address
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to unblock IP")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in unblock_ip: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/blocked-ips")
async def get_blocked_ips():
    """Recupera lista IP bloccati"""
    try:
        blocked = firewall.get_blocked_ips()
        return {
            "status": "success",
            "blocked_ips": blocked,
            "count": len(blocked)
        }
    except Exception as e:
        logger.error(f"Error in get_blocked_ips: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/is-blocked/{ip}")
async def is_ip_blocked(ip: str):
    """Verifica se un IP è bloccato"""
    try:
        blocked = firewall.is_blocked(ip)
        return {
            "ip": ip,
            "is_blocked": blocked
        }
    except Exception as e:
        logger.error(f"Error checking IP {ip}: {e}")
        raise HTTPException(status_code=500, detail=str(e))
