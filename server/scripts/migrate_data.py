"""Migrate data from CSV/JSON to SQLite database

Migrates existing traffic_log.csv and alert_log.json to database
"""

import sys
from pathlib import Path
import json
import csv
from datetime import datetime

# Add parent to path
sys.path.append(str(Path(__file__).parent.parent))

from server.database import get_database_engine, get_session, Packet, Alert


def migrate_traffic_log():
    """Migrate traffic_log.csv to database"""
    csv_path = Path(__file__).parent.parent.parent / 'server' / 'database' / 'traffic_log.csv'
    
    if not csv_path.exists():
        print(f"⚠ Traffic log not found: {csv_path}")
        return 0
    
    print(f"Migrating traffic_log.csv...")
    
    db = get_session()
    count = 0
    
    try:
        with open(csv_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Create packet
                packet = Packet(
                    src_ip=row.get('id_orig_h', 'unknown'),
                    dst_ip=row.get('id_resp_h', 'unknown'),
                    protocol=row.get('proto', 'TCP'),
                    src_port=int(row.get('id_orig_p', 0)) if row.get('id_orig_p') else None,
                    dst_port=int(row.get('id_resp_p', 0)) if row.get('id_resp_p') else None,
                    length=int(row.get('orig_bytes', 0)) if row.get('orig_bytes') else 0,
                    flags=row.get('conn_state', ''),
                    info=row.get('service', ''),
                    timestamp=datetime.fromisoformat(row['ts']) if row.get('ts') else datetime.utcnow(),
                    is_malicious=False
                )
                db.add(packet)
                count += 1
                
                if count % 100 == 0:
                    db.commit()
                    print(f"  Migrated {count} packets...")
        
        db.commit()
        print(f"✓ Migrated {count} packets from CSV")
        
    except Exception as e:
        db.rollback()
        print(f"✗ Error migrating traffic log: {e}")
        raise
    finally:
        db.close()
    
    return count


def migrate_alert_log():
    """Migrate alert_log.json to database"""
    json_path = Path(__file__).parent.parent.parent / 'data' / 'alert_log.json'
    
    if not json_path.exists():
        print(f"⚠ Alert log not found: {json_path}")
        return 0
    
    print(f"Migrating alert_log.json...")
    
    db = get_session()
    count = 0
    
    try:
        with open(json_path, 'r') as f:
            alerts_data = json.load(f)
        
        for alert_data in alerts_data:
            # Create alert
            alert = Alert(
                source_ip=alert_data.get('source_ip', 'unknown'),
                dest_ip=alert_data.get('dest_ip'),
                description=alert_data.get('description', ''),
                severity=alert_data.get('severity', 'medium'),
                timestamp=datetime.fromisoformat(alert_data['timestamp']) if alert_data.get('timestamp') else datetime.utcnow(),
                resolved=alert_data.get('status') == 'resolved',
                action_taken=alert_data.get('action')
            )
            db.add(alert)
            count += 1
            
            if count % 50 == 0:
                db.commit()
                print(f"  Migrated {count} alerts...")
        
        db.commit()
        print(f"✓ Migrated {count} alerts from JSON")
        
    except Exception as e:
        db.rollback()
        print(f"✗ Error migrating alert log: {e}")
        raise
    finally:
        db.close()
    
    return count


def main():
    """Run migration"""
    print("\n=== WARDEN DATABASE MIGRATION ===\n")
    
    # Migrate data
    packets = migrate_traffic_log()
    alerts = migrate_alert_log()
    
    print(f"\n✓ Migration complete!")
    print(f"  - Packets migrated: {packets}")
    print(f"  - Alerts migrated: {alerts}")
    print("\nOld CSV/JSON files can be archived or deleted.")


if __name__ == "__main__":
    main()
