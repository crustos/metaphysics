# sympy_models/: the knowledge base

Symbolic models, a graph of equations and quantities, and one paper built from them, merged from the
[openai_math_yang_mills](https://github.com/brentharts/openai_math_yang_mills) fork (same author, MIT-licensed tables from RosettaMath).
Each model builds its equations as sympy expressions, checks them symbolically and registers them. The checks test that
formulas are consistent with each other; they do not re-prove any paper.

    pip install -r sympy_models/requirements.txt
    python3 sympy_models/export.py          # run every model, write sympy_models/build/
    python3 sympy_models/export.py --pdf    # also build equations_document.pdf and concise_document.pdf (pdflatex)
    make kb                                 # the same, from the repository root

## What is here

| file | role |
|---|---|
| `knowledgebase.py` | the graph: equations, quantities, DENOTES "readings", repository entries, `solve_for`, `join`, `all_joins`, `families`, `collisions`, `dimension_report`, `refusals`, `selftest` |
| `eqlib.py` | the `Equation` registry (`REGISTRY`, `SOURCE_KINDS`, `latex_str`) that models register into |
| `document.py`, `kbdoc.py` | turn the registry and the graph into LaTeX (`build/`) |
| `concise.py`, `carcassi_paper.py`, `concise_document.tex` | the paper "A Generated Knowledge Base: Building on G. Carcassi" (20 pages); `carcassi_paper.py` writes the sections on Carcassi, `concise.py` the rest and the appendices |
| `kb_carcassi.py` | Carcassi's equations as graph data: quantities, eleven equations, readings, links, references |
| `explore/` | eight exploration scripts, each returns a `Result` with checks; `concise.py` runs them all |
| `models/` | 29 models. From the book (45 statements, 188 checks): `carcassi.py` (the notes, 16 statements), `carcassi_bridges.py` (library readings, joins, the tilings bridge, recent references, 7), `classical_counting.py` (counting labels, the classical uncertainty relation, 5), `classical_relativistic.py` (invariant Hamiltonian, kinematics, Lorentz force, anti-states, 7), `complex_inner_product.py` (the reference card and the relabelling of fragments, 6), `irreducible_evolution.py` (projections, Schroedinger as Hamilton, the Klein-Gordon sketch, 4). `gauging_monotile.py` recomputes eight statements of the Hartshorn-Romanov paper and its repository (among them the area of the tile and the vertex count of the register). The rest are the ones the paper and the knowledge base need (tilings, Yang-Mills scaling, E8, gauge, Hopf). A model that exports `BRIDGES` must be listed in `knowledge.BRIDGE_MODELS` and sort before `knowledge` |
| `pictures.py` | the four figures of the paper (needs matplotlib) |
| `equations_document.tex` | the long document: every registered equation, by source entry |

## What was left out

The quantum-gravity (`qg_*`) and SU(2) lattice (`su2_*`) models and their paper `qgravity_document.tex` were not copied, so `export.py` no longer builds that document. Some knowledge-base entries still name those models in their source strings (for example `models/qg_einstein4.py`); the names are provenance notes, and nothing imports them.

## Paths into the OpenAI release

`knowledgebase.py` cites entries of the OpenAI math release by number, with links into `https://github.com/openai/math`. `PREPRINTS` and `CONTENTS.md` (expected next to this directory) are the release's own files; they are not part of this repository, so the code that looks for them finds nothing and the build does not depend on them. The entry numbers and links are as in the fork and were not rechecked against the release here.
