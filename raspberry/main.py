"""raspberry.main

Main entry point for Raspberry Pi Warden agent.
Manages WireGuard connection, packet sniffing, and honeypot services.
"""

import sys
import logging
import signal
import time
from pathlib import Path
from typing import Optional
import yaml
import threading

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from raspberry.wireguard.wireguard_manager import WireGuardManager
from raspberry.sniffer.sniffer import NetworkSniffer
# from raspberry.honeypot.honeypot import start as start_honeypot
from raspberry.honeypot.proxy_honeypot import start as start_honeypot  # Usa proxy per forward a T-Pot
from raspberry.firewall import get_firewall_manager
from raspberry.api import router as firewall_router

# Get config path early for logging setup
_config_path = Path(__file__).parent / "config" / "raspberry_settings.yaml"
try:
    with open(_config_path, 'r') as f:
        _config = yaml.safe_load(f)
    _log_file = _config.get('logging', {}).get('file', 'logs/raspberry.log')
except:
    _log_file = 'logs/raspberry.log'

# Ensure log directory exists
_log_path = Path(_log_file)
if not _log_path.is_absolute():
    _log_path = Path(__file__).parent / _log_path
_log_path.parent.mkdir(parents=True, exist_ok=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(str(_log_path)),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class WardenRaspberry:
    """Main Warden application for Raspberry Pi"""
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize Warden Raspberry application"""
        if config_path is None:
            config_path = Path(__file__).parent / "config" / "raspberry_settings.yaml"
        
        self.config_path = Path(config_path)
        self.config = self._load_config()
        
        # Initialize components
        self.wg_manager = WireGuardManager()
        self.firewall = get_firewall_manager()
        self.sniffer: Optional[NetworkSniffer] = None
        self.honeypot_thread: Optional[threading.Thread] = None
        self.api_thread: Optional[threading.Thread] = None
        
        self.running = False
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _load_config(self) -> dict:
        """Load configuration from YAML file"""
        try:
            with open(self.config_path, 'r') as f:
                config = yaml.safe_load(f)
            logger.info(f"Configuration loaded from {self.config_path}")
            return config
        except Exception as e:
            logger.error(f"Failed to load configuration: {e}")
            return {}
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logger.info(f"Received signal {signum}, shutting down...")
        self.stop()
        sys.exit(0)
    
    def start_wireguard(self) -> bool:
        """Start WireGuard VPN connection"""
        logger.info("Starting WireGuard VPN...")
        
        if self.wg_manager.is_connected():
            logger.info("WireGuard already connected")
            return True
        
        success = self.wg_manager.start()
        if success:
            logger.info("WireGuard VPN connected successfully")
            
            # Wait a bit for the tunnel to stabilize
            time.sleep(2)
            
            # Verify connection
            if not self.wg_manager.is_connected():
                logger.error("WireGuard failed to establish connection")
                return False
            
            return True
        else:
            logger.error("Failed to start WireGuard VPN")
            return False
    
    def start_sniffer(self) -> bool:
        """Start network packet sniffer"""
        logger.info("Starting network sniffer...")
        
        try:
            interface = self.config.get('network', {}).get('interface', 'eth0')
            server_url = self.config.get('server', {}).get('api_url')
            
            self.sniffer = NetworkSniffer(
                interface=interface,
                server_url=server_url
            )
            
            # Start sniffer in a separate thread
            sniffer_thread = threading.Thread(
                target=self.sniffer.start_sniffing,
                daemon=True
            )
            sniffer_thread.start()
            
            logger.info(f"Network sniffer started on interface {interface}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start sniffer: {e}")
            return False
    
    def start_honeypot_service(self) -> bool:
        """Start honeypot services"""
        logger.info("Starting honeypot services...")
        
        try:
            honeypot_enabled = self.config.get('honeypot', {}).get('enabled', True)
            
            if not honeypot_enabled:
                logger.info("Honeypot is disabled in configuration")
                return True
            
            # Start honeypot in a separate thread
            self.honeypot_thread = threading.Thread(
                target=start_honeypot,
                daemon=True
            )
            self.honeypot_thread.start()
            
            logger.info("Honeypot services started")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start honeypot: {e}")
            return False
    
    def start_api_server(self) -> bool:
        """Start API server for receiving firewall commands"""
        logger.info("Starting API server...")
        
        try:
            from fastapi import FastAPI
            import uvicorn
            
            api_app = FastAPI(title="Raspberry Warden API")
            api_app.include_router(firewall_router, prefix="/api/firewall", tags=["firewall"])
            
            def run_api():
                uvicorn.run(api_app, host="0.0.0.0", port=8001, log_level="info")
            
            self.api_thread = threading.Thread(target=run_api, daemon=True)
            self.api_thread.start()
            
            logger.info("API server started on port 8001")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start API server: {e}")
            return False
    
    def monitor_connection(self):
        """Monitor WireGuard connection and restart if needed"""
        while self.running:
            time.sleep(30)  # Check every 30 seconds
            
            if not self.wg_manager.is_connected():
                logger.warning("WireGuard connection lost, attempting to reconnect...")
                self.wg_manager.restart()
            
    def start(self):
        """Start all Warden services"""
        logger.info("=" * 60)
        logger.info("Starting Warden Raspberry Pi Agent")
        logger.info("=" * 60)
        
        self.running = True
        
        # 1. Start WireGuard VPN (opzionale)
        vpn_required = self.config.get('wireguard', {}).get('required', False)
        if vpn_required:
            if not self.start_wireguard():
                logger.error("Cannot start without VPN connection. Exiting.")
                return False
        else:
            logger.info("WireGuard VPN is optional, skipping...")
        
        # 2. Start packet sniffer
        if not self.start_sniffer():
            logger.warning("Failed to start sniffer, continuing without it")
        
        # 3. Start honeypot
        if not self.start_honeypot_service():
            logger.warning("Failed to start honeypot, continuing without it")
        
        # 4. Start API server for firewall commands
        if not self.start_api_server():
            logger.warning("Failed to start API server, continuing without it")
        
        # 5. Start connection monitor
        monitor_thread = threading.Thread(
            target=self.monitor_connection,
            daemon=True
        )
        monitor_thread.start()
        
        logger.info("=" * 60)
        logger.info("Warden Raspberry Pi Agent is running")
        logger.info("Press Ctrl+C to stop")
        logger.info("=" * 60)
        
        # Keep main thread alive
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()
        
        return True
    
    def stop(self):
        """Stop all Warden services"""
        logger.info("Stopping Warden services...")
        
        self.running = False
        
        # Stop WireGuard (optional - you might want to keep it running)
        # self.wg_manager.stop()
        
        logger.info("Warden services stopped")
    
    def status(self) -> dict:
        """Get status of all services"""
        wg_status = self.wg_manager.get_status()
        
        return {
            "wireguard": wg_status,
            "sniffer": "running" if self.sniffer else "stopped",
            "honeypot": "running" if self.honeypot_thread and self.honeypot_thread.is_alive() else "stopped",
            "overall": "running" if self.running else "stopped"
        }


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Warden Raspberry Pi Agent')
    parser.add_argument(
        '--config',
        type=str,
        help='Path to configuration file',
        default=None
    )
    parser.add_argument(
        '--status',
        action='store_true',
        help='Show status and exit'
    )
    
    args = parser.parse_args()
    
    warden = WardenRaspberry(config_path=args.config)
    
    if args.status:
        status = warden.status()
        print("\nWarden Raspberry Status:")
        print("-" * 40)
        for component, state in status.items():
            print(f"{component}: {state}")
        return
    
    # Start the application
    warden.start()


if __name__ == "__main__":
    main()
