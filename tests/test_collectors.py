from services.system import collectors as c

STAT1 = "cpu  100 0 100 800 0 0 0 0\ncpu0 50 0 50 400 0 0 0 0\nintr 1\n"
STAT2 = "cpu  200 0 200 900 0 0 0 0\ncpu0 100 0 100 450 0 0 0 0\nintr 2\n"

def test_cpu_usage():
    u = c.cpu_usage(c.parse_cpu_stat(STAT1), c.parse_cpu_stat(STAT2))
    assert u["cpu"] == 0.667 and u["cpu0"] == 0.667

def test_cpu_usage_zero_delta():
    s = c.parse_cpu_stat(STAT1)
    assert c.cpu_usage(s, s)["cpu"] == 0.0

def test_net_dev_parse():
    t = "h1\nh2\n  lo: 10 0 0 0 0 0 0 0 20 0 0 0 0 0 0 0\neth0: 1000 1 0 0 0 0 0 0 2000 1 0 0 0 0 0 0\n"
    assert c.parse_net_dev(t) == {"lo": (10, 20), "eth0": (1000, 2000)}

def test_unavailable_returns_none(tmp_path, monkeypatch):
    monkeypatch.setattr(c, "PROC", str(tmp_path / "missing"))
    monkeypatch.setattr(c, "SYS", str(tmp_path / "missing"))
    assert c.read_mem() is None and c.read_uptime() is None and c.read_load() is None
    assert c.read_cpu_stat() is None and c.read_net_dev() is None and c.read_temp() is None

def test_temp_from_fake_sysfs(tmp_path, monkeypatch):
    z = tmp_path / "class/thermal/thermal_zone0"; z.mkdir(parents=True)
    (z / "temp").write_text("61500\n")
    monkeypatch.setattr(c, "SYS", str(tmp_path))
    assert c.read_temp() == 61.5

def test_mem(tmp_path, monkeypatch):
    (tmp_path / "meminfo").write_text("MemTotal: 1000 kB\nMemAvailable: 400 kB\n")
    monkeypatch.setattr(c, "PROC", str(tmp_path))
    assert c.read_mem() == {"total": 1024000, "used": 614400}
