"""Synthetic QEXSD fixtures for the endpoint reader. No DFT data here."""
from math import sqrt

import pytest

from domains.magnetics.qe_results import BOHR_A, read_result

LOG = """Program PWSCF v.7.5 starts
!    total energy              =     -15.50040000 Ry
     bfgs converged in   2 scf cycles and   1 bfgs steps
     Final enthalpy           =     -15.5004000000 Ry
     Final scf calculation at the relaxed structure.
!    total energy              =     -15.50000000 Ry
     JOB DONE.
"""


def sample():
    d = 4.21 / (sqrt(2) * BOHR_A)
    elements = "Mn Mn Mn Mn Ti Ti Sn Sn".split()
    atoms = "".join(f'<atom name="{el}" index="{i}">{i} 0 1</atom>'
                    for i, el in enumerate(elements, 1))
    moments = "".join(f'<SiteMagnetization atom="{i}" species="{el}">-0.1</SiteMagnetization>'
                      for i, el in enumerate(elements, 1))
    return f"""<qes:espresso xmlns:qes="urn:qes" Units="Hartree atomic units">
<general_info><creator NAME="PWSCF" VERSION="7.5"/></general_info>
<input><control_variables><calculation>vc-relax</calculation></control_variables></input>
<step><total_energy><etot>1</etot></total_energy></step>
<output>
  <convergence_info>
    <scf_conv><convergence_achieved>true</convergence_achieved></scf_conv>
    <opt_conv><convergence_achieved>true</convergence_achieved></opt_conv>
  </convergence_info>
  <atomic_structure nat="8">
    <atomic_positions>{atoms}</atomic_positions>
    <cell><a1>{d} {d} 0</a1><a2>{-d} {d} 0</a2><a3>0 0 12</a3></cell>
  </atomic_structure>
  <magnetization>
    <lsda>true</lsda><noncolin>false</noncolin><spinorbit>false</spinorbit>
    <total>-4.5</total><absolute>7.0</absolute>
    <Scalar_Site_Magnetic_Moments nat="8">{moments}</Scalar_Site_Magnetic_Moments>
  </magnetization>
  <total_energy><etot>-7.75</etot></total_energy>
  <forces rank="2" dims="3 8">{"0 " * 23}-1.5D-4</forces>
  <stress rank="2" dims="3 3">0.01 0 0 0 0.01 0 0 0 -1.0e-6</stress>
</output>
<exit_status>0</exit_status></qes:espresso>"""


def write_run(root, xml, log=LOG):
    out = root / "scratch/mn2tisn.save"
    out.mkdir(parents=True)
    (out / "data-file-schema.xml").write_text(xml, encoding="utf-8")
    (root / "pw.out").write_text(log, encoding="utf-8")


def test_signed_total_energy_and_units(tmp_path):
    write_run(tmp_path, sample())
    r = read_result(tmp_path, 4.21)
    assert r["version"] == "7.5"
    assert r["converged"] is r["electronic_converged"] is r["ionic_converged"] is True
    assert r["c"] == pytest.approx(6.35012653)
    assert r["positions_angstrom"][0] == pytest.approx([0.52917721, 0, 0.52917721])
    assert r["energy"] == pytest.approx(-7.75*27211.38625/8)
    assert r["moment"] == -2.25 and r["site_moments_muB"] == [-0.1]*8
    assert r["stress_zz_kbar"] == pytest.approx(-0.294210157)
    assert r["max_force"] == pytest.approx(3e-4)
    assert r["basis_shift_meV_atom"] == pytest.approx(0.68028466)
    with pytest.raises(ValueError, match="geometry"):
        read_result(tmp_path, 4.29)


@pytest.mark.parametrize("old,new", [
    ("<scf_conv><convergence_achieved>true", "<scf_conv><convergence_achieved>false"),
    ("<opt_conv><convergence_achieved>true", "<opt_conv><convergence_achieved>false"),
    ("-1.0e-6", "-2.0e-6"), ("-1.5D-4", "2.51e-4"),
])
def test_unconverged_results_do_not_pass(tmp_path, old, new):
    write_run(tmp_path, sample().replace(old, new))
    assert read_result(tmp_path, 4.21)["converged"] is False


@pytest.mark.parametrize("old,new", [
    ("<a3>0 0", "<a3>0 0.1"), ('name="Mn"', 'name="Ti"'),
    ("<exit_status>0", "<exit_status>3"), ("-7.75", "NaN"),
    ("-7.75", "-7.8"), ("-4.5", "Inf"), ("Hartree", "Rydberg"),
    ("<lsda>true", "<lsda>false"), ("vc-relax", "scf"),
    ("-1.0e-6", ""), ("</output>", ""),
])
def test_incompatible_xml(tmp_path, old, new):
    write_run(tmp_path, sample().replace(old, new))
    with pytest.raises(ValueError):
        read_result(tmp_path, 4.21)


def test_missing_and_incomplete(tmp_path):
    with pytest.raises(ValueError, match="pw.out"):
        read_result(tmp_path, 4.21)
    write_run(tmp_path, sample(), LOG.replace("JOB DONE.", ""))
    with pytest.raises(ValueError, match="completed"):
        read_result(tmp_path, 4.21)
    (tmp_path / "pw.out").write_text(LOG.replace("Final scf", ""), encoding="utf-8")
    with pytest.raises(ValueError, match="final SCF"):
        read_result(tmp_path, 4.21)
