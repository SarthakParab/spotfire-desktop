#!/usr/bin/env python3
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
"""SPOTFIRE telemetry backend. Emits one JSON object per line on stdout (protocol v1).

Every frame carries "mode": "live" | "sim" so the UI can never confuse them.
Unavailable metrics are null, never fabricated.
"""
import argparse
import json
import math
import sys
import time

from services.common import sim
from services.system import collectors as c

PROTOCOL = 1


def sim_frame(scenario, tick):
    return {"v": PROTOCOL, "mode": "sim", "scenario": scenario, "tick": tick, **sim.sample(scenario, tick)}


class LiveSampler:
    def __init__(self):
        self.prev_cpu = c.read_cpu_stat()
        self.prev_net = c.read_net_dev()
        self.prev_t = time.monotonic()
        self.tick = 0

    def frame(self):
        now = time.monotonic()
        dt = max(now - self.prev_t, 1e-3)
        cur_cpu, cur_net = c.read_cpu_stat(), c.read_net_dev()
        cpu = None
        if cur_cpu and self.prev_cpu:
            u = c.cpu_usage(self.prev_cpu, cur_cpu)
            cores = [u[k] for k in sorted((k for k in u if k != "cpu"), key=lambda k: int(k[3:]))]
            if "cpu" in u:
                cpu = {"total": u["cpu"], "cores": cores, "freq_mhz": None}
        net = None
        if cur_net:
            iface = c.primary_iface(cur_net)
            if iface and self.prev_net and iface in self.prev_net:
                net = {"iface": iface, "connected": True, "congested": False,
                       "down_bps": int(max(0, cur_net[iface][0] - self.prev_net[iface][0]) / dt),
                       "up_bps": int(max(0, cur_net[iface][1] - self.prev_net[iface][1]) / dt)}
            else:
                net = {"iface": iface, "connected": False, "congested": False, "down_bps": 0, "up_bps": 0}
        self.prev_cpu, self.prev_net, self.prev_t = cur_cpu, cur_net, now
        self.tick += 1
        return {"v": PROTOCOL, "mode": "live", "scenario": None, "tick": self.tick,
                "cpu": cpu, "mem": c.read_mem(), "load": c.read_load(),
                "uptime_s": c.read_uptime(), "net": net, "temp_c": c.read_temp()}


def _interval(v):
    x = float(v)
    if not math.isfinite(x) or x <= 0:
        raise argparse.ArgumentTypeError("interval must be a finite number > 0")
    return x


def _count(v):
    x = int(v)
    if x < 0:
        raise argparse.ArgumentTypeError("count must be >= 0")
    return x


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["live", "sim"], default="sim")
    ap.add_argument("--scenario", default="normal", choices=sorted(sim.SCENARIOS))
    ap.add_argument("--interval", type=_interval, default=1.0)
    ap.add_argument("--count", type=_count, default=0, help="0 = run forever")
    a = ap.parse_args(argv)
    live = LiveSampler() if a.mode == "live" else None
    n = 0
    try:
        while a.count == 0 or n < a.count:
            f = live.frame() if live else sim_frame(a.scenario, n)
            sys.stdout.write(json.dumps(f, separators=(",", ":")) + "\n")
            sys.stdout.flush()
            n += 1
            time.sleep(a.interval)
    except (BrokenPipeError, KeyboardInterrupt):
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
