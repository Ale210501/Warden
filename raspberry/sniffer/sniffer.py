"""raspberry.sniffer.sniffer

Network traffic monitoring module using Scapy.
Sends captured packets to server via API.
"""

from scapy.all import sniff, Packet
from scapy.layers.inet import IP, TCP, UDP, ICMP
from datetime import datetime
import os
import logging
from typing import Optional, Dict, Any
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent))
from shared.models import NetworkPacket
from shared.utils import format_timestamp
from raspberry.sniffer.packet_logger import PacketLogger, PacketInfo

class NetworkSniffer:
    # Common service ports
    COMMON_PORTS = {
        21: 'ftp',
        22: 'ssh',
        23: 'telnet',
        25: 'smtp',
        53: 'dns',
        80: 'http',
        110: 'pop3',
        143: 'imap',
        443: 'https',
        445: 'smb',
        1433: 'mssql',
        3306: 'mysql',
        3389: 'rdp',
        5432: 'postgresql'
    }

    def _is_local_ip(self, ip: str) -> bool:
        """Check if an IP address is local"""
        return (ip.startswith('10.') or
                ip.startswith('172.16.') or
                ip.startswith('192.168.') or
                ip.startswith('127.'))

    def _get_tcp_state(self, flags: int) -> str:
        """Determine TCP connection state from flags"""
        if flags & 0x02:  # SYN
            return 'S0' if not (flags & 0x10) else 'S1'
        elif flags & 0x01:  # FIN
            return 'SF'
        elif flags & 0x04:  # RST
            return 'REJ'
        elif flags & 0x08:  # PSH
            return 'S2'
        elif flags & 0x10:  # ACK
            return 'S3'
        return 'OTH'

    def _get_tcp_history(self, flags: int) -> str:
        """Create TCP connection history string from flags"""
        history = []
        if flags & 0x02: history.append('s')
        if flags & 0x10: history.append('a')
        if flags & 0x08: history.append('p')
        if flags & 0x01: history.append('f')
        if flags & 0x04: history.append('r')
        return ''.join(history)

    def __init__(self, interface: Optional[str] = None, server_url: Optional[str] = None):
        """
        Initialize the network sniffer
        Args:
            interface: Network interface to sniff on
            server_url: URL of server API to send packets to
        """
        self.interface = interface
        self.server_url = server_url
        self.logger = PacketLogger()
        
    def _guess_service(self, port: int) -> str:
        """Guess service based on port number"""
        return self.COMMON_PORTS.get(port, 'unknown')
        
    def packet_callback(self, packet: Packet) -> None:
        """Callback function to process each captured packet"""
        print("Pacchetto ricevuto!")
        packet_dict = self.extract_packet_info(packet)
        if packet_dict:
            # Create PacketInfo object and log it locally
            packet_info = self.logger.create_packet_info(packet_dict)
            self.logger.log_packet(packet_info)
            
            # Send to server if URL configured
            if self.server_url:
                self._send_to_server(packet_dict)
            
            print(f"Pacchetto: {packet_info.proto} da {packet_info.id_orig_h}:{packet_info.id_orig_p} "
                  f"a {packet_info.id_resp_h}:{packet_info.id_resp_p} ({packet_info.service})")

    def _send_to_server(self, packet_dict: Dict[str, Any]) -> None:
        """Send packet data to server via API"""
        try:
            import requests
            response = requests.post(
                f"{self.server_url}/api/packets",
                json=packet_dict,
                timeout=5
            )
            if response.status_code != 200:
                logging.warning(f"Failed to send packet to server: {response.status_code}")
        except Exception as e:
            logging.error(f"Error sending packet to server: {e}")

    def extract_packet_info(self, packet: Packet) -> Optional[Dict[str, Any]]:
        """Extract relevant information from the packet"""
        if not packet.haslayer(IP):
            return None

        import uuid
        uid = str(uuid.uuid4())[:8]
        ts = format_timestamp()

        src_ip = packet[IP].src
        dst_ip = packet[IP].dst

        packet_info = {
            'ts': ts,
            'uid': uid,
            'id_orig_h': src_ip,
            'id_orig_p': 0,
            'id_resp_h': dst_ip,
            'id_resp_p': 0,
            'proto': 'Unknown',
            'service': 'Unknown',
            'duration': 0.0,
            'orig_bytes': len(packet),
            'resp_bytes': 0,
            'conn_state': 'OTH',
            'local_orig': self._is_local_ip(src_ip),
            'local_resp': self._is_local_ip(dst_ip),
            'missed_bytes': 0,
            'history': '',
            'orig_pkts': 1,
            'orig_ip_bytes': len(packet[IP]),
            'resp_pkts': 0,
            'resp_ip_bytes': 0
        }

        if packet.haslayer(TCP):
            flags = packet[TCP].flags
            packet_info.update({
                'proto': 'tcp',
                'id_orig_p': packet[TCP].sport,
                'id_resp_p': packet[TCP].dport,
                'service': self._guess_service(packet[TCP].dport),
                'conn_state': self._get_tcp_state(flags),
                'history': self._get_tcp_history(flags)
            })
        elif packet.haslayer(UDP):
            packet_info.update({
                'proto': 'udp',
                'id_orig_p': packet[UDP].sport,
                'id_resp_p': packet[UDP].dport,
                'service': self._guess_service(packet[UDP].dport),
                'conn_state': 'SF',
                'history': 'Ud'
            })
        elif packet.haslayer(ICMP):
            packet_info.update({
                'proto': 'icmp',
                'service': 'icmp',
                'conn_state': 'OTH',
                'history': 'C'
            })

        return packet_info

    def start_sniffing(self, filter: str = "", count: int = 0) -> None:
        """Start capturing network packets"""
        try:
            from scapy.arch.windows import get_windows_if_list
            
            log_file = Path(__file__).parent.parent.parent / 'data' / 'traffic_log.csv'
            print(f"Starting packet capture{' on interface ' + self.interface if self.interface else ''}")
            print(f"Filter: {filter if filter else 'None'}")
            print(f"Logging to: {log_file}")
            
            interfaces = get_windows_if_list()
            print("\nAvailable interfaces:")
            for iface in interfaces:
                print(f"- {iface['name']} ({iface['description']})")
            
            print("\nIn attesa di pacchetti... (Premi Ctrl+C per terminare)")
            print("-" * 80)
            
            sniff(
                iface=self.interface,
                prn=self.packet_callback,
                filter=filter,
                count=count,
                store=0
            )
        except KeyboardInterrupt:
            print("\nStopping packet capture...")
            stats = self.logger.get_statistics()
            print(f"\nStatistiche cattura:")
            print(f"Pacchetti totali: {stats['total_packets']}")
            print(f"File di log: {stats['log_file']}")
            self.logger.close()
        except Exception as e:
            print(f"Error during packet capture: {str(e)}")
            self.logger.close()

def start(interface: Optional[str] = None, filter: str = "", count: int = 0) -> None:
    """Start packet capture with the given parameters"""
    sniffer = NetworkSniffer(interface)
    sniffer.start_sniffing(filter, count)

if __name__ == "__main__":
    sniffer = NetworkSniffer()
    sniffer.start_sniffing()
