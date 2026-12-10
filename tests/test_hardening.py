import pytest
from services import spotfire_backend as be
from services.system import collectors as c


@pytest.mark.parametrize("bad", ["0", "-1", "nan", "inf", "abc"])
def test_interval_rejected(bad):
    with pytest.raises(SystemExit):
        be.main(["--interval", bad, "--count", "1"])


def test_count_negative_rejected():
    with pytest.raises(SystemExit):
        be.main(["--count", "-1"])


def test_cpu_stat_malformed_lines_skipped():
    t = "cpu  1 2\ncpu0 a b c d e f g h\ncpufreq 1 2 3 4 5 6 7 8\ncpu1 10 0 10 70 10 0 0 0\n"
    assert c.parse_cpu_stat(t) == {"cpu1": (80, 100)}


def test_meminfo_malformed_and_unitless(tmp_path, monkeypatch):
    (tmp_path / "meminfo").write_text("Garbage\nHugePages_Total: 5\nBad: x kB\nMemTotal: 100 kB\nMemAvailable: 40 kB\n")
    monkeypatch.setattr(c, "PROC", str(tmp_path))
    assert c.read_mem() == {"total": 102400, "used": 61440}


def _fake_net(tmp_path, monkeypatch, up, route):
    for n in up:
        d = tmp_path / "class/net" / n; d.mkdir(parents=True)
        (d / "operstate").write_text("up\n")
    (tmp_path / "net").mkdir(exist_ok=True)
    (tmp_path / "net/route").write_text("Iface Destination Gateway Flags RefCnt Use Metric\n" + route)
    monkeypatch.setattr(c, "PROC", str(tmp_path)); monkeypatch.setattr(c, "SYS", str(tmp_path))


def test_primary_iface_uses_default_route(tmp_path, monkeypatch):
    _fake_net(tmp_path, monkeypatch, ["docker0", "eth0", "wlan0"],
              "wlan0 00000000 0100A8C0 0003 0 0 600\neth0 00000000 0100A8C0 0003 0 0 100\n")
    devs = {"docker0": (0, 0), "eth0": (0, 0), "wlan0": (0, 0)}
    assert c.primary_iface(devs) == "eth0"  # lowest metric


def test_primary_iface_fallback_skips_virtual(tmp_path, monkeypatch):
    _fake_net(tmp_path, monkeypatch, ["docker0", "veth12", "enp3s0", "wlan0"], "")
    devs = {n: (0, 0) for n in ["docker0", "veth12", "enp3s0", "wlan0", "lo"]}
    assert c.primary_iface(devs) == "enp3s0"
