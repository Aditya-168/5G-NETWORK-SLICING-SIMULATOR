"""
5G Network Slicing Simulator — Single entry point.

Usage:
    python run.py

Opens the dashboard at http://localhost:8050
"""
import os
import sys
import pandas as pd

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(__file__))

from metrics.experiment_runner import ExperimentRunner
from metrics.csv_exporter import export_csv
from dashboard.app import create_app


def main():
    print("=" * 60)
    print("  5G Network Slicing Simulator — SDN QoS Dashboard")
    print("=" * 60)
    print("\n▶  Running initial experiment…")

    runner = ExperimentRunner(
        embb_bw=50.0, urllc_bw=10.0, mmtc_bw=5.0, congestion_pct=15.0
    )
    rows = runner.run_standard(ticks=25)

    csv_path = export_csv(rows)
    print(f"✅  Metrics saved → {os.path.basename(csv_path)}")

    # PDF report (non-fatal if report dependencies are unavailable)
    try:
        from reports.pdf_generator import generate_pdf
        pdf_path = generate_pdf(pd.DataFrame(rows))
        print(f"✅  PDF report   → {os.path.basename(pdf_path)}")
    except Exception as e:
        print(f"⚠️   PDF skipped  ({e})")

    print("\n🚀  Starting dashboard at http://localhost:8050")
    print("    Press Ctrl+C to stop.\n")

    app = create_app(rows)
    app.run(debug=False, host="127.0.0.1", port=8050)


if __name__ == "__main__":
    main()
