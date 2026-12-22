"""Check the element vocabulary, descriptor conventions and data pin."""
import pytest

from domains.magnetics.branch_data import GROUP
from domains.magnetics.elements import (ATOMIC_NUMBER, DATA, TABLES, Element,
                                        load_elements, project_elements)


def test_element_inputs():
    elements = load_elements()
    assert elements.keys() == GROUP.keys() == ATOMIC_NUMBER.keys()
    assert len(elements) == 23
    assert elements["Cr"] == Element(4, 139, 1.66, 51.9961, 1, 0, 5, 0)
    assert elements["Pb"] == Element(6, 146, 2.33, 207.2, 2, 2, 10, 14)
    for symbol, atom in elements.items():
        assert atom.s + (atom.p or atom.d) == GROUP[symbol]


def test_projection_uses_atomic_number_and_preserves_precision(tmp_path):
    for i, name in enumerate(TABLES):
        lines = [f" {z}.{i}0 " for z in range(1, 83)]
        (tmp_path / f"{name}.table").write_text("\n".join(lines), encoding="ascii")
    csv = project_elements(tmp_path).splitlines()
    assert csv[1] == "Al,13.00,13.10,13.20,13.30,13.40,13.50,13.60,13.70"
    assert csv[-1].startswith("Pb,82.00,")


def test_element_pin(tmp_path):
    path = tmp_path / "elements.csv"
    raw = (DATA / path.name).read_text(encoding="ascii").replace("\n", "\r\n")
    path.write_bytes(raw.encode("ascii"))
    assert load_elements(path) == load_elements()
    path.write_bytes(raw.replace("1.61", "1.63").encode("ascii"))
    with pytest.raises(ValueError, match="unrecognized"):
        load_elements(path)
