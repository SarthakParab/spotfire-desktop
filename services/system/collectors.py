"""Live collectors. Stdlib only, read from procfs/sysfs. Return None when unavailable."""
import glob
import os

PROC = os.environ.get("SPOTFIRE_PROC", "/proc")
SYS = os.environ.get("SPOTFIRE_SYS", "/sys")


def _read(path):
    try:
        with open(path) as f:
            return f.read()
    except OSError:
        return None


def parse_cpu_stat(text):
    """Return {'cpu': (idle, total), 'cpu0': ...} from /proc/stat text."""
    out = {}
    for line in text.splitlines():
        if not line.startswith("cpu"):
            continue
        parts = line.split()
        if parts[0] != "cpu" and not parts[0][3:].isdigit():
            continue  # e.g. "cpufreq"-style keys
        try:
            vals = [int(x) for x in parts[1:9]]
        except ValueError:
            continue
        if len(vals) < 5:
            continue  # need at least user..iowait
        idle = vals[3] + vals[4]
        out[parts[0]] = (idle, sum(vals))
    return out


def cpu_usage(prev, cur):
    """Utilisation 0..1 per key from two parse_cpu_stat snapshots."""
    res = {}
    for k, (idle, total) in cur.items():
        if k in prev:
            di, dt = idle - prev[k][0], total - prev[k][1]
            res[k] = round(max(0.0, min(1.0, 1 - di / dt)), 3) if dt > 0 else 0.0
    return res


def read_cpu_stat():
    t = _read(f"{PROC}/stat")
    return parse_cpu_stat(t) if t else None


def read_mem():
    t = _read(f"{PROC}/meminfo")
    if not t:
        return None
    kv = {}
    for line in t.splitlines():
        k, _, v = line.partition(":")
        f = v.split()
        if not f or not f[0].isdigit():
            continue
        kv[k] = int(f[0]) * (1024 if len(f) > 1 and f[1].lower() == "kb" else 1)
    if "MemTotal" not in kv or "MemAvailable" not in kv:
        return None
    return {"total": kv["MemTotal"], "used": kv["MemTotal"] - kv["MemAvailable"]}


def read_uptime():
    t = _read(f"{PROC}/uptime")
    return int(float(t.split()[0])) if t else None


def read_load():
    t = _read(f"{PROC}/loadavg")
    return [float(x) for x in t.split()[:3]] if t else None


def read_temp():
    """Hottest thermal zone / hwmon temp in C, or None."""
    vals = []
    for p in glob.glob(f"{SYS}/class/thermal/thermal_zone*/temp") + \
             glob.glob(f"{SYS}/class/hwmon/hwmon*/temp*_input"):
        t = _read(p)
        if t and t.strip().lstrip("-").isdigit():
            vals.append(int(t) / 1000)
    return round(max(vals), 1) if vals else None


def parse_net_dev(text):
    out = {}
    for line in text.splitlines()[2:]:
        name, _, rest = line.partition(":")
        f = rest.split()
        if len(f) >= 9:
            out[name.strip()] = (int(f[0]), int(f[8]))  # rx, tx bytes
    return out


def read_net_dev():
    t = _read(f"{PROC}/net/dev")
    return parse_net_dev(t) if t else None


def iface_up(name):
    t = _read(f"{SYS}/class/net/{name}/operstate")
    return bool(t) and t.strip() == "up"


_VIRTUAL = ("lo", "docker", "veth", "br-", "virbr", "tun", "tap", "vmnet", "podman", "cni", "flannel")


def default_route_iface():
    """Interface of the lowest-metric default route in /proc/net/route, or None."""
    t = _read(f"{PROC}/net/route")
    best = None
    for line in (t or "").splitlines()[1:]:
        f = line.split()
        try:
            if len(f) >= 7 and f[1] == "00000000" and int(f[3], 16) & 1:  # RTF_UP
                metric = int(f[6])
                if best is None or metric < best[0]:
                    best = (metric, f[0])
        except ValueError:
            continue
    return best[1] if best else None


def primary_iface(devs):
    """Default-route interface if up; else first non-virtual up interface (sorted, deterministic)."""
    d = default_route_iface()
    if d and d in devs and iface_up(d):
        return d
    cands = sorted(n for n in devs if not n.startswith(_VIRTUAL) and iface_up(n))
    return cands[0] if cands else None
