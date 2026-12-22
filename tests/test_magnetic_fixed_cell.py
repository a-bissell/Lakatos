"""Synthetic Task 6 fixed-cell fixtures; no experimental or computed results."""
import pytest

from domains.magnetics.fixed_cell import read_fixed
from domains.magnetics.qe_results import BOHR_A

DECK = b"""&CONTROL
 calculation = 'scf'
 restart_mode = 'from_scratch'
/
&SYSTEM
 ibrav = 0
 nat = 8
 ntyp = 3
 nspin = 2
 starting_magnetization(1) = 0.13
 starting_magnetization(2) = -0.06
 starting_magnetization(3) = -0.005
 ecutwfc = 70
 ecutrho = 700
 occupations = 'smearing'
 smearing = 'mv'
 degauss = 0.015
/
ATOMIC_SPECIES
Mn 55 Mn.UPF
Ti 48 Ti.UPF
Sn 119 Sn.UPF
CELL_PARAMETERS angstrom
3 3 0
-3 3 0
0 0 6.5
ATOMIC_POSITIONS crystal
Mn 0.5 0 0.25
Mn 0 0.5 0.75
Mn 0.5 0 0.75
Mn 0 0.5 0.25
Ti 0 0 0.5
Ti 0.5 0.5 0
Sn 0 0 0
Sn 0.5 0.5 0.5
K_POINTS automatic
8 8 6 1 1 1
"""
LOG = """     Program PWSCF v.7.5 starts
     total energy              =     -19.91000000 Ry
     total magnetization       =      5.13 Bohr mag/cell
!    total energy              =     -20.00000000 Ry
     total magnetization       =     -5.13 Bohr mag/cell
     absolute magnetization    =      6.91 Bohr mag/cell
     convergence has been achieved in  17 iterations
     JOB DONE.
"""


def sample():
    labels = "Mn Mn Mn Mn Ti Ti Sn Sn".split()
    xyz = [(1.5, 1.5, 1.625), (-1.5, 1.5, 4.875), (1.5, 1.5, 4.875), (-1.5, 1.5, 1.625),
           (0, 0, 3.25), (0, 3, 0), (0, 0, 0), (0, 3, 3.25)]
    atoms = "".join(f'<atom name="{el}" index="{i}">{x/BOHR_A} {y/BOHR_A} {z/BOHR_A}</atom>'
                    for i, (el, (x, y, z)) in enumerate(zip(labels, xyz), 1))
    moments = "".join(f'<SiteMagnetization atom="{i}" species="{el}">-0.5</SiteMagnetization>'
                      for i, el in enumerate(labels, 1))
    species = "".join(f'<species name="{el}"><pseudo_file>{el}.UPF</pseudo_file>'
                      f'<starting_magnetization>{spin}</starting_magnetization></species>'
                      for el, spin in zip(["Mn", "Ti", "Sn"], [.13, -.06, -.005]))
    d = 3 / BOHR_A
    structure = f"""<atomic_structure nat="8">
      <atomic_positions>{atoms}</atomic_positions>
      <cell><a1>{d} {d} 0</a1><a2>{-d} {d} 0</a2><a3>0 0 {6.5/BOHR_A}</a3></cell>
    </atomic_structure>"""
    spin = "<lsda>true</lsda><noncolin>false</noncolin><spinorbit>false</spinorbit>"
    return f"""<qes:espresso xmlns:qes="urn:qes" Units="Hartree atomic units">
<general_info><creator NAME="PWSCF" VERSION="7.5"/></general_info>
<input>
  <control_variables><calculation>scf</calculation>
    <restart_mode>from_scratch</restart_mode></control_variables>
  <dft><functional>PBE</functional></dft>
  <bands><smearing degauss="0.0075">mv</smearing><occupations>smearing</occupations></bands>
  <basis><ecutwfc>35</ecutwfc><ecutrho>350</ecutrho></basis>
  <k_points_IBZ><monkhorst_pack nk1="8" nk2="8" nk3="6" k1="1" k2="1" k3="1"/></k_points_IBZ>
  <spin>{spin}</spin><atomic_species ntyp="3">{species}</atomic_species>
  {structure}
</input>
<output>
  <convergence_info><scf_conv><convergence_achieved>true</convergence_achieved>
    <n_scf_steps>17</n_scf_steps></scf_conv></convergence_info>
  {structure}
  <magnetization>{spin}<total>-5.134</total><absolute>6.91</absolute>
    <Scalar_Site_Magnetic_Moments nat="8">{moments}</Scalar_Site_Magnetic_Moments>
  </magnetization>
  <total_energy><etot>-1.0D1</etot></total_energy>
  <forces rank="2" dims="3 8">{"0 " * 23}-1.5D-3</forces>
  <stress rank="2" dims="3 3">0.01 0 0 0 0.01 0 0 0 -1.0e-5</stress>
</output>
<exit_status>0</exit_status></qes:espresso>"""


def write_run(root, xml, log=LOG):
    out = root / "scratch/mn2tisn.save"
    out.mkdir(parents=True)
    (out / "data-file-schema.xml").write_text(xml, encoding="utf-8")
    (root / "pw.out").write_text(log, encoding="utf-8")


def test_fixed_cell_reports_residuals_without_relaxation_verdict(tmp_path):
    write_run(tmp_path, sample())
    r = read_fixed(tmp_path, DECK)
    assert r["electronic_converged"] and r["iterations"] == 17 and r["version"] == "7.5"
    assert "converged" not in r and "ionic_converged" not in r
    assert r["c"] == pytest.approx(6.5)
    assert r["cell_angstrom"][1] == pytest.approx([-3, 3, 0])
    assert r["positions_angstrom"][1] == pytest.approx([-1.5, 1.5, 4.875])
    assert r["moment"] == pytest.approx(-2.567) and r["site_moments_muB"] == [-.5]*8
    assert r["energy"] == pytest.approx(-10*27211.38625/8)
    assert r["stress_zz_kbar"] == pytest.approx(-2.94210157)
    assert r["max_force"] == pytest.approx(.003) and r["max_force_unit"] == "Ry/Bohr"


@pytest.mark.parametrize("old,new", [
    ("JOB DONE.", ""), ("JOB DONE.", "JOB DONE.\nJOB DONE."),
    ("JOB DONE.", "JOB DONE.\nProgram PWSCF v.7.5 starts"),
    ("-20.00000000", "-20.00000015"), ("-5.13", "5.13"), ("-5.13", "-5.14"),
    ("-5.13", "NaN"), ("17 iterations", "16 iterations"),
    ("convergence has been achieved", "convergence NOT achieved"),
    ("!    total energy", "!    total energy = -20 Ry\n!    total energy"),
])
def test_reject_incomplete_or_inconsistent_log(tmp_path, old, new):
    write_run(tmp_path, sample(), LOG.replace(old, new))
    with pytest.raises(ValueError):
        read_fixed(tmp_path, DECK)


@pytest.mark.parametrize("old,new", [
    ("<exit_status>0", "<exit_status>1"), ("<calculation>scf", "<calculation>nscf"),
    ('ntyp="3"', 'ntyp="4"'), ("Mn.UPF", "wrong.UPF"),
    ("<convergence_achieved>true", "<convergence_achieved>false"), ("<lsda>true", "<lsda>false"),
    ("<starting_magnetization>-0.06", "<starting_magnetization>0.06"),
    ("-1.5D-3", "NaN"), ("-1.0e-5", "Inf"), ("-1.0D1", "NaN"), ("</output>", ""),
])
def test_reject_incompatible_xml(tmp_path, old, new):
    xml = sample()
    assert old in xml
    write_run(tmp_path, xml.replace(old, new, 1))
    with pytest.raises(ValueError):
        read_fixed(tmp_path, DECK)


@pytest.mark.parametrize("old,new", [
    ('nk3="6"', 'nk3="8"'), (' k2="1"', ' k2="0"'), ("0.0075", "0.015"),
    ("<ecutwfc>35", "<ecutwfc>70"), ("<ecutrho>350", "<ecutrho>700"),
    ("PBE", "LDA"), ("from_scratch", "restart"), (">mv<", ">gaussian<"),
    ("<occupations>smearing", "<occupations>fixed"),
])
def test_reject_mismatched_electronic_protocol(tmp_path, old, new):
    xml = sample()
    assert old in xml
    write_run(tmp_path, xml.replace(old, new))
    with pytest.raises(ValueError):
        read_fixed(tmp_path, DECK)


@pytest.mark.parametrize("section", ["input", "output"])
@pytest.mark.parametrize("old,new", [
    ('name="Sn" index="8"', 'name="Ti" index="8"'), ("<a3>0 0 ", "<a3>0 0 1"),
    ('index="7">0.0 ', 'index="7">0.1 '), ("<spinorbit>false", "<spinorbit>true"),
])
def test_reject_changed_geometry_or_spin(tmp_path, section, old, new):
    head, tail = sample().split(f"<{section}>")
    assert old in tail.split(f"</{section}>")[0]
    write_run(tmp_path, head + f"<{section}>" + tail.replace(old, new, 1))
    with pytest.raises(ValueError):
        read_fixed(tmp_path, DECK)


@pytest.mark.parametrize("old,new", [
    (b"'scf'", b"'vc-relax'"), (b"nspin = 2", b"nspin = 1"),
    (b"8 8 6", b"4 4 4"), (b"0.015", b"0.02"), (b"ecutwfc = 70", b"ecutwfc = 55"),
    (b"6.5", b"6.51"), (b"0.25", b"0.24"), (b"Sn 0 0 0", b"Mn 0 0 0"),
])
def test_reject_wrong_deck(tmp_path, old, new):
    write_run(tmp_path, sample())
    with pytest.raises(ValueError):
        read_fixed(tmp_path, DECK.replace(old, new))


def test_missing_results(tmp_path):
    with pytest.raises(ValueError, match="pw.out"):
        read_fixed(tmp_path, DECK)
    (tmp_path / "pw.out").write_text(LOG, encoding="utf-8")
    with pytest.raises(ValueError, match="QEXSD"):
        read_fixed(tmp_path, DECK)
