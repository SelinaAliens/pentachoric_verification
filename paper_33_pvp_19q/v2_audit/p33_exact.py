"""Paper 33 audit: exact write-read matrices (no shot noise) and controls.

Overlap reported by the paper = sqrt(2*P0 - 1) = sqrt(<ref| rho_target |ref>),
where rho_target is the reduced state of the read register (v_D or u_D).
Uses the paper's own circuit builder; ops touching the reference register and
the ancilla are dropped and the fidelity is computed directly.
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent.resolve()
import os
# The circuit builder lives in github.com/SelinaAliens/tesseract_quantum_implementation (cirq/).
# Clone it beside this repository, or set TESSERACT_CIRQ to its cirq folder.
TESSERACT_CIRQ = Path(os.environ.get("TESSERACT_CIRQ", HERE.parents[2] / "tesseract_quantum_implementation" / "cirq"))
sys.path.insert(0, str(TESSERACT_CIRQ))
import cirq  # noqa: E402
import re, types  # the published script uses an f-string form that needs Python >= 3.12
_p = TESSERACT_CIRQ / "run_p4s_tesseract_memory_cirq.py"
_src = chr(10).join(("    print('   write/ref ' + ' '.join(f'{Y:>18s}' for Y in LABELS))" if "ref':>12s" in l else l)
                     for l in _p.read_text(encoding="utf-8").splitlines())
T = types.ModuleType("run_p4s_tesseract_memory_cirq"); T.__file__ = str(_p)
exec(compile(_src, str(_p), "exec"), T.__dict__)
from run_p4s_Z3_three_cirq import z3_eigenstate  # noqa: E402

LAB = ["alpha", "beta", "gamma"]
NQ = 16


def haar(dim, rng):
    z = (rng.normal(size=(dim, dim)) + 1j * rng.normal(size=(dim, dim))) / np.sqrt(2)
    q, r = np.linalg.qr(z)
    return q * (np.diag(r) / np.abs(np.diag(r)))


def apply(t, u, idx):
    k = len(idx)
    t = np.tensordot(u.reshape((2,) * (2 * k)), t, axes=(list(range(k, 2 * k)), list(idx)))
    return np.moveaxis(t, list(range(k)), list(idx))


def final_state(labels, n_compute, J_mem, tunnel=True, mode="merkabit", seed=0, J_intra=0.1):
    qc = T.build_write_read_circuit(labels[0], labels[1], labels[2], "alpha",
                                    n_compute, J_intra, J_mem, apply_memory_tunnel=tunnel)
    rng = np.random.default_rng(seed)
    t = np.zeros((2,) * NQ, dtype=complex); t[(0,) * NQ] = 1.0
    first = True
    for mi, moment in enumerate(qc):
        for op in moment.operations:
            idx = tuple(q.x for q in op.qubits)
            if any(i >= 16 for i in idx) or cirq.is_measurement(op):
                continue
            u = cirq.unitary(op)
            is_prep = mi == 0
            mem_tunnel = any(i in (14, 15) for i in idx)
            intra_tunnel = (not is_prep) and len({i // 4 for i in idx}) > 1 and not mem_tunnel
            internal = (not is_prep) and not mem_tunnel and not intra_tunnel
            if mode == "rand_internal" and internal:
                u = haar(u.shape[0], rng)
            if mode == "rand_all" and (internal or intra_tunnel):
                u = haar(u.shape[0], rng)
            t = apply(t, u, idx)
    return t


def overlaps(t, target):
    """sqrt(<ref|rho_target|ref>) for the three Z3 labels."""
    m = np.moveaxis(t, list(target), [0, 1]).reshape(4, -1)
    rho = m @ m.conj().T
    out = []
    for k in range(3):
        v = np.asarray(z3_eigenstate(k), dtype=complex)
        out.append(float(np.sqrt(max(0.0, np.real(v.conj() @ rho @ v)))))
    return out, rho


def matrix(n_compute, J_mem, target=(14, 15), **kw):
    return np.array([overlaps(final_state([L, L, L], n_compute, J_mem, **kw), target)[0] for L in LAB])


CYC = [(0, 2), (1, 0), (2, 1)]      # paper's cycled cells (write, ref)
ANTI = [(0, 1), (1, 2), (2, 0)]
DIAG = [(0, 0), (1, 1), (2, 2)]


def stats(M):
    c = np.mean([M[i] for i in CYC]); a = np.mean([M[i] for i in ANTI]); d = np.mean([M[i] for i in DIAG])
    off6 = np.mean([M[i] for i in ANTI + DIAG])
    return c, a, d, c - off6


def show(name, M):
    c, a, d, g = stats(M)
    print(f"{name}\n{np.round(M, 4)}\n  cycled {c:.4f}  anti-cycled {a:.4f}  diagonal {d:.4f}  "
          f"paper gap (cycled - other six) {g:+.4f}  cycled - anti {c - a:+.4f}  argmax per row {[LAB[int(i)][0] for i in M.argmax(1)]}")


if __name__ == "__main__":
    print("z3 eigenstates:", [np.round(z3_eigenstate(k), 3) for k in range(3)])
    show("\n== paper setting: n_compute=1, J_mem=0.5, read v_D", matrix(1, 0.5))
    for J in (0.25, 0.65, 0.75, 1.0):
        c, a, d, g = stats(matrix(1, J)); print(f"   J_mem={J}: gap {g:+.5f}  cycled-anti {c - a:+.4f}")
    show("\n== no memory tunnel (stage T)", matrix(1, 0.5, tunnel=False))
    show("\n== read u_D (stage P)", matrix(1, 0.5, target=(12, 13)))
    show("\n== control: NO compute dynamics (n_compute=0), J_mem=0.5", matrix(0, 0.5))
    show("\n== control: NO compute dynamics, J_mem=1.0", matrix(0, 1.0))
    for n in (2, 3):
        show(f"\n== n_compute={n}, J_mem=0.5", matrix(n, 0.5))
    # purity / closeness of stored state to the 'recognised' label
    for L in LAB:
        ov, rho = overlaps(final_state([L, L, L], 1, 0.5), (14, 15))
        print(f"   write {L}: fidelities {np.round(np.array(ov) ** 2, 3)}  purity {np.real(np.trace(rho @ rho)):.3f}  <00|rho|00> {np.real(rho[0, 0]):.3f}")
    print("\n== random-circuit baseline (same layout, Haar-random gates in the triangle), J_mem=0.5")
    for mode in ("rand_internal", "rand_all"):
        gs = []; ca = []; same = 0; any_cyc = 0
        for s in range(20):
            M = matrix(1, 0.5, mode=mode, seed=100 + s)
            c, a, d, g = stats(M); gs.append(g); ca.append(c - a)
            am = tuple(int(i) for i in M.argmax(1))
            same += am == (2, 0, 1); any_cyc += am in ((2, 0, 1), (1, 2, 0))
        gs = np.array(gs); ca = np.array(ca)
        print(f"  {mode}: paper-gap mean {gs.mean():+.4f} sd {gs.std():.4f} range {gs.min():+.4f}..{gs.max():+.4f}; "
              f"cycled-anti mean {ca.mean():+.4f} range {ca.min():+.4f}..{ca.max():+.4f}; "
              f"argmax = paper's cycle in {same}/20, any 3-cycle in {any_cyc}/20")
