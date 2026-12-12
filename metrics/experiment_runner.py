"""Deterministic educational capacity and queue model, not a radio emulator."""
import math
import random

PROFILES = {
    "eMBB": {"offered": 36.0, "packet_bytes": 1200, "base_ms": 3.0, "sla_ms": 30.0},
    "URLLC": {"offered": 5.0, "packet_bytes": 128, "base_ms": 0.35, "sla_ms": 1.0},
    "mMTC": {"offered": 2.0, "packet_bytes": 256, "base_ms": 8.0, "sla_ms": 100.0},
}
PRESETS = {"Balanced 5G": (50, 10, 5, 15), "Smart Factory": (35, 18, 8, 20),
           "Video Streaming": (65, 8, 5, 30), "Smart City IoT": (35, 10, 20, 25)}

class ExperimentRunner:
    def __init__(self, embb_bw=50.0, urllc_bw=10.0, mmtc_bw=5.0, congestion_pct=15.0, seed=42):
        values = [float(v) for v in (embb_bw, urllc_bw, mmtc_bw, congestion_pct)]
        if not all(math.isfinite(v) for v in values) or min(values[:3]) <= 0 or not 0 <= values[3] <= 100:
            raise ValueError("Bandwidth must be positive and congestion must be 0–100%.")
        self.bandwidth = dict(zip(PROFILES, values[:3]))
        self.congestion = values[3] / 100
        self.seed = seed

    def run_standard(self, ticks=25, embb_multiplier=1.0):
        if not isinstance(ticks, int) or not 1 <= ticks <= 10000:
            raise ValueError("ticks must be an integer from 1 to 10000")
        if not math.isfinite(embb_multiplier) or embb_multiplier <= 0:
            raise ValueError("traffic multiplier must be positive")
        rng = random.Random(self.seed)
        rows = []
        previous = {}
        for tick in range(ticks):
            for name, profile in PROFILES.items():
                capacity = self.bandwidth[name]
                offered = profile["offered"] * (1 + self.congestion) * rng.uniform(0.85, 1.15)
                if name == "eMBB":
                    offered *= embb_multiplier
                delivered = min(offered, capacity)
                utilization = offered / capacity
                loss = max(0.0, (offered-delivered) / offered * 100)
                service_ms = profile["packet_bytes"] * 8 / (capacity * 1000)
                # M/D/1 approximation below saturation, bounded backlog proxy above.
                rho = min(utilization, 0.98)
                queue_ms = service_ms * rho / (2 * (1-rho))
                if utilization > 1:
                    queue_ms += min(1000, 10 * (utilization-1))
                latency = profile["base_ms"] + service_ms + queue_ms
                jitter = abs(latency - previous.get(name, latency))
                previous[name] = latency
                rows.append(dict(tick=tick, time_s=round(tick*0.1, 2), slice=name,
                                 allocated_mbps=capacity, offered_mbps=round(offered, 4),
                                 throughput_mbps=round(delivered, 4), latency_ms=round(latency, 4),
                                 jitter_ms=round(jitter, 4), loss_pct=round(loss, 4),
                                 utilization_pct=round(min(100, utilization*100), 3),
                                 sla_ms=profile["sla_ms"], sla_met=latency <= profile["sla_ms"]))
        return rows
