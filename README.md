# 5G Network Slicing Simulator with SDN

An educational Python model of reserved capacity for eMBB, URLLC and mMTC traffic.

## Restoration
The original entry point was preserved, with its server binding restricted to localhost. Missing metrics, dashboard and reporting modules were reconstructed from the project description. This is a simplified deterministic capacity/queue model, not the original implementation, packet-level 5G emulator or a deployed SDN controller.

## Run
```bash
python -m pip install -r requirements.txt
python run.py
```
Open http://localhost:8050. CSV and PDF summaries are written to results/.

## Features
- Reserved bandwidth and additional traffic controls, four scenario presets.
- Throughput, approximate latency, jitter and unserved demand per slice.
- Six dashboard tabs: monitor, latency CDF, illustrative SLA comparison, conceptual stack, conceptual topology and stress test.
- Deterministic 10× eMBB stress scenario with unchanged reserved capacities for the other slices.
- CSV and PDF reports.

The M/D/1 queue formula is approximated and bounded near saturation; overcapacity demand is treated as unserved, not as measured radio packet loss. The model does not implement WFQ, HTB, actual NFV, radio-layer timing or independently validate IMT-2020 requirements. The isolation result follows from the reserved-capacity assumption.

## Tests
`python -m unittest discover -s tests -v` tests the simulation and CSV without third-party dependencies. Full dashboard and report execution require the listed packages. The five core unit tests passed in a local Python environment using byte-identical copies of the committed simulation, CSV exporter and test files (Git blob SHA verified). Dashboard and PDF generation have not been end-to-end tested.
