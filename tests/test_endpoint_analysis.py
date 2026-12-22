"""Synthetic observations only. No electronic structure calculation is involved."""
import json

import pytest

from domains.magnetics.endpoint_analysis import PERIODS, SEEDS, analyze, compare


def observations(gaps=(-4, 5), settings="baseline"):
    rows = []
    for p, gap in zip(PERIODS, gaps):
        # Seed origins deliberately disagree with two final shapes.
        for seed, c, m, energy in zip(SEEDS, (6.7, 6.1, 6.8), (-3.1, 2, 3), (gap+2, 0, gap)):
            rows.append(dict(seed=seed, period=p, c=c, energy=energy-7000, moment=m,
                             converged=True, settings=settings))
    return rows


@pytest.mark.parametrize("gaps, expected", [
    ((-4, 5), "predicted_reversal"), ((5, -4), "opposite_reversal"),
    ((3, 4), "same_preference"), ((-5, -4), "same_preference"),
    ((-1, 4), "unresolved"), ((-5, 1), "unresolved"), ((0, 0), "unresolved")])
def test_lowest_final_family_energies_and_signed_moment(gaps, expected):
    rows = observations(gaps)
    result = analyze(rows)
    assert result == analyze(list(reversed(rows)))
    assert json.loads(json.dumps(result, allow_nan=False)) == result
    assert result["status"] == expected
    for ep, gap in zip(result["endpoints"], gaps):
        assert ep["gap_meV_atom"] == gap
        assert ep["min_contrast_muB_fu"] == 1
        assert ep["states"][0]["family"] == "elongated"
        assert ep["states"][1]["family"] == "short"
        if abs(gap) <= 1:
            assert ep["status"] == "energy_unresolved"


def test_indistinguishable_and_single_family():
    rows = observations()
    for i, row in enumerate(rows):
        row.update(c=6.17+i*.002, moment=(-1)**i * 2, energy=-7000+i*.2)
    assert analyze(rows)["status"] == "indistinguishable_observables"
    rows[0]["energy"] -= .2  # all-pairs spread fails even though adjacent pairs agree
    report = analyze(rows)
    assert report["status"] == "unresolved"
    assert report["endpoints"][0]["status"] == "single_family"


@pytest.mark.parametrize("change, status", [
    (dict(c=6.34), "unresolved_shape"), (dict(moment=-2.9), "weak_or_reversed_contrast"),
    (dict(moment=0), "weak_or_reversed_contrast")])
def test_one_plausible_pair_does_not_override_an_ambiguous_third(change, status):
    rows = observations()
    rows[0].update(change)
    report = analyze(rows)
    assert report["status"] == "unresolved"
    assert report["endpoints"][0]["status"] == status
    assert report["endpoints"][0]["gap_meV_atom"] is None


@pytest.mark.parametrize("change", [
    dict(c=0), dict(moment=True), dict(energy=float("nan")), dict(moment=float("inf")),
    dict(period=4.25), dict(seed="?"), dict(settings=" "), dict(settings="other"),
    dict(converged=1), dict(converged=False)])
def test_invalid_inputs_fail_closed(change):
    rows = observations()
    rows[0].update(change)
    with pytest.raises(ValueError):
        analyze(rows)


def test_exactly_six_independent_rows():
    rows = observations()
    for bad in (rows[:-1], rows + rows[:1], rows[:5] + rows[:1]):
        with pytest.raises(ValueError):
            analyze(bad)


def test_settings_comparison_relative_energies_and_spin_inversion():
    base = observations()
    tight = observations((-4.5, 5), "tight")
    for row in tight:
        row["energy"] += 100
        row["moment"] *= -1
    result = compare(base, tight)
    assert result["status"] == "predicted_reversal"
    assert result["checks"][0]["gap_drift_meV_atom"] == .5
    assert compare(base, observations((-.5, 5), "tight"))["status"] == "unresolved"
    assert compare(observations((3, 4)), observations((-3, -4), "tight"))["status"] == "inconsistent"
    with pytest.raises(ValueError, match="distinct settings"):
        compare(base, base)


@pytest.mark.parametrize("change", [dict(energy=-7005), dict(moment=-3.3), dict(c=6.73)])
def test_drift_even_if_signs_unchanged(change):
    tight = observations(settings="tight")
    tight[0].update(change)
    assert analyze(tight)["status"] == "predicted_reversal"
    assert compare(observations(), tight)["status"] == "inconsistent"
