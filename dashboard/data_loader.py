"""dashboard.data_loader

Placeholder data loader for the dashboard.
"""

import csv
from pathlib import Path


def load_csv(path):
    """Load CSV and return list of rows (dicts) — very small helper."""
    p = Path(path)
    if not p.exists():
        return []
    with p.open(newline='', encoding='utf-8') as fh:
        reader = csv.DictReader(fh)
        return list(reader)
