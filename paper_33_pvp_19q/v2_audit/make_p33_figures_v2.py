"""Paper 33 version 2: Figures 2, 3 and 5 redrawn without the withdrawn claims."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
import numpy as np

matplotlib.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
DPI = 200

# ---------------- Figure 2: write-read sequence (2531 x 1822) ----------------
fig, ax = plt.subplots(figsize=(2531 / DPI, 1822 / DPI))
ax.set_xlim(0, 10); ax.set_ylim(0, 7.2); ax.axis("off")
ax.text(5, 6.7, "The write–read sequence", ha="center", fontsize=17, weight="bold")
ax.text(5, 6.25, "one run = one write, one tunnel application, one read", ha="center", fontsize=11, style="italic", color="#555")
boxes = [(0.3, 3.2, 1.9, 1.5, "#e6efdc", "WRITE", "Z₃ label X on\nA, B and C"),
         (2.9, 2.6, 2.6, 2.7, "#dce8f5", "COMPUTE TRIANGLE", "A, B, C\nProtocol 4S, one Coxeter period\ntunnels at J_intra = 0.1"),
         (6.2, 3.2, 1.8, 1.5, "#e6d9ef", "DATABASE D", "u_D untouched\nv_D receives u_C"),
         (8.4, 3.2, 1.4, 1.5, "#f0dcdc", "READ", "SWAP test of v_D\nvs reference Y")]
for x, y, w, h, col, title, body in boxes:
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03", fc=col, ec="#333", lw=1.2))
    ax.text(x + w / 2, y + h - 0.32, title, ha="center", va="center", weight="bold", fontsize=11)
    ax.text(x + w / 2, y + h / 2 - 0.25, body, ha="center", va="center", fontsize=8.5)
for x0, x1, lab in ((2.25, 2.85, ""), (5.55, 6.15, "memory tunnel\nu_C → v_D, J_mem = 0.5"), (8.05, 8.35, "")):
    ax.annotate("", xy=(x1, 3.95), xytext=(x0, 3.95), arrowprops=dict(arrowstyle="->", lw=1.8, color="#2a4d8f"))
    if lab:
        ax.text((x0 + x1) / 2, 2.1, lab, ha="center", fontsize=8.5, color="#6b3d00")
ax.text(5, 1.6, "The output is not fed back. Each of the nine (write X, reference Y) cells is a separate run.", ha="center", fontsize=10, color="#333")
ax.text(5, 1.1, "19 qubits: 12 (triangle) + 4 (database) + 2 (reference) + 1 (ancilla)", ha="center", fontsize=10, weight="bold")
fig.savefig("fig2_v2.png", dpi=DPI); plt.close(fig)

# ---------------- Figure 3: exact overlap matrix (2182 x 1822) ----------------
M = np.array([[0.3870, 0.6289, 0.6548], [0.6979, 0.3594, 0.5214], [0.5686, 0.6233, 0.5159]])
lab = ["α", "β", "γ"]
fig, ax = plt.subplots(figsize=(2182 / DPI, 1822 / DPI))
im = ax.imshow(M, cmap="viridis", vmin=0.3, vmax=0.75)
for i in range(3):
    for j in range(3):
        ax.text(j, i, f"{M[i, j]:.3f}", ha="center", va="center", color="white" if M[i, j] < 0.6 else "black", fontsize=15)
for i, j in ((0, 2), (1, 0), (2, 1)):
    ax.add_patch(Rectangle((j - 0.48, i - 0.48), 0.96, 0.96, fill=False, ec="#d62728", lw=3))
ax.set_xticks(range(3)); ax.set_xticklabels(lab, fontsize=15); ax.set_yticks(range(3)); ax.set_yticklabels(lab, fontsize=15)
ax.set_xlabel("reference label Y"); ax.set_ylabel("written label X")
ax.set_title("Exact overlap of v_D with the reference label\none Coxeter period, J_intra = 0.1, J_mem = 0.5; cycled cells outlined", fontsize=11)
fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
fig.tight_layout(); fig.savefig("fig3_v2.png", dpi=DPI); plt.close(fig)

# ---------------- Figure 5: noise settings (3094 x 1926) ----------------
fig, axes = plt.subplots(1, 2, figsize=(3094 / DPI, 1926 / DPI))
ax = axes[0]
names = ["ideal\n(p = 0)", "Heron r2 rate\n(p = 0.003)", "Eagle r3 rate\n(p = 0.005)"]
paper = [0.1593, 0.1140, 0.0949]; indep = [0.1618, 0.1179, 0.0976]
ax.bar(range(3), paper, color=["#dce8f5", "#efe6d6", "#f0dcdc"], ec="#333", label="runs reported in the paper")
ax.plot(range(3), indep, "ko", ms=7, label="exact (ideal) / independent trajectories")
ax.axhline(0.08, color="#d62728", ls="--", lw=1.2); ax.text(2.45, 0.083, "registered threshold +0.08", ha="right", color="#d62728", fontsize=9)
ax.set_xticks(range(3)); ax.set_xticklabels(names); ax.set_ylabel("cycled gap (Stage R)"); ax.set_ylim(0, 0.2)
ax.set_title("(a) Cycled gap, all simulated", loc="left", fontsize=11); ax.legend(frameon=False, fontsize=9, loc="upper right")
ax = axes[1]
p = [0.0, 0.003, 0.005]; m = [0.0166, 0.0049, 0.0014]; e = [0.0, 0.0037, 0.0049]
ax.errorbar(p, m, yerr=e, fmt="o-", color="#1f77b4", capsize=5, lw=1.8)
ax.axhline(0, color="#333", lw=0.8)
ax.set_xticks(p); ax.set_xlabel("depolarising rate p"); ax.set_ylabel("P₀(γ) − P₀(β) for written α")
ax.set_title("(b) Margin that decides the α row of the 3-cycle", loc="left", fontsize=11)
ax.text(0.0026, 0.0135, "error bars: trajectory standard error\n(400 trajectories per written label)", fontsize=9, color="#555")
fig.tight_layout(); fig.savefig("fig5_v2.png", dpi=DPI); plt.close(fig)
print("figures written")
