# Frozen elemental inputs

[Magpie tables in matminer](https://github.com/hackingmaterials/matminer/tree/9b46b2d85e0bb276e1bbe5affdb7f3e7e2d6050a/src/matminer/utils/data_files/magpie_elementdata/)
at commit `9b46b2d85e0bb276e1bbe5affdb7f3e7e2d6050a` supply all 23 elements
in the Heusler vocabulary. See [Ward et al.](https://doi.org/10.1038/npjcompumats.2016.28)
and the [table notes](https://github.com/hackingmaterials/matminer/blob/9b46b2d85e0bb276e1bbe5affdb7f3e7e2d6050a/src/matminer/utils/data_files/magpie_elementdata/README.txt).
Each row is a lookup by element symbol. All retained cells are present.
There is no imputation, compound measurement or DFT output in this file.

| Column | Magpie table stem | Meaning |
|---|---|---|
| period | Row | Periodic table row |
| radius | CovalentRadius | Covalent radius in pm |
| chi | Electronegativity | Dimensionless Pauling electronegativity |
| mass | AtomicWeight | Relative atomic mass |
| s, p, d, f | NsValence, NpValence, NdValence, NfValence | Tabulated electron counts for each subshell type |

The upstream notes express uncertainty about the electronegativity scale.
All 23 values match the [Iowa State Pauling chart](https://faculty.sites.iastate.edu/tec/files/inline-files/L7%20L8%20-%20Bonding%202%20%26%203.pdf#page=22),
including 2.33 for Pb. Magpie counts filled shells in some heavier elements.
For instance, Al, Ga and Tl each contribute three electrons in the study's
site-counting convention. Their Magpie (d, f) pairs are (0, 0), (10, 0)
and (10, 14). Keep `GROUP` for the Slater–Pauling count. These descriptors
can also distinguish element identities and do not establish electronic
occupations in a crystal.

## Reproduce the projection

From the Lakatos root, pass the path to the pinned checkout's
`src/matminer/utils/data_files/magpie_elementdata` directory.

```sh
python -B -S -c "import sys, pathlib; from domains.magnetics.elements import DATA, load_elements, project_elements; load_elements(); assert project_elements(pathlib.Path(sys.argv[1])) == (DATA / 'elements.csv').read_text(encoding='ascii')" /path/to/magpie_elementdata
```

The extractor reads one-based atomic-number lines, following
[MagpieData](https://github.com/hackingmaterials/matminer/blob/9b46b2d85e0bb276e1bbe5affdb7f3e7e2d6050a/src/matminer/utils/data.py).
It strips surrounding whitespace and keeps each number as printed.
The loader checks the CSV's SHA-256 after converting CRLF to LF.

## [matminer license](https://github.com/hackingmaterials/matminer/blob/9b46b2d85e0bb276e1bbe5affdb7f3e7e2d6050a/LICENSE)

```text
matminer Copyright (c) 2015, The Regents of the University of
California, through Lawrence Berkeley National Laboratory (subject
to receipt of any required approvals from the U.S. Dept. of Energy).
All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions
are met:

(1) Redistributions of source code must retain the above copyright
notice, this list of conditions and the following disclaimer.

(2) Redistributions in binary form must reproduce the above
copyright notice, this list of conditions and the following
disclaimer in the documentation and/or other materials provided with
the distribution.

(3) Neither the name of the University of California, Lawrence
Berkeley National Laboratory, U.S. Dept. of Energy nor the names of
its contributors may be used to endorse or promote products derived
from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
"AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS
FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE
COPYRIGHT OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT,
INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING,
BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN
ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
POSSIBILITY OF SUCH DAMAGE.

You are under no obligation whatsoever to provide any bug fixes,
patches, or upgrades to the features, functionality or performance
of the source code ("Enhancements") to anyone; however, if you
choose to make your Enhancements available either publicly, or
directly to Lawrence Berkeley National Laboratory or its
contributors, without imposing a separate written license agreement
for such Enhancements, then you hereby grant the following license:
a  non-exclusive, royalty-free perpetual license to install, use,
modify, prepare derivative works, incorporate into other computer
software, distribute, and sublicense such enhancements or derivative
works thereof, in binary and source code form.
```
