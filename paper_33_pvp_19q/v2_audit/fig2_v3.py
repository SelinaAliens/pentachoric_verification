import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
matplotlib.rcParams.update({"font.family": "DejaVu Sans"})
DPI = 200
fig, ax = plt.subplots(figsize=(2531 / DPI, 1822 / DPI))
ax.set_xlim(0, 10); ax.set_ylim(0, 7.2); ax.axis("off")
ax.text(5, 6.75, "The write\u2013read sequence", ha="center", fontsize=24, weight="bold")
ax.text(5, 6.15, "one run = one write, one tunnel application, one read", ha="center", fontsize=15, style="italic", color="#555")
boxes = [(0.1, 2.5, 2.0, 2.6, "#e6efdc", "WRITE", "Z\u2083 label X\non A, B and C"),
         (2.6, 1.9, 2.9, 3.8, "#dce8f5", "TRIANGLE", "A, B, C\nProtocol 4S,\none Coxeter period\ntunnels at\nJ_intra = 0.1"),
         (6.0, 2.5, 2.0, 2.6, "#e6d9ef", "DATABASE D", "u_D untouched\nv_D receives u_C\n(J_mem = 0.5)"),
         (8.4, 2.5, 1.55, 2.6, "#f0dcdc", "READ", "SWAP test\nof v_D vs\nreference Y")]
for x, y, w, h, col, title, body in boxes:
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03", fc=col, ec="#333", lw=1.5))
    ax.text(x + w / 2, y + h - 0.4, title, ha="center", va="center", weight="bold", fontsize=15)
    ax.text(x + w / 2, y + h / 2 - 0.3, body, ha="center", va="center", fontsize=12.5)
for x0, x1 in ((2.15, 2.55), (5.55, 5.95), (8.05, 8.35)):
    ax.annotate("", xy=(x1, 3.8), xytext=(x0, 3.8), arrowprops=dict(arrowstyle="->", lw=2.4, color="#2a4d8f"))
ax.text(5, 1.15, "The output is not fed back. Each of the nine (write X, reference Y) cells is a separate run.", ha="center", fontsize=13.5, color="#333")
ax.text(5, 0.5, "19 qubits: 12 (triangle) + 4 (database) + 2 (reference) + 1 (ancilla)", ha="center", fontsize=14, weight="bold")
fig.savefig("fig2_v3.png", dpi=DPI); plt.close(fig); print("ok")
