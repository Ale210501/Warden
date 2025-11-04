"""run_all.py

Small runner script that imports the main components and executes a trivial
flow so the project structure can be smoke-tested.
"""

from sniffer import sniffer as sniffer_mod
from ai import anomaly_detector
from honeypot import honeypot as honeypot_mod
from dashboard import app as dashboard_app


def main():
    print("Running Warden smoke flow...")
    print("sniffer.start ->", sniffer_mod.start())
    print("anomaly_detector.detect_anomalies ->", anomaly_detector.detect_anomalies([]))
    print("honeypot.start ->", honeypot_mod.start())
    print("dashboard.create_app ->", dashboard_app.create_app())


if __name__ == "__main__":
    main()
