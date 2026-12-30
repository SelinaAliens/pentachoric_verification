# Paper 33, version 2: audit scripts and outputs

These files back version 2 of Paper 33, "The Pentachoric Verification Protocol on 19 Qubits: A Z3 Cyclic Read-Out in Simulation, with Controls and a Random-Circuit Baseline" (new version of Zenodo 10.5281/zenodo.19855553).

| File | What it does |
|---|---|
| `p33_exact.py` | Exact (shot-noise-free) write-read matrices, controls (no dynamics, two and three periods, no tunnel, read u_D) and a 20-circuit random baseline. Output: `p33_exact_output.txt`. |
| `p33_checks.py` | Recomputes the significance figures of the archived noisy runs in `../results/` and the dependence on the other sites' labels. Output: `p33_checks_output.txt`. |
| `p33_more.py` | Isolated merkabits, triangle-coupling scan, 100-circuit random baseline, and a trajectory simulation of the noisy read-out. Output: `p33_more_output.txt`. Takes several minutes. |
| `p33_single.py` | Single-merkabit unitary over one to three Coxeter periods and the sum of the phase-gate angles. Output: `p33_single_output.txt`. |
| `make_p33_figures_v2.py`, `fig2_v3.py` | Figures 3 and 5, and Figure 2, of version 2. |
| `AUDIT_FINDINGS.md` | The audit findings, first and second pass. |

## Running

The circuit builder is in `github.com/SelinaAliens/tesseract_quantum_implementation` (`cirq/run_p4s_tesseract_memory_cirq.py`). Clone that repository beside this one, or set the environment variable `TESSERACT_CIRQ` to its `cirq` folder.

    pip install cirq-core==1.5.0 numpy matplotlib
    python p33_exact.py
    python p33_checks.py
    python p33_single.py
    python p33_more.py 400 10

The scripts run on Python 3.10 and later; they load the builder with a small patch for an f-string that otherwise needs Python 3.12.
