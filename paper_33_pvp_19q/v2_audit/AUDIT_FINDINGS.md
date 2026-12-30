# Paper 33 (Zenodo 19855553): audit, 2026-11-16

Audit of "The Merkabit Quantum Computing Architecture: Tesseract-Only Memory, Pentachoric Verification, and a Native Z3 Cyclic Clock on 19 Qubits". Nothing here has been sent or published; the paper and repositories are unchanged.

Method: full read of the Zenodo PDF; exact (shot-noise-free) recomputation with the paper's own circuit builder; recomputation of the noisy-run statistics from the published JSON files; controls and a random-circuit baseline. Scripts: `p33_exact.py`, `p33_checks.py`; their outputs are the two `.txt` files.

## What reproduces

- The ideal write-read matrix (Table 3) and the cycled gap: exact +0.1618 at J_mem = 0.5 (paper: +0.1593 sampled, 0.16182 exact).
- The J_mem sweep: exact 0.1066, 0.1683, 0.1667, 0.1618 at J = 0.25, 0.65, 0.75, 1.0.
- The noisy-run gaps and sigma figures recompute from the published JSON files.

## Findings

1. **No hardware run exists for Observable 22.** "IBM Heron r2" and "IBM Eagle r3" are simulations with uniform depolarising noise (p = 0.003, 0.005). The body says so (section 5.2, Methods); the abstract, Table 7 and Figure 5 label them as platforms. Papers 37 and 38 call the result "hardware-validated on IBM Eagle r3 and Heron r2", which is not correct.
2. **Stages T and P pass by construction.** The database merkabit D receives no gates except one iSWAP^J on (u_C, v_D). With the tunnel off, v_D stays |00>; u_D is never touched. Every cell is exactly 1/sqrt(3) = 0.5774 and the gap is identically zero. In simulation these two "gates" test nothing.
3. **The cycle does not persist with compute time.** n_compute = 1: argmax per row gamma, alpha, beta (the paper's cycle), gap +0.162. n_compute = 2: gamma, alpha, gamma, gap +0.036. n_compute = 3: beta, gamma, alpha (the opposite cycle), gap -0.097. "Chained three times, the pipeline returns to the original label" was not simulated; there is no chaining in the code.
4. **The cycle is marginal even at n_compute = 1.** Row alpha: gamma 0.655 against beta 0.629. The headline gap compares the cycled cells with the other six, three of which are the suppressed diagonal (0.42); cycled minus anti-cycled is +0.086, about half the headline gap. The stored state is mixed (purity about 0.5; fidelity with the "recognised" label 0.39 to 0.49).
5. **Under the Eagle noise level the cycle is not recovered by argmax** (rows give beta, alpha, beta), although the gap criterion passes.
6. **The read-out depends on the neighbours' labels.** With C = alpha and A, B = gamma, beta, the alpha row gives beta (0.673) above gamma (0.649).
7. **Random-circuit baseline.** With Haar-random within-site gates and the same tunnels, 3 of 20 circuits give a gap at or above 0.1618, and 2 of 20 give the same 3-cycle by argmax. With every triangle gate random, 0 of 20 reach the gap and 1 of 20 gives a 3-cycle.
8. **Two different sigma definitions in one table.** Ideal +39.7 is gap over binomial shot error (a function of the shot count; the simulation is deterministic). Heron +3.34 and Eagle +3.48 are gap over the spread of cell values within the matrix, not a measurement uncertainty. By shot noise they would be about 20 and 16.
9. **Without compute dynamics the matrix is diagonal** (0.667 on the diagonal, 0.527 off), which is what the script's docstring expected ("diagonal dominance"). The cyclic reading was adopted after the simulation.
10. **F criterion changed after the results.** The result files record WEAK PASS for Heron under the registered criterion; the paper reports STRONG PASS under the v3 plateau criterion. Disclosed in the paper. PREDICTION_v2.md is not in the repository.
11. **Text slips.** Section 5.5 says section 5.1 reports +0.1625 at J_mem = 1.0; section 5.1 reports +0.1593 at J_mem = 0.5. Section 6.3 attributes topology-independence to Paper 32 (it is Paper 31's). Section 11 paths (`pentachoric_verification_ibm/simulations/`) do not match the public repository (`paper_33_pvp_19q/ibm_sim/`). Anchor commits c8521bb, 470df4e and 9d0c19b are not in the public repositories.
12. **The published builder needs Python 3.12 or later** (an f-string with a backslash at line 292).

## Second pass (same day, after reading Paper 31)

Scripts: `p33_more.py`, `p33_single.py`; outputs in the matching `.txt` files. This pass revises findings 3, 5 and 7 above.

- **Paper 31 context.** Paper 31 already states that its signals oscillate with the number of Coxeter periods and that only one or two periods are usable, and that the directional signal exists without the tunnel. Finding 3 is therefore the negative answer to a question Paper 33 lists as open, not a contradiction of a measured result. Paper 31's lookup table agrees with the exact values from the Paper 32 re-run to two decimals.
- **Designed Z3 structure.** The phase-gate angles sum to exactly 2 pi over one Coxeter period (three steps of 2 pi / 3), and the phase gate is diagonal in the basis in which such a step shifts alpha -> beta -> gamma. The within-period Z3 structure of section 3.3.1 is built into the angle table.
- **Finding 5 revised.** An independent trajectory simulation with exact read-out probabilities reproduces the paper's noisy gaps (0.118 and 0.098 against the paper's 0.114 and 0.095). In the mean the cycle is retained by argmax at both noise levels, but the alpha row is not resolved: P0(gamma) - P0(beta) = +0.0049 +- 0.0037 at p = 0.003 and +0.0014 +- 0.0049 at p = 0.005 (ideal: +0.0166). The earlier statement that the cycle "is not recovered" at the Eagle level came from a sampled file and is withdrawn; "not resolved" is the supported statement.
- **The gap is mostly a single-merkabit effect; the full cycle is not.** With the triangle decoupled (J_intra = 0) the gap is larger (+0.194) but the argmax pattern is beta, alpha, beta. The full 3-cycle appears at J_intra = 0.1 and not at 0, 0.05, 0.2 or 0.3.
- **Finding 7 revised (100 random circuits per kind).** Random within-site gates, same tunnels: gap at or above 0.1618 in 6 of 100; the paper's cycle by argmax in 8 of 100; any 3-cycle in 16 of 100. Every triangle gate random: 0, 2 and 5 of 100.

Revised summary: at the paper's operating point (one period, J_intra = 0.1) the 3-cycle is present in exact simulation, with a thin margin in the alpha row. It is not robust to the triangle coupling, to more compute periods, or (in resolvability) to noise. The cycled-gap statistic itself is robust and passes the registered threshold at both noise levels, but it mainly measures suppression of the diagonal.
