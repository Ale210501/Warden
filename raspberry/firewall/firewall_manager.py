"""raspberry.firewall.firewall_manager

Gestisce il blocco/sblocco di IP tramite iptables sul Raspberry Pi.
"""

import subprocess
import logging
import json
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class FirewallManager:
    """Gestisce regole iptables per blocco IP"""
    
    def __init__(self, blocked_ips_file: str = None):
        if blocked_ips_file is None:
            blocked_ips_file = Path(__file__).parent.parent.parent / "data" / "blocked_ips.json"
        
        self.blocked_ips_file = Path(blocked_ips_file)
        self.blocked_ips_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Inizializza file se non esiste
        if not self.blocked_ips_file.exists():
            self._save_blocked_ips({})
    
    def _load_blocked_ips(self) -> Dict:
        """Carica lista IP bloccati da file"""
        try:
            with open(self.blocked_ips_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading blocked IPs: {e}")
            return {}
    
    def _save_blocked_ips(self, blocked_ips: Dict):
        """Salva lista IP bloccati su file"""
        try:
            with open(self.blocked_ips_file, 'w') as f:
                json.dump(blocked_ips, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving blocked IPs: {e}")
    
    def _run_iptables(self, args: List[str]) -> bool:
        """Esegue comando iptables"""
        try:
            cmd = ["sudo", "iptables"] + args
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode != 0:
                logger.error(f"iptables command failed: {result.stderr}")
                return False
            
            return True
        except subprocess.TimeoutExpired:
            logger.error("iptables command timed out")
            return False
        except Exception as e:
            logger.error(f"Error running iptables: {e}")
            return False
    
    def block_ip(self, ip_address: str, reason: str = "Malicious activity", 
                 duration: Optional[int] = None) -> bool:
        """
        Blocca un IP usando iptables
        
        Args:
            ip_address: IP da bloccare
            reason: Motivo del blocco
            duration: Durata in secondi (None = permanente)
            
        Returns:
            True se successo
        """
        try:
            # Verifica se già bloccato
            blocked_ips = self._load_blocked_ips()
            if ip_address in blocked_ips:
                logger.info(f"IP {ip_address} already blocked")
                return True
            
            # Aggiungi regola iptables per bloccare l'IP
            success = self._run_iptables([
                "-I", "INPUT",
                "-s", ip_address,
                "-j", "DROP"
            ])
            
            if not success:
                return False
            
            # Aggiungi anche per il FORWARD (per traffico che attraversa il firewall)
            self._run_iptables([
                "-I", "FORWARD",
                "-s", ip_address,
                "-j", "DROP"
            ])
            
            # Salva info sul blocco
            blocked_ips[ip_address] = {
                "reason": reason,
                "blocked_at": datetime.now().isoformat(),
                "duration": duration,
                "expires_at": (datetime.now() + timedelta(seconds=duration)).isoformat() if duration else None
            }
            self._save_blocked_ips(blocked_ips)
            
            logger.info(f"Blocked IP {ip_address} - {reason}")
            return True
            
        except Exception as e:
            logger.error(f"Error blocking IP {ip_address}: {e}")
            return False
    
    def unblock_ip(self, ip_address: str) -> bool:
        """
        Sblocca un IP
        
        Args:
            ip_address: IP da sbloccare
            
        Returns:
            True se successo
        """
        try:
            # Rimuovi regola da INPUT
            success = self._run_iptables([
                "-D", "INPUT",
                "-s", ip_address,
                "-j", "DROP"
            ])
            
            # Rimuovi regola da FORWARD
            self._run_iptables([
                "-D", "FORWARD",
                "-s", ip_address,
                "-j", "DROP"
            ])
            
            # Rimuovi da lista
            blocked_ips = self._load_blocked_ips()
            if ip_address in blocked_ips:
                del blocked_ips[ip_address]
                self._save_blocked_ips(blocked_ips)
            
            logger.info(f"Unblocked IP {ip_address}")
            return True
            
        except Exception as e:
            logger.error(f"Error unblocking IP {ip_address}: {e}")
            return False
    
    def get_blocked_ips(self) -> Dict:
        """Recupera lista IP bloccati"""
        return self._load_blocked_ips()
    
    def cleanup_expired(self):
        """Rimuove IP il cui blocco è scaduto"""
        blocked_ips = self._load_blocked_ips()
        now = datetime.now()
        
        expired = []
        for ip, info in blocked_ips.items():
            if info.get("expires_at"):
                expires = datetime.fromisoformat(info["expires_at"])
                if now >= expires:
                    expired.append(ip)
        
        for ip in expired:
            logger.info(f"Block expired for {ip}, removing...")
            self.unblock_ip(ip)
    
    def is_blocked(self, ip_address: str) -> bool:
        """Verifica se un IP è bloccato"""
        blocked_ips = self._load_blocked_ips()
        return ip_address in blocked_ips


# Singleton instance
_firewall_manager = None

def get_firewall_manager() -> FirewallManager:
    """Get firewall manager singleton"""
    global _firewall_manager
    if _firewall_manager is None:
        _firewall_manager = FirewallManager()
    return _firewall_manager
