"""Draws docs/img/can_network.png: the nodes of the CAN bus and the frames they exchange.

    pip install matplotlib
    python docs/make_figure.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).parent / "img" / "can_network.png"

INK, BUS, NODE, MINE, PC = "#1f2933", "#c0392b", "#e8eef5", "#fdebd0", "#e3f4e8"


def box(ax, x, y, w, h, title, lines, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=color, ec=INK, lw=1.2))
    ax.text(x + w / 2, y + h - 0.28, title, ha="center", va="top", fontsize=11, weight="bold", color=INK)
    for i, line in enumerate(lines):
        ax.text(x + w / 2, y + h - 0.78 - 0.36 * i, line, ha="center", va="top", fontsize=8.1, color=INK)


fig, ax = plt.subplots(figsize=(12, 6.4))
ax.set_xlim(-0.1, 12.1)
ax.set_ylim(0, 6.4)
ax.axis("off")

# The bus: two lines (CAN_H / CAN_L) with 120 ohm terminations
for dy, label in ((0.0, "CAN_H"), (-0.16, "CAN_L")):
    ax.plot([0.15, 11.95], [3.2 + dy, 3.2 + dy], color=BUS, lw=2.4)
ax.text(0.35, 3.42, "CAN bus  500 kbit/s, standard 11-bit IDs", fontsize=9.5, color=BUS, weight="bold")
for x in (0.15, 11.95):
    ax.add_patch(plt.Rectangle((x - 0.08, 2.92), 0.16, 0.44, fc="white", ec=BUS, lw=1.5))
    ax.text(x, 2.78, "120 Ω", ha="center", va="top", fontsize=7.5, color=BUS)

nodes = [
    (0.35, 4.0, "IMU node", ["MPU9250, NUCLEO-F103RB", "→ 10, 11, 12: φ, θ, ψ × 10"], NODE),
    (3.25, 4.0, "Light / distance node", ["VL6180X (X-NUCLEO-6180XA1)", "→ 19: lux   → 20: mm", "← 4: switch mode"], NODE),
    (6.15, 4.0, "Environment node", ["pressure, humidity, temp.", "→ 21, 22, 23 (× 1000)"], NODE),
    (9.05, 4.0, "Wind node", ["anemometer on TIM1, Dynamixel", "→ 24 (0x18): wind km/h", "→ 25 (0x19): motor on/off",
                             "← 1, 2, 3: motor, speed, threshold"], MINE),
]
for x, y, title, lines, color in nodes:
    box(ax, x, y, 2.75, 2.1, title, lines, color)
    ax.plot([x + 1.375, x + 1.375], [y, 3.2], color=INK, lw=1.2)

box(ax, 3.3, 0.35, 5.4, 2.0, "Supervision GUI (PyQt5 + OpenGL)",
    ["python-can on SocketCAN (can0)", "live values, 3D cube following the IMU angles",
     "buttons and fields that send frames 1 to 4"], PC)
ax.plot([6.0, 6.0], [2.35, 3.04], color=INK, lw=1.2)

ax.text(11.7, 0.4, "orange: firmware in this repository", ha="right", fontsize=8, color="#9a6a1f")
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=150, bbox_inches="tight", facecolor="white")
print(OUT)
