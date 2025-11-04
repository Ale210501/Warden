"""sniffer.sniffer

Network traffic monitoring module using Scapy.
"""

from scapy.all import sniff, Packet
from scapy.layers.inet import IP, TCP, UDP, ICMP
import logging
import json
from datetime import datetime
import os
from typing import Optional, Dict, Any

class NetworkSniffer:
    def __init__(self, interface: Optional[str] = None):
        """
        Initialize the network sniffer
        Args:
            interface: Network interface to sniff on. If None, will use default interface
        """
        self.interface = interface
        self.setup_logging()
        
    def setup_logging(self):
        """Configure logging for the sniffer"""
        log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
            
        # Create a unique filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        log_filename = f'traffic_log_{timestamp}.csv'
            
        logging.basicConfig(
            filename=os.path.join(log_dir, log_filename),
            level=logging.INFO,
            format='%(message)s'
        )
        
    def packet_callback(self, packet: Packet) -> None:
        """
        Callback function to process each captured packet
        Args:
            packet: Captured network packet
        """
        print("Pacchetto ricevuto!")  # Debug print
        packet_info = self.extract_packet_info(packet)
        if packet_info:
            # Log the packet information
            log_entry = f"{packet_info['timestamp']},{packet_info['src_ip']},{packet_info['dst_ip']},"
            log_entry += f"{packet_info['protocol']},{packet_info['length']},{packet_info['src_port']},"
            log_entry += f"{packet_info['dst_port']},{packet_info['flags']}"
            logging.info(log_entry)
            # Print packet info to console
            print(f"Pacchetto: {packet_info['protocol']} da {packet_info['src_ip']}:{packet_info['src_port']} "
                  f"a {packet_info['dst_ip']}:{packet_info['dst_port']}")

    def extract_packet_info(self, packet: Packet) -> Optional[Dict[str, Any]]:
        """
        Extract relevant information from the packet
        Args:
            packet: Network packet to analyze
        Returns:
            Dictionary containing packet information or None if packet should be ignored
        """
        # Skip packets without IP layer
        if not packet.haslayer(IP):
            return None

        packet_info = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'src_ip': packet[IP].src,
            'dst_ip': packet[IP].dst,
            'protocol': 'Unknown',
            'length': len(packet),
            'src_port': 'N/A',
            'dst_port': 'N/A',
            'flags': 'N/A'
        }

        # TCP packet
        if packet.haslayer(TCP):
            packet_info.update({
                'protocol': 'TCP',
                'src_port': packet[TCP].sport,
                'dst_port': packet[TCP].dport,
                'flags': packet[TCP].flags
            })
        # UDP packet
        elif packet.haslayer(UDP):
            packet_info.update({
                'protocol': 'UDP',
                'src_port': packet[UDP].sport,
                'dst_port': packet[UDP].dport
            })
        # ICMP packet
        elif packet.haslayer(ICMP):
            packet_info.update({
                'protocol': 'ICMP',
                'type': packet[ICMP].type,
                'code': packet[ICMP].code
            })

        return packet_info

    def start_sniffing(self, filter: str = "", count: int = 0) -> None:
        """
        Start capturing network packets
        Args:
            filter: BPF filter string to filter packets
            count: Number of packets to capture (0 for infinite)
        """
        try:
            log_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'traffic_log.csv')
            print(f"Starting packet capture{' on interface ' + self.interface if self.interface else ''}")
            print(f"Filter: {filter if filter else 'None'}")
            print(f"Logging to: {log_file}")
            print("In attesa di pacchetti... (Premi Ctrl+C per terminare)")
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
        except Exception as e:
            print(f"Error during packet capture: {str(e)}")

def start(interface: Optional[str] = None, filter: str = "", count: int = 0) -> None:
    """Start packet capture with the given parameters.
    
    Args:
        interface: Network interface to sniff on. If None, will use default interface
        filter: BPF filter string to filter packets
        count: Number of packets to capture (0 for infinite)
    """
    sniffer = NetworkSniffer(interface)
    sniffer.start_sniffing(filter, count)

if __name__ == "__main__":
    # Create and start the sniffer
    sniffer = NetworkSniffer()
    # You can add a filter here, for example "tcp" for TCP traffic only
    sniffer.start_sniffing()
