# 5G Network Slicing Simulator with SDN

## Repository status

This upload contains the entry point and dependency list, but the required `metrics/` and `dashboard/` modules are missing. The optional `reports/` module is also absent. Restore the original source before attempting to run the simulator. Features below describe the intended project, not verified behavior of this upload.

## Overview
A pure-Python simulation platform that provisions and compares three 5G network slices — **eMBB**, **URLLC**, and **MMTC** — using an SDN controller for QoS enforcement. Measures and visualises bandwidth, latency, jitter, and packet loss under competing traffic loads.

## Features
- 🎛️ **Live Control Panel** — drag sliders to reconfigure slice bandwidth; charts update in <2s
- 📊 **6-Tab Dashboard** — Live Monitor, Latency CDF, 3GPP Comparison, Protocol Stack, Topology & SFC, Stress Test
- 🏭 **Scenario Presets** — Smart Factory, Video Streaming, Smart City IoT, Balanced 5G
- 🧱 **5G Protocol Stack** — SDAP → PDCP → RLC → MAC → PHY per-layer latency breakdown
- 🔥 **Isolation Stress Test** — 10× eMBB flood; proves slice isolation holds under load
- 📄 **PDF Auto-Report** — every run generates `results/report_<timestamp>.pdf`
- 🎬 **Animations** — packet flow dots, queue fill tanks, packet drop, flood wave, animated counters

## Quick Start
```bash
pip install -r requirements.txt
python run.py
# Open http://localhost:8050
```

## Project Structure
```
5G_SLICING_SIMULATOR/
├── simulator/        # Network sim engine + protocol stack
├── controller/       # SDN flow rules + QoS manager
├── traffic/          # eMBB / URLLC / MMTC traffic profiles
├── metrics/          # Collector, CSV export, experiment runner
├── reports/          # PDF auto-generator (reportlab)
├── nfv/              # Virtual firewall + load balancer SFC
├── dashboard/        # Plotly Dash 6-tab animated dashboard
│   └── assets/       # CSS (dark-mode glassmorphism) + JS animations
├── tests/            # pytest suite (20+ assertions)
├── results/          # Output CSVs and PDFs
└── run.py            # Single entry point
```

## Architecture
```
SDN Controller (Python)
    ├── eMBB Slice  — High BW · best-effort delay  · Queue 2
    ├── URLLC Slice — Ultra-low latency · strict priority · Queue 0
    └── MMTC Slice  — Many small flows · low BW · Queue 4
         ↓
Simulation Engine (WFQ + M/D/1 queuing + HTB)
         ↓
Metrics Collector (per 100ms tick)
         ↓
Plotly Dash Dashboard  +  PDF Report
```

## 3GPP IMT-2020 Targets
| Slice | Metric | Target |
|-------|--------|--------|
| eMBB  | Peak throughput | 20 Gbps |
| URLLC | One-way latency | 1 ms |
| MMTC  | Device density | 1M/km² |

## Syllabus Coverage
- **Unit 4**: SDN, NFV, Network Slicing, MEC concepts
- **Unit 3**: 5G NR standards (IMT-2020), SDAP protocol layer
- **Unit 2**: eMBB / URLLC / MMTC usage scenarios
