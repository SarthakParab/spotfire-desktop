"""Deterministic simulation source. Same (scenario, tick) -> same output."""
import math

SCENARIOS = {
    "normal":      dict(cpu=0.22, mem=0.41, temp=52, net=True,  congest=False, gpu=True),
    "high_cpu":    dict(cpu=0.93, mem=0.55, temp=84, net=True,  congest=False, gpu=True),
    "high_mem":    dict(cpu=0.35, mem=0.94, temp=58, net=True,  congest=False, gpu=True),
    "high_temp":   dict(cpu=0.60, mem=0.50, temp=96, net=True,  congest=False, gpu=True),
    "net_down":    dict(cpu=0.20, mem=0.40, temp=50, net=False, congest=False, gpu=True),
    "net_congest": dict(cpu=0.30, mem=0.42, temp=53, net=True,  congest=True,  gpu=True),
    "missing_sensors": dict(cpu=0.25, mem=0.40, temp=None, net=True, congest=False, gpu=False),
}
NCORES = 8


def _noise(seed: int, tick: int) -> float:
    """Pure deterministic pseudo-noise in [-1, 1]; no global RNG state."""
    x = (seed * 374761393 + tick * 668265263) & 0xFFFFFFFF
    x = ((x ^ (x >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((x ^ (x >> 16)) & 0xFFFF) / 32767.5 - 1.0


def _clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def sample(scenario: str, tick: int) -> dict:
    if scenario not in SCENARIOS:
        raise ValueError(f"unknown scenario: {scenario}")
    s = SCENARIOS[scenario]
    wave = math.sin(tick / 9.0) * 0.06
    cores = [round(_clamp(s["cpu"] + wave + _noise(i + 1, tick) * 0.12), 3) for i in range(NCORES)]
    total = round(sum(cores) / NCORES, 3)
    mem_total = 16 * 1024**3
    mem_used = int(mem_total * _clamp(s["mem"] + _noise(99, tick) * 0.01))
    if s["net"]:
        base = 400_000 if s["congest"] else 2_500_000
        down = int(abs(base * (1 + _noise(7, tick))) )
        up = int(down * 0.15)
        net = {"iface": "sim0", "connected": True, "down_bps": down, "up_bps": up,
               "congested": s["congest"]}
    else:
        net = {"iface": "sim0", "connected": False, "down_bps": 0, "up_bps": 0, "congested": False}
    temp = None if s["temp"] is None else round(s["temp"] + _noise(5, tick) * 1.5, 1)
    return {
        "cpu": {"total": total, "cores": cores, "freq_mhz": 3200 + int(_noise(3, tick) * 200)},
        "mem": {"total": mem_total, "used": mem_used},
        "load": [round(total * NCORES, 2)] * 3,
        "uptime_s": 3600 + tick,
        "net": net,
        "temp_c": temp,
    }
