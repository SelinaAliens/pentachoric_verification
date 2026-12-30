"""Is Paper 33's cycle a property of one isolated merkabit's u spinor over one Coxeter period?"""
import numpy as np
import p33_exact as E
T = E.T
from run_p4s_Z3_three_cirq import z3_eigenstate
from run_p4s_Z3_three_P_cirq import internal_step_angles_chiral, p_gate_4
from run_p4s_cirq import cross_gate_4, horizontal_gate_4, diagonal_gate_4, T_CYCLE
lab = [np.asarray(z3_eigenstate(k), dtype=complex) for k in range(3)]
phis = [internal_step_angles_chiral(s)[3] for s in range(T_CYCLE)]
print("P-gate angles per step (units of 2pi/3):", np.round(np.array(phis) / (2 * np.pi / 3), 3))
print("sum over one period: %.4f rad = %.4f x 2pi/3" % (sum(phis), sum(phis) / (2 * np.pi / 3)))
print("P_forward diag at phi=1:", np.round(np.diag(p_gate_4(1.0)[0]), 3))
def U_period(n, with_P=True, with_rot=True):
    U = np.eye(4, dtype=complex)
    for s in range(n * T_CYCLE):
        th_c, th_h, th_d, phi = internal_step_angles_chiral(s % T_CYCLE)
        if with_P: U = p_gate_4(phi)[0] @ U
        if with_rot:
            for fn, th in ((cross_gate_4, th_c), (horizontal_gate_4, th_h), (diagonal_gate_4, th_d)):
                U = fn(th)[0] @ U
    return U
def M(U): return np.array([[abs(np.vdot(lab[y], U @ lab[x])) for y in range(3)] for x in range(3)])
for name, kw in (("full internal step", {}), ("P gate only", {"with_rot": False}), ("rotations only", {"with_P": False})):
    for n in (1, 2, 3):
        m = M(U_period(n, **kw))
        print(f"{name}, n={n}: |<Y|U^n|X>| rows X=a,b,g\n{np.round(m, 3)}  argmax {['abg'[i] for i in m.argmax(1)]}")
