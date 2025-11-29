"""raspberry.wireguard.wireguard_manager

WireGuard VPN Manager for Raspberry Pi
Manages the WireGuard connection to the server and routes traffic through the VPN.
"""

import subprocess
import logging
import time
from pathlib import Path
from typing import Optional
import yaml

class WireGuardManager:
    """Manages WireGuard VPN connection"""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize WireGuard manager
        Args:
            config_path: Path to WireGuard config file (wg0.conf)
        """
        if config_path is None:
            config_path = Path(__file__).parent / "wg-client.conf"
        
        self.config_path = Path(config_path)
        self.interface = "wg0"
        self.logger = logging.getLogger(__name__)
        
    def is_connected(self) -> bool:
        """Check if WireGuard tunnel is active"""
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
        """Start WireGuard tunnel"""
        try:
            if self.is_connected():
                self.logger.info("WireGuard is already connected")
                return True
            
            self.logger.info("Starting WireGuard tunnel...")
            
            # Copy config to /etc/wireguard if needed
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
            
            # Start WireGuard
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
        """Stop WireGuard tunnel"""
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
        """Restart WireGuard tunnel"""
        self.stop()
        time.sleep(2)
        return self.start()
    
    def get_status(self) -> dict:
        """Get detailed WireGuard status"""
        try:
            result = subprocess.run(
                ["sudo", "wg", "show", self.interface],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode != 0:
                return {"connected": False, "error": "Not connected"}
            
            # Parse output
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
        """Ensure WireGuard is connected, start if not"""
        if not self.is_connected():
            self.logger.warning("WireGuard not connected, attempting to start...")
            return self.start()
        return True


def setup_wireguard() -> bool:
    """Setup WireGuard on Raspberry Pi (run once)"""
    logger = logging.getLogger(__name__)
    
    try:
        # Check if WireGuard is installed
        result = subprocess.run(
            ["which", "wg"],
            capture_output=True,
            timeout=5
        )
        
        if result.returncode != 0:
            logger.info("Installing WireGuard...")
            subprocess.run(
                ["sudo", "apt-get", "update"],
                check=True
            )
            subprocess.run(
                ["sudo", "apt-get", "install", "-y", "wireguard", "wireguard-tools"],
                check=True
            )
            logger.info("WireGuard installed successfully")
        else:
            logger.info("WireGuard is already installed")
        
        # Enable IP forwarding
        logger.info("Enabling IP forwarding...")
        subprocess.run(
            ["sudo", "sysctl", "-w", "net.ipv4.ip_forward=1"],
            check=True
        )
        
        # Make it persistent
        sysctl_conf = Path("/etc/sysctl.conf")
        with open(sysctl_conf, "r") as f:
            content = f.read()
        
        if "net.ipv4.ip_forward=1" not in content:
            with open(sysctl_conf, "a") as f:
                f.write("\n# Enable IP forwarding for WireGuard\n")
                f.write("net.ipv4.ip_forward=1\n")
        
        logger.info("WireGuard setup completed")
        return True
        
    except Exception as e:
        logger.error(f"Error setting up WireGuard: {e}")
        return False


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
        elif command == "setup":
            setup_wireguard()
        else:
            print("Usage: python wireguard_manager.py [start|stop|restart|status|setup]")
    else:
        # Default: check status
        manager = WireGuardManager()
        status = manager.get_status()
        print(f"WireGuard Status: {status}")
