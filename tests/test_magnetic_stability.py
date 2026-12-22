"""Check the Task 6 design independently of the new solver results."""
import json
from zipfile import ZipFile

import pytest

from domains.magnetics.qe_inputs import deck
from domains.magnetics.stability_analysis import difference, track
from domains.magnetics.stability_inputs import fixed_jobs, next_seed, origins
from domains.magnetics.stability_jobs import collect, replay


def changes(left, right):
    a, b = left.decode().splitlines(), right.decode().splitlines()
    assert len(a) == len(b)
    return [x.strip().split()[0] for x, y in zip(a, b) if x != y]


def test_matched_starts_and_numerical_controls():
    decks = {(group, key): data for group, key, _, _, data in fixed_jobs()}
    assert len(decks) == 11
    assert changes(decks["matched", "low"], decks["matched", "high"]) == [
        f"starting_magnetization({i})" for i in (1, 2, 3)]
    for key in ("short421", "long421"):
        a, b, c, d = [decks[g, key] for g in ("reference", "cutoffs", "mesh", "baseline")]
        assert changes(a, b) == ["ecutwfc", "ecutrho"]
        assert changes(b, c) == ["4"]
        assert b"4 4 4 1 1 1" in b and b"8 8 6 1 1 1" in c
        assert changes(c, d) == ["degauss"]
    for data in decks.values():
        assert b"calculation = 'scf'" in data and b"&CELL" not in data
        assert b"tot_magnetization" not in data


def test_step_carries_sites_and_species_averages():
    a = origins()[1]
    seed = next_seed(a, 4.23)
    assert json.loads(seed["cell"])[2][2] == pytest.approx(a["c"]-.04)
    spin = json.loads(seed["local magnetization"])
    assert spin[:4] == pytest.approx([sum(a["site_moments_muB"][:4])/4]*4)
    assert b"restart_mode = 'from_scratch'" in deck(seed, 4.23, "pilot")
    with pytest.raises(ValueError):
        next_seed(dict(a, site_moments_muB=None), 4.23)


def test_three_required_observables_and_common_period():
    a = origins()[1]
    assert difference(dict(a, moment=-a["moment"]), a)["match"]
    for key, delta in [("c", .011), ("moment", .051), ("energy", .501)]:
        assert not difference(dict(a, **{key: a[key]+delta}), a)["match"]
    with pytest.raises(ValueError):
        difference(a, origins()[3])


def test_persistence_refutation_keeps_later_points():
    # Synthetic paired observables, no claim about the actual scan.
    periods = [4.21, 4.23, 4.25, 4.27, 4.29]
    up = [dict(origins()[1], period=p) for p in periods]
    down = [dict(origins()[0], period=p) for p in periods[::-1]]
    assert track(dict(up=up, down=down))["status"] == "ROBUST_SAMPLED"
    down[2] = dict(up[2])
    result = track(dict(up=up, down=down))
    assert (result["scope"], result["status"]) == ("sampled", "REFUTED")
    assert result["first_match_A"] == result["witness"]["period"] == 4.25
    assert len(result["pairs"]) == 5 and not result["pairs"][-1]["match"]
    down[0]["converged"] = False
    with pytest.raises(ValueError):
        track(dict(up=up, down=down))


def test_never_execute_or_extract_unknown_files(tmp_path):
    with pytest.raises(FileNotFoundError):
        collect(tmp_path)
    assert not list(tmp_path.iterdir())
    f = tmp_path / "invalid.zip"
    with ZipFile(f, "x") as z:
        z.writestr("../unwanted", "bad")
    with pytest.raises(ValueError, match="archive members"):
        replay(f)
