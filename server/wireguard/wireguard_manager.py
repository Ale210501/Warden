"""server.wireguard.wireguard_manager

WireGuard VPN Manager for Warden Server
Manages the WireGuard connection and peers.
"""

import subprocess
import logging
import time
from pathlib import Path
from typing import Optional

class WireGuardManager:
    """Manages WireGuard VPN connection on server"""
    
    def __init__(self, config_path: Optional[str] = None):
        if config_path is None:
            config_path = Path(__file__).parent / "wg-server.conf"
        self.config_path = Path(config_path)
        self.interface = "wg0"
        self.logger = logging.getLogger(__name__)
    
    def is_connected(self) -> bool:
        try:
            result = subprocess.run(
                ["sudo", "wg", "show", self.interface],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except Exception as e:
            self.logger.error(f"Error checking WireGuard status: {e}")
            return False
    
    def start(self) -> bool:
        try:
            if self.is_connected():
                self.logger.info("WireGuard is already connected")
                return True
            self.logger.info("Starting WireGuard tunnel...")
            system_config = Path(f"/etc/wireguard/{self.interface}.conf")
            if not system_config.exists():
                subprocess.run(
                    ["sudo", "cp", str(self.config_path), str(system_config)],
                    check=True
                )
                subprocess.run(
                    ["sudo", "chmod", "600", str(system_config)],
                    check=True
                )
            result = subprocess.run(
                ["sudo", "wg-quick", "up", self.interface],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                self.logger.info("WireGuard tunnel started successfully")
                return True
            else:
                self.logger.error(f"Failed to start WireGuard: {result.stderr}")
                return False
        except Exception as e:
            self.logger.error(f"Error starting WireGuard: {e}")
            return False
    
    def stop(self) -> bool:
        try:
            if not self.is_connected():
                self.logger.info("WireGuard is not connected")
                return True
            self.logger.info("Stopping WireGuard tunnel...")
            result = subprocess.run(
                ["sudo", "wg-quick", "down", self.interface],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                self.logger.info("WireGuard tunnel stopped successfully")
                return True
            else:
                self.logger.error(f"Failed to stop WireGuard: {result.stderr}")
                return False
        except Exception as e:
            self.logger.error(f"Error stopping WireGuard: {e}")
            return False
    
    def restart(self) -> bool:
        self.stop()
        time.sleep(2)
        return self.start()
    
    def get_status(self) -> dict:
        try:
            result = subprocess.run(
                ["sudo", "wg", "show", self.interface],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode != 0:
                return {"connected": False, "error": "Not connected"}
            output = result.stdout
            status = {
                "connected": True,
                "interface": self.interface,
                "details": output
            }
            return status
        except Exception as e:
            return {"connected": False, "error": str(e)}
    
    def ensure_connection(self) -> bool:
        if not self.is_connected():
            self.logger.warning("WireGuard not connected, attempting to start...")
            return self.start()
        return True

if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    import sys
    if len(sys.argv) > 1:
        command = sys.argv[1]
        manager = WireGuardManager()
        if command == "start":
            manager.start()
        elif command == "stop":
            manager.stop()
        elif command == "restart":
            manager.restart()
        elif command == "status":
            status = manager.get_status()
            print(status)
        else:
            print("Usage: python wireguard_manager.py [start|stop|restart|status]")
    else:
        manager = WireGuardManager()
        status = manager.get_status()
        print(f"WireGuard Status: {status}")
