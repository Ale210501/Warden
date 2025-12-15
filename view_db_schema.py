"""
Script per visualizzare lo schema del database SQLite
"""
import sqlite3
import os

# Percorso del database
db_path = "data/warden.db"

if not os.path.exists(db_path):
    print(f"Database non trovato: {db_path}")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Ottieni tutte le tabelle
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

print("=" * 60)
print("SCHEMA DEL DATABASE WARDEN")
print("=" * 60)
print()

for table in tables:
    table_name = table[0]
    print(f"📋 TABELLA: {table_name}")
    print("-" * 40)
    
    # Ottieni info colonne
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = cursor.fetchall()
    
    for col in columns:
        col_id, col_name, col_type, not_null, default, pk = col
        pk_str = " [PRIMARY KEY]" if pk else ""
        null_str = " NOT NULL" if not_null else ""
        print(f"  • {col_name}: {col_type}{pk_str}{null_str}")
    
    # Conta righe
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]
    print(f"  → Righe totali: {count}")
    print()

conn.close()
print("=" * 60)
