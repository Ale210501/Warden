"""honeypot.honeypot

Multi-service honeypot that simulates SSH, HTTP, and FTP servers
to capture malicious connection attempts and log all interactions.
"""

import socket
import threading
import csv
import datetime
from pathlib import Path


# Configuration
HONEYPOT_SERVICES = {
    "SSH": 2222,    # SSH honeypot on port 2222 (use non-privileged port)
    "HTTP": 8080,   # HTTP honeypot on port 8080
    "FTP": 2121,    # FTP honeypot on port 2121
}

LOG_FILE = Path(__file__).parent.parent / "data" / "honeypot_log.csv"


def log_interaction(service, src_ip, src_port, interaction, data=""):
    """Log an interaction to the honeypot log CSV file.
    
    Args:
        service: name of the service (SSH, HTTP, FTP)
        src_ip: source IP address
        src_port: source port
        interaction: type of interaction (e.g., "connection_attempt", "data_received")
        data: optional data payload (first 200 chars logged)
    """
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    # Check if we need to write header
    write_header = not LOG_FILE.exists() or LOG_FILE.stat().st_size == 0
    
    with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(["timestamp", "service", "src_ip", "src_port", "interaction", "data"])
        
        timestamp = datetime.datetime.utcnow().isoformat() + "Z"
        # Truncate data to avoid huge log entries
        data_truncated = data[:200] if data else ""
        writer.writerow([timestamp, service, src_ip, src_port, interaction, data_truncated])
    
    print(f"[{service}] {src_ip}:{src_port} - {interaction} - {data_truncated[:50]}")


def handle_ssh(conn, addr):
    """Handle SSH honeypot connection.
    
    Sends a fake SSH banner and logs any data received.
    """
    src_ip, src_port = addr
    log_interaction("SSH", src_ip, src_port, "connection_attempt")
    
    try:
        # Send fake SSH banner
        conn.sendall(b"SSH-2.0-OpenSSH_8.2p1 Ubuntu-4ubuntu0.5\r\n")
        
        # Read any data sent by the client
        data = conn.recv(4096)
        if data:
            log_interaction("SSH", src_ip, src_port, "data_received", data.decode("utf-8", errors="replace"))
        
        # Keep connection open briefly to collect more data
        conn.settimeout(5)
        while True:
            more_data = conn.recv(4096)
            if not more_data:
                break
            log_interaction("SSH", src_ip, src_port, "data_received", more_data.decode("utf-8", errors="replace"))
    except Exception as e:
        log_interaction("SSH", src_ip, src_port, "error", str(e))
    finally:
        conn.close()


def handle_http(conn, addr):
    """Handle HTTP honeypot connection.
    
    Responds with a fake web page and logs the HTTP request.
    """
    src_ip, src_port = addr
    log_interaction("HTTP", src_ip, src_port, "connection_attempt")
    
    try:
        # Read HTTP request
        data = conn.recv(4096)
        if data:
            request = data.decode("utf-8", errors="replace")
            log_interaction("HTTP", src_ip, src_port, "http_request", request)
        
        # Send fake HTTP response
        response = (
            b"HTTP/1.1 200 OK\r\n"
            b"Content-Type: text/html\r\n"
            b"Server: Apache/2.4.41 (Ubuntu)\r\n"
            b"\r\n"
            b"<html><head><title>Router Admin</title></head>"
            b"<body><h1>Router Login</h1>"
            b"<form><input name='user' placeholder='Username'><input type='password' name='pass' placeholder='Password'><button>Login</button></form>"
            b"</body></html>"
        )
        conn.sendall(response)
    except Exception as e:
        log_interaction("HTTP", src_ip, src_port, "error", str(e))
    finally:
        conn.close()


def handle_ftp(conn, addr):
    """Handle FTP honeypot connection.
    
    Sends FTP banner and responds to basic FTP commands.
    """
    src_ip, src_port = addr
    log_interaction("FTP", src_ip, src_port, "connection_attempt")
    
    try:
        # Send FTP welcome banner
        conn.sendall(b"220 FTP Server Ready\r\n")
        
        conn.settimeout(10)
        while True:
            data = conn.recv(1024)
            if not data:
                break
            
            command = data.decode("utf-8", errors="replace").strip()
            log_interaction("FTP", src_ip, src_port, "ftp_command", command)
            
            # Respond to common FTP commands
            if command.upper().startswith("USER"):
                conn.sendall(b"331 Password required\r\n")
            elif command.upper().startswith("PASS"):
                conn.sendall(b"230 Login successful\r\n")
            elif command.upper().startswith("SYST"):
                conn.sendall(b"215 UNIX Type: L8\r\n")
            elif command.upper().startswith("QUIT"):
                conn.sendall(b"221 Goodbye\r\n")
                break
            else:
                conn.sendall(b"500 Unknown command\r\n")
    except Exception as e:
        log_interaction("FTP", src_ip, src_port, "error", str(e))
    finally:
        conn.close()


def run_service(service_name, port, handler):
    """Run a single honeypot service on the specified port.
    
    Args:
        service_name: name of the service (for logging)
        port: TCP port to listen on
        handler: function to handle incoming connections
    """
    try:
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(("0.0.0.0", port))
        server.listen(5)
        print(f"[{service_name}] Honeypot listening on port {port}")
        
        while True:
            conn, addr = server.accept()
            # Handle each connection in a separate thread
            client_thread = threading.Thread(target=handler, args=(conn, addr))
            client_thread.daemon = True
            client_thread.start()
    except Exception as e:
        print(f"[{service_name}] Error: {e}")


def start():
    """Start all honeypot services.
    
    Launches SSH, HTTP, and FTP honeypots in separate threads.
    """
    print("Starting Warden Honeypot...")
    print(f"Logs will be written to: {LOG_FILE}")
    
    # Map services to their handlers
    handlers = {
        "SSH": handle_ssh,
        "HTTP": handle_http,
        "FTP": handle_ftp,
    }
    
    # Start each service in a separate thread
    threads = []
    for service_name, port in HONEYPOT_SERVICES.items():
        handler = handlers[service_name]
        t = threading.Thread(target=run_service, args=(service_name, port, handler))
        t.daemon = True
        t.start()
        threads.append(t)
    
    print("\nHoneypot is running. Press Ctrl+C to stop.\n")
    
    try:
        # Keep main thread alive
        for t in threads:
            t.join()
    except KeyboardInterrupt:
        print("\nShutting down honeypot...")


if __name__ == "__main__":
    start()
