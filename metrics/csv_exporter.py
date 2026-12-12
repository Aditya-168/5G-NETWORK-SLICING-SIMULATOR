import csv
from datetime import datetime, timezone
from pathlib import Path

def export_csv(rows, output_dir="results"):
    if not rows:
        raise ValueError("No metrics to export")
    folder = Path(output_dir)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / ("metrics_" + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f") + ".csv")
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return str(path)
