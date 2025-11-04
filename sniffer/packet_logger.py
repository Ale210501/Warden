"""sniffer.packet_logger

Module for handling packet logging and analysis in a structured way.
"""

import csv
import json
import os
from datetime import datetime
from typing import Dict, Any, Optional, List
import logging
from dataclasses import dataclass, asdict

@dataclass
class PacketInfo:
    """Data class to store packet information in a structured way"""
    timestamp: str
    src_ip: str
    dst_ip: str
    protocol: str
    length: int
    src_port: str
    dst_port: str
    flags: str

class PacketLogger:
    def __init__(self, log_dir: str = None):
        """
        Initialize the packet logger
        
        Args:
            log_dir: Directory where log files will be stored. If None, uses default 'data' directory
        """
        if log_dir is None:
            log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
        
        self.log_dir = log_dir
        self.csv_file = None
        self.csv_writer = None
        self.packets_logged = 0
        self.setup_logging()

    def setup_logging(self):
        """Set up logging infrastructure"""
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir)

        # Create CSV file with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.csv_path = os.path.join(self.log_dir, f'traffic_log_{timestamp}.csv')
        
        # Initialize CSV file with headers
        with open(self.csv_path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['timestamp', 'src_ip', 'dst_ip', 'protocol', 
                           'length', 'src_port', 'dst_port', 'flags'])

        # Set up logging for any error messages
        logging.basicConfig(
            filename=os.path.join(self.log_dir, f'error_log_{timestamp}.txt'),
            level=logging.WARNING,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )

    def log_packet(self, packet_info: PacketInfo) -> None:
        """
        Log a packet to the CSV file
        
        Args:
            packet_info: PacketInfo object containing packet details
        """
        try:
            with open(self.csv_path, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([
                    packet_info.timestamp,
                    packet_info.src_ip,
                    packet_info.dst_ip,
                    packet_info.protocol,
                    packet_info.length,
                    packet_info.src_port,
                    packet_info.dst_port,
                    packet_info.flags
                ])
            self.packets_logged += 1
        except Exception as e:
            logging.error(f"Error logging packet: {str(e)}")
            raise

    def create_packet_info(self, packet_data: Dict[str, Any]) -> PacketInfo:
        """
        Create a PacketInfo object from a dictionary of packet data
        
        Args:
            packet_data: Dictionary containing packet information
            
        Returns:
            PacketInfo object
        """
        return PacketInfo(
            timestamp=packet_data.get('timestamp', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
            src_ip=packet_data.get('src_ip', 'Unknown'),
            dst_ip=packet_data.get('dst_ip', 'Unknown'),
            protocol=packet_data.get('protocol', 'Unknown'),
            length=packet_data.get('length', 0),
            src_port=packet_data.get('src_port', 'N/A'),
            dst_port=packet_data.get('dst_port', 'N/A'),
            flags=packet_data.get('flags', 'N/A')
        )

    def get_statistics(self) -> Dict[str, Any]:
        """
        Get basic statistics about logged packets
        
        Returns:
            Dictionary containing statistics
        """
        stats = {
            'total_packets': self.packets_logged,
            'log_file': self.csv_path,
            'start_time': os.path.getctime(self.csv_path),
            'last_update': os.path.getmtime(self.csv_path)
        }
        return stats

    def export_to_json(self, output_file: Optional[str] = None) -> None:
        """
        Export the logged packets to a JSON file
        
        Args:
            output_file: Optional output file path. If None, uses same name as CSV with .json extension
        """
        if output_file is None:
            output_file = self.csv_path.replace('.csv', '.json')

        packets = []
        try:
            with open(self.csv_path, 'r') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    packets.append(row)

            with open(output_file, 'w') as jsonfile:
                json.dump(packets, jsonfile, indent=4)
        except Exception as e:
            logging.error(f"Error exporting to JSON: {str(e)}")
            raise

    def close(self) -> None:
        """Clean up and close any open files"""
        logging.info(f"Logging session ended. Total packets logged: {self.packets_logged}")
