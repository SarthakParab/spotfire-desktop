import json, pytest
from services.common import sim
from services import spotfire_backend as be


def test_deterministic():
    assert sim.sample("normal", 5) == sim.sample("normal", 5)
    assert sim.sample("normal", 5) != sim.sample("normal", 6)

@pytest.mark.parametrize("name", sorted(sim.SCENARIOS))
def test_scenarios_in_range(name):
    for t in range(50):
        s = sim.sample(name, t)
        assert all(0 <= x <= 1 for x in s["cpu"]["cores"])
        assert 0 <= s["mem"]["used"] <= s["mem"]["total"]

def test_scenario_semantics():
    assert sim.sample("net_down", 1)["net"]["connected"] is False
    assert sim.sample("missing_sensors", 1)["temp_c"] is None
    assert sim.sample("high_cpu", 1)["cpu"]["total"] > 0.8
    assert sim.sample("high_mem", 1)["mem"]["used"] / sim.sample("high_mem", 1)["mem"]["total"] > 0.9

def test_unknown_scenario():
    with pytest.raises(ValueError):
        sim.sample("nope", 0)

def test_sim_frame_marked_and_json():
    f = json.loads(json.dumps(be.sim_frame("normal", 0)))
    assert f["mode"] == "sim" and f["v"] == 1 and f["scenario"] == "normal"
