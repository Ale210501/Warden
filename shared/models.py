"""
Shared data models for Warden components
Used by Raspberry Pi, Server, and Dashboard
"""

from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional, List
from enum import Enum


class Severity(Enum):
    """Alert severity levels"""
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class Status(Enum):
    """Alert status"""
    ACTIVE = "Active"
    INVESTIGATING = "Investigating"
    RESOLVED = "Resolved"
    FALSE_POSITIVE = "False Positive"


class Protocol(Enum):
    """Network protocols"""
    TCP = "TCP"
    UDP = "UDP"
    ICMP = "ICMP"
    HTTP = "HTTP"
    HTTPS = "HTTPS"
    SSH = "SSH"
    FTP = "FTP"
    TELNET = "Telnet"
    OTHER = "Other"


@dataclass
class NetworkPacket:
    """Network packet data structure"""
    timestamp: str
    src_ip: str
    dst_ip: str
    src_port: int
    dst_port: int
    protocol: str
    packet_length: int
    flags: str
    ttl: int
    window_size: int
    tcp_seq: Optional[int] = None
    tcp_ack: Optional[int] = None
    payload_size: int = 0
    
    def to_dict(self):
        return asdict(self)


@dataclass
class Alert:
    """Security alert structure"""
    id: Optional[int] = None
    timestamp: str = ""
    severity: str = "Low"
    status: str = "Active"
    protocol: str = "TCP"
    src_ip: str = ""
    dst_ip: str = ""
    src_port: int = 0
    dst_port: int = 0
    description: str = ""
    details: str = ""
    anomaly_score: float = 0.0
    
    def to_dict(self):
        return asdict(self)


@dataclass
class HoneypotEvent:
    """Honeypot interaction event"""
    timestamp: str
    src_ip: str
    dst_port: int
    protocol: str
    event_type: str  # connection_attempt, authentication_attempt, command_executed
    username: Optional[str] = None
    password: Optional[str] = None
    command: Optional[str] = None
    session_id: Optional[str] = None
    
    def to_dict(self):
        return asdict(self)


@dataclass
class DeviceInfo:
    """Connected device information"""
    ip_address: str
    mac_address: str
    hostname: Optional[str] = None
    first_seen: str = ""
    last_seen: str = ""
    packet_count: int = 0
    data_transferred: int = 0
    is_trusted: bool = False
    
    def to_dict(self):
        return asdict(self)


@dataclass
class SystemStatus:
    """System component status"""
    component: str  # sniffer, honeypot, ai_model, database, n8n, tpot
    status: str  # online, offline, degraded
    last_heartbeat: str
    message: Optional[str] = None
    
    def to_dict(self):
        return asdict(self)


@dataclass
class TrafficStatistics:
    """Network traffic statistics"""
    timestamp: str
    total_packets: int
    total_bytes: int
    tcp_packets: int
    udp_packets: int
    icmp_packets: int
    unique_src_ips: int
    unique_dst_ips: int
    suspicious_packets: int
    
    def to_dict(self):
        return asdict(self)
