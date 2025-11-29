"""raspberry.sniffer.packet_logger

Module for handling packet logging and analysis in a structured way.
"""

import csv
import json
import os
from datetime import datetime
from typing import Dict, Any, Optional, List
import logging
from dataclasses import dataclass, asdict
from pathlib import Path

@dataclass
class PacketInfo:
    """Data class to store packet information in a structured way"""
    ts: str
    uid: str
    id_orig_h: str
    id_orig_p: int
    id_resp_h: str
    id_resp_p: int
    proto: str
    service: str
    duration: float
    orig_bytes: int
    resp_bytes: int
    conn_state: str
    local_orig: bool
    local_resp: bool
    missed_bytes: int
    history: str
    orig_pkts: int
    orig_ip_bytes: int
    resp_pkts: int
    resp_ip_bytes: int

class PacketLogger:
    def __init__(self, log_dir: str = None):
        """Initialize the packet logger"""
        if log_dir is None:
            log_dir = Path(__file__).parent.parent.parent / 'data'
        
        self.log_dir = Path(log_dir)
        self.csv_file = None
        self.csv_writer = None
        self.packets_logged = 0
        self.setup_logging()

    def setup_logging(self):
        """Set up logging infrastructure"""
        self.log_dir.mkdir(parents=True, exist_ok=True)

        self.csv_path = self.log_dir / 'traffic_log.csv'
        
        if not self.csv_path.exists():
            with open(self.csv_path, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['ts', 'uid', 'id.orig_h', 'id.orig_p', 'id.resp_h', 
                               'id.resp_p', 'proto', 'service', 'duration', 'orig_bytes',
                               'resp_bytes', 'conn_state', 'local_orig', 'local_resp',
                               'missed_bytes', 'history', 'orig_pkts', 'orig_ip_bytes',
                               'resp_pkts', 'resp_ip_bytes'])

        logging.basicConfig(
            filename=self.log_dir / 'error_log.txt',
            level=logging.WARNING,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )

    def log_packet(self, packet_info: PacketInfo) -> None:
        """Log a packet to the CSV file"""
        try:
            if not self.csv_path.exists():
                with open(self.csv_path, 'w', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow(['ts', 'uid', 'id.orig_h', 'id.orig_p', 'id.resp_h', 
                                   'id.resp_p', 'proto', 'service', 'duration', 'orig_bytes',
                                   'resp_bytes', 'conn_state', 'local_orig', 'local_resp',
                                   'missed_bytes', 'history', 'orig_pkts', 'orig_ip_bytes',
                                   'resp_pkts', 'resp_ip_bytes'])
            
            with open(self.csv_path, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([
                    packet_info.ts,
                    packet_info.uid,
                    packet_info.id_orig_h,
                    packet_info.id_orig_p,
                    packet_info.id_resp_h,
                    packet_info.id_resp_p,
                    packet_info.proto,
                    packet_info.service,
                    packet_info.duration,
                    packet_info.orig_bytes,
                    packet_info.resp_bytes,
                    packet_info.conn_state,
                    packet_info.local_orig,
                    packet_info.local_resp,
                    packet_info.missed_bytes,
                    packet_info.history,
                    packet_info.orig_pkts,
                    packet_info.orig_ip_bytes,
                    packet_info.resp_pkts,
                    packet_info.resp_ip_bytes
                ])
            self.packets_logged += 1
        except Exception as e:
            logging.error(f"Error logging packet: {str(e)}")
            raise

    def create_packet_info(self, packet_data: Dict[str, Any]) -> PacketInfo:
        """Create a PacketInfo object from a dictionary"""
        return PacketInfo(
            ts=packet_data.get('ts', datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')),
            uid=packet_data.get('uid', 'None'),
            id_orig_h=packet_data.get('id_orig_h', 'Unknown'),
            id_orig_p=packet_data.get('id_orig_p', 0),
            id_resp_h=packet_data.get('id_resp_h', 'Unknown'),
            id_resp_p=packet_data.get('id_resp_p', 0),
            proto=packet_data.get('proto', 'Unknown'),
            service=packet_data.get('service', 'Unknown'),
            duration=packet_data.get('duration', 0.0),
            orig_bytes=packet_data.get('orig_bytes', 0),
            resp_bytes=packet_data.get('resp_bytes', 0),
            conn_state=packet_data.get('conn_state', 'Unknown'),
            local_orig=packet_data.get('local_orig', False),
            local_resp=packet_data.get('local_resp', False),
            missed_bytes=packet_data.get('missed_bytes', 0),
            history=packet_data.get('history', ''),
            orig_pkts=packet_data.get('orig_pkts', 0),
            orig_ip_bytes=packet_data.get('orig_ip_bytes', 0),
            resp_pkts=packet_data.get('resp_pkts', 0),
            resp_ip_bytes=packet_data.get('resp_ip_bytes', 0)
        )

    def get_statistics(self) -> Dict[str, Any]:
        """Get basic statistics about logged packets"""
        stats = {
            'total_packets': self.packets_logged,
            'log_file': str(self.csv_path),
            'start_time': os.path.getctime(self.csv_path),
            'last_update': os.path.getmtime(self.csv_path)
        }
        return stats

    def export_to_json(self, output_file: Optional[str] = None) -> None:
        """Export the logged packets to a JSON file"""
        if output_file is None:
            output_file = str(self.csv_path).replace('.csv', '.json')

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
