"""Paper 33 audit, second pass: checks before drawing conclusions.

A. Is the cycle a single-merkabit property? (J_intra = 0)
B. How does the read-out move within and across Coxeter periods?
C. Larger random baseline (100 circuits per kind).
D. Noisy read-out by trajectories at p = 0.003 and 0.005 (the paper's noise
   model: single-qubit depolarising on every qubit a gate touches), with the
   exact P(anc=0) per trajectory, to see whether the cycle survives noise
   apart from shot noise.
Usage: python p33_more.py [traj_per_label] [workers]
"""
import sys
from multiprocessing import Pool

import numpy as np

import p33_exact as E

T = E.T
LAB = E.LAB
PAULI = [np.array([[0, 1], [1, 0]], dtype=complex), np.array([[0, -1j], [1j, 0]], dtype=complex),
         np.array([[1, 0], [0, -1]], dtype=complex)]
H = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)


def ops_for(label, n_compute=1, J_mem=0.5, J_intra=0.1):
    import cirq
    qc = T.build_write_read_circuit(label, label, label, "alpha", n_compute, J_intra, J_mem)
    out = []
    for moment in qc:
        for op in moment.operations:
            idx = tuple(q.x for q in op.qubits)
            if any(i >= 16 for i in idx) or cirq.is_measurement(op):
                continue
            out.append((cirq.unitary(op), idx))
    return out


def apply1(t, m, q):
    return np.moveaxis(np.tensordot(m, t, axes=([1], [q])), 0, q)


def noise(t, qubits, p, rng):
    for q in qubits:
        if rng.random() < p:
            t = apply1(t, PAULI[rng.integers(3)], q)
    return t


def traj_job(args):
    label, n_traj, p, seed = args
    from run_p4s_Z3_three_cirq import z3_eigenstate
    ops = ops_for(label)
    rng = np.random.default_rng(seed)
    refs = [np.asarray(z3_eigenstate(k), dtype=complex).reshape(2, 2) for k in range(3)]
    acc = np.zeros(3); acc2 = np.zeros(3)
    for _ in range(n_traj):
        t = np.zeros((2,) * 16, dtype=complex); t[(0,) * 16] = 1.0
        for u, idx in ops:
            t = E.apply(t, u, idx)
            t = noise(t, idx, p, rng)
        # keep only what the SWAP test sees: v_D (14, 15) and the rest as environment
        m = np.moveaxis(t, [14, 15], [0, 1]).reshape(2, 2, -1)
        v = []
        for r in refs:
            # registers: ref(0,1), vD(2,3), env(4), anc(5)
            s = np.einsum("ab,cde->abcde", r, m)
            s = noise(s, [0, 1], p, rng)                      # after reference preparation
            s = np.stack([s, np.zeros_like(s)], axis=-1)
            s = apply1(s, H, 5); s = noise(s, [5], p, rng)
            for a, b in ((0, 2), (1, 3)):
                s1 = np.swapaxes(s[..., 1], a, b)
                s = np.stack([s[..., 0], s1], axis=-1)
                s = noise(s, [5, a, b], p, rng)
            s = apply1(s, H, 5); s = noise(s, [5], p, rng)
            v.append(float(np.sum(np.abs(s[..., 0]) ** 2)))
        v = np.array(v); acc += v; acc2 += v * v
    mean = acc / n_traj
    return label, mean, np.sqrt(np.maximum(acc2 / n_traj - mean ** 2, 0) / n_traj)


def main():
    n_traj = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    print("== A. isolated merkabits (J_intra = 0), J_mem = 0.5")
    for n in (1, 2, 3):
        E.show(f"n_compute = {n}, J_intra = 0", E.matrix(n, 0.5, J_intra=0.0))
    print("\n== B. J_intra dependence at n_compute = 1")
    for J in (0.05, 0.1, 0.2, 0.3):
        M = E.matrix(1, 0.5, J_intra=J); c, a, d, g = E.stats(M)
        print(f"  J_intra={J}: gap {g:+.4f} cycled-anti {c - a:+.4f} argmax {[LAB[int(i)][0] for i in M.argmax(1)]}")
    print("\n== C. random baseline, 100 circuits each, J_mem = 0.5, n_compute = 1")
    for mode in ("rand_internal", "rand_all"):
        gs = []; cyc = 0; same = 0
        for s in range(100):
            M = E.matrix(1, 0.5, mode=mode, seed=5000 + s)
            gs.append(E.stats(M)[3]); am = tuple(int(i) for i in M.argmax(1))
            same += am == (2, 0, 1); cyc += am in ((2, 0, 1), (1, 2, 0))
        gs = np.array(gs)
        print(f"  {mode}: gap >= 0.1618 in {(gs >= 0.1618).sum()}/100; paper's cycle by argmax in {same}/100; "
              f"any 3-cycle in {cyc}/100; gap mean {gs.mean():+.3f} sd {gs.std():.3f}")
    print(f"\n== D. noisy read-out, {n_traj} trajectories per written label (exact P0 per trajectory)")
    with Pool(workers) as pool:
        for p in (0.0, 0.003, 0.005):
            nt = 2 if p == 0 else n_traj
            per = max(1, nt // workers) if p else nt
            jobs = [(L, per, p, 900 + 17 * k + i) for i, L in enumerate(LAB) for k in range(1 if p == 0 else workers)]
            res = {L: [] for L in LAB}
            for L, mean, sem in pool.imap(traj_job, jobs):
                res[L].append(mean)
            P0 = np.array([np.mean(res[L], axis=0) for L in LAB])
            se = np.array([np.std(res[L], axis=0, ddof=1) / np.sqrt(len(res[L])) if len(res[L]) > 1 else np.zeros(3) for L in LAB])
            M = np.sqrt(np.maximum(0, 2 * P0 - 1))
            c, a, d, g = E.stats(M)
            print(f"  p = {p}: overlap matrix\n{np.round(M, 4)}\n   P0 standard error (max) {se.max():.4f}; gap {g:+.4f}; cycled-anti {c - a:+.4f}; "
                  f"argmax {[LAB[int(i)][0] for i in M.argmax(1)]}; row alpha: P0(gamma) - P0(beta) = {P0[0, 2] - P0[0, 1]:+.4f} +- {np.hypot(se[0, 2], se[0, 1]):.4f}")


if __name__ == "__main__":
    main()
