# -*- coding: utf-8 -*-
"""
generate_3d_poses.py
Publication-grade conceptual 3D wireframe human pose renders inside a dark-mode
3D room with expanding cyan/blue WiFi wave surfaces using matplotlib mplot3d.

Author: Pankaj Ahirwar
NOTE: Hardware-free CONCEPTUAL 3D Python simulation renders ONLY.
      NOT live hardware captures or experimental benchmark outputs.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

BG_COLOR = "#0d1117"
GRID_COLOR = "#1f2e45"
ROOM_EDGE_COLOR = "#2c4e75"
WAVE_COLOR = "#38bdf8"
WAVE_DISTURBED_COLOR = "#22d3ee"
TX_POS = np.array([-3.6, 0.0, 1.35])
RX_POS = np.array([3.6, 0.0, 1.35])

# Body region colors matching DensePose style
REGION_COLORS = {
    "head": "#f59e0b",   # amber
    "torso": "#38bdf8",  # sky cyan
    "arms": "#10b981",   # emerald
    "legs": "#a78bfa",   # violet
}

# Joint positions for each pose (x, y, z) where z is vertical height
POSES = {
    "standing": {
        "title": "Standing Pose\n(Smooth Spherical WiFi Ripples)",
        "joints": {
            "head": (0.0, 0.0, 1.98),
            "neck": (0.0, 0.0, 1.72),
            "chest": (0.0, 0.0, 1.44),
            "hip": (0.0, 0.0, 0.96),
            "l_sh": (0.0, -0.25, 1.62),
            "r_sh": (0.0, 0.25, 1.62),
            "l_el": (0.05, -0.32, 1.28),
            "r_el": (0.05, 0.32, 1.28),
            "l_ha": (0.10, -0.34, 0.96),
            "r_ha": (0.10, 0.34, 0.96),
            "l_hip": (0.0, -0.15, 0.90),
            "r_hip": (0.0, 0.15, 0.90),
            "l_kn": (0.02, -0.15, 0.48),
            "r_kn": (0.02, 0.15, 0.48),
            "l_ft": (0.05, -0.15, 0.04),
            "r_ft": (0.05, 0.15, 0.04),
        },
        "disturb": False,
        "fall": False,
    },
    "walking": {
        "title": "Walking Pose (Mid-Stride)\n(Disturbed Wave Contours)",
        "joints": {
            "head": (0.05, 0.0, 1.94),
            "neck": (0.02, 0.0, 1.68),
            "chest": (0.0, 0.0, 1.40),
            "hip": (0.0, 0.0, 0.94),
            "l_sh": (0.0, -0.25, 1.58),
            "r_sh": (0.0, 0.25, 1.58),
            "l_el": (-0.22, -0.31, 1.26),
            "r_el": (0.24, 0.31, 1.26),
            "l_ha": (-0.42, -0.32, 1.00),
            "r_ha": (0.46, 0.32, 1.04),
            "l_hip": (0.0, -0.15, 0.88),
            "r_hip": (0.0, 0.15, 0.88),
            "l_kn": (0.28, -0.15, 0.50),
            "r_kn": (-0.26, 0.15, 0.48),
            "l_ft": (0.52, -0.15, 0.12),
            "r_ft": (-0.48, 0.15, 0.04),
        },
        "disturb": True,
        "fall": False,
    },
    "falling": {
        "title": "Falling Pose (Near Floor)\n(Elderly Fall Detection Concept)",
        "joints": {
            "head": (1.12, 0.08, 0.28),
            "neck": (0.86, 0.05, 0.24),
            "chest": (0.56, 0.02, 0.22),
            "hip": (0.02, 0.0, 0.18),
            "l_sh": (0.68, -0.24, 0.24),
            "r_sh": (0.68, 0.26, 0.26),
            "l_el": (0.98, -0.52, 0.16),
            "r_el": (0.92, 0.56, 0.14),
            "l_ha": (1.28, -0.62, 0.10),
            "r_ha": (1.18, 0.72, 0.08),
            "l_hip": (-0.06, -0.15, 0.16),
            "r_hip": (-0.06, 0.15, 0.16),
            "l_kn": (-0.52, -0.24, 0.28),
            "r_kn": (-0.54, 0.24, 0.14),
            "l_ft": (-0.98, -0.20, 0.06),
            "r_ft": (-1.00, 0.34, 0.06),
        },
        "disturb": True,
        "fall": True,
    },
}

LIMBS = [
    ("neck", "head", "head", 3.4),
    ("hip", "chest", "torso", 5.2),
    ("chest", "neck", "torso", 4.4),
    ("chest", "l_sh", "torso", 3.4),
    ("chest", "r_sh", "torso", 3.4),
    ("hip", "l_hip", "torso", 3.2),
    ("hip", "r_hip", "torso", 3.2),
    ("l_sh", "l_el", "arms", 3.4),
    ("l_el", "l_ha", "arms", 2.9),
    ("r_sh", "r_el", "arms", 3.4),
    ("r_el", "r_ha", "arms", 2.9),
    ("l_hip", "l_kn", "legs", 3.9),
    ("l_kn", "l_ft", "legs", 3.2),
    ("r_hip", "r_kn", "legs", 3.9),
    ("r_kn", "r_ft", "legs", 3.2),
]

JOINT_GROUP = {
    "head": "head",
    "neck": "torso",
    "chest": "torso",
    "hip": "torso",
    "l_sh": "arms",
    "r_sh": "arms",
    "l_el": "arms",
    "r_el": "arms",
    "l_ha": "arms",
    "r_ha": "arms",
    "l_hip": "legs",
    "r_hip": "legs",
    "l_kn": "legs",
    "r_kn": "legs",
    "l_ft": "legs",
    "r_ft": "legs",
}


def draw_scene(ax, pose_key):
    cfg = POSES[pose_key]
    joints = cfg["joints"]
    disturb = cfg["disturb"]
    is_fall = cfg["fall"]

    ax.set_facecolor(BG_COLOR)

    # Clean 3D room wireframe box
    xr, yr, zr = [-4.2, 4.2], [-2.4, 2.4], [0.0, 2.8]
    # Floor grid
    for gx in np.linspace(xr[0], xr[1], 9):
        ax.plot([gx, gx], yr, [0, 0], color=GRID_COLOR, linewidth=0.7, alpha=0.8)
    for gy in np.linspace(yr[0], yr[1], 7):
        ax.plot(xr, [gy, gy], [0, 0], color=GRID_COLOR, linewidth=0.7, alpha=0.8)

    # Subtle room perimeter edges
    corners = [
        ((xr[0], yr[0], 0), (xr[1], yr[0], 0)),
        ((xr[0], yr[1], 0), (xr[1], yr[1], 0)),
        ((xr[0], yr[0], 0), (xr[0], yr[1], 0)),
        ((xr[1], yr[0], 0), (xr[1], yr[1], 0)),
        ((xr[0], yr[0], zr[1]), (xr[1], yr[0], zr[1])),
        ((xr[0], yr[1], zr[1]), (xr[1], yr[1], zr[1])),
        ((xr[0], yr[0], zr[1]), (xr[0], yr[1], zr[1])),
        ((xr[1], yr[0], zr[1]), (xr[1], yr[1], zr[1])),
        ((xr[0], yr[0], 0), (xr[0], yr[0], zr[1])),
        ((xr[1], yr[0], 0), (xr[1], yr[0], zr[1])),
        ((xr[0], yr[1], 0), (xr[0], yr[1], zr[1])),
        ((xr[1], yr[1], 0), (xr[1], yr[1], zr[1])),
    ]
    for p0, p1 in corners:
        ax.plot([p0[0], p1[0]], [p0[1], p1[1]], [p0[2], p1[2]],
                color=ROOM_EDGE_COLOR, linewidth=0.9, alpha=0.55)

    # Expanding spherical WiFi wave surfaces from Tx -> toward body -> Rx
    u = np.linspace(-0.34 * np.pi, 0.34 * np.pi, 26)
    v = np.linspace(0.28 * np.pi, 0.72 * np.pi, 20)
    uu, vv = np.meshgrid(u, v)
    radii = [1.4, 2.5, 3.6, 4.7, 5.8]

    for idx, r in enumerate(radii):
        # Smooth spherical shell centered at TX, directed along +X
        if disturb and r >= 3.0:
            ripple = 0.14 * np.sin(6.0 * uu + idx * 1.1) * np.cos(5.0 * vv)
            if is_fall:
                ripple *= 1.15
        else:
            ripple = 0.0
        rr = r + ripple
        xw = TX_POS[0] + rr * np.sin(vv) * np.cos(uu)
        yw = TX_POS[1] + rr * np.sin(vv) * np.sin(uu) * 0.72
        zw = TX_POS[2] + rr * np.cos(vv) * 0.72
        zw = np.clip(zw, 0.02, zr[1] - 0.05)
        col = WAVE_DISTURBED_COLOR if (disturb and r >= 3.0) else WAVE_COLOR
        ax.plot_wireframe(
            xw, yw, zw, rstride=3, cstride=3,
            color=col, alpha=0.25, linewidth=0.8
        )

    # Faint direct LoS beam between Tx and Rx
    ax.plot(
        [TX_POS[0], RX_POS[0]],
        [TX_POS[1], RX_POS[1]],
        [TX_POS[2], RX_POS[2]],
        linestyle="--", color="#60a5fa", linewidth=1.0, alpha=0.35
    )

    # Router (Tx) & Receiver (Rx) stands and markers
    ax.plot([TX_POS[0], TX_POS[0]], [0, 0], [0, TX_POS[2]], color="#38bdf8", linewidth=2.6)
    ax.scatter([TX_POS[0]], [0], [TX_POS[2]], s=110, color="#38bdf8", edgecolors="#e0f2fe", linewidths=1.2)
    ax.text(TX_POS[0], 0, TX_POS[2] + 0.36, "Tx\n(Router)", color="#7dd3fc",
            fontsize=8.5, fontweight="bold", ha="center", va="bottom")

    ax.plot([RX_POS[0], RX_POS[0]], [0, 0], [0, RX_POS[2]], color="#10b981", linewidth=2.6)
    ax.scatter([RX_POS[0]], [0], [RX_POS[2]], s=110, color="#10b981", edgecolors="#d1fae5", linewidths=1.2)
    ax.text(RX_POS[0], 0, RX_POS[2] + 0.36, "Rx\n(Receiver)", color="#6ee7b7",
            fontsize=8.5, fontweight="bold", ha="center", va="bottom")

    # Fall alert ring on the floor
    if is_fall:
        th = np.linspace(0, 2 * np.pi, 72)
        ax.plot(1.38 * np.cos(th), 0.92 * np.sin(th), np.full_like(th, 0.03),
                color="#ef4444", linewidth=2.2, alpha=0.85)
        ax.text(0.0, 0.0, 0.72, "FALL ALERT ZONE", color="#fca5a5",
                fontsize=7.6, fontweight="bold", ha="center")

    # Color-coded 3D human wireframe limbs
    for j1, j2, grp, lw in LIMBS:
        p1, p2 = joints[j1], joints[j2]
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], [p1[2], p2[2]],
                color=REGION_COLORS[grp], linewidth=lw, solid_capstyle="round")

    # Joints (head slightly larger)
    for name, (jx, jy, jz) in joints.items():
        grp = JOINT_GROUP[name]
        sz = 185 if name == "head" else (55 if name in ("chest", "hip") else 32)
        ax.scatter([jx], [jy], [jz], s=sz, color=REGION_COLORS[grp],
                   edgecolors="#0d1117", linewidths=0.6, depthshade=False)

    # Clean axes styling
    ax.set_xlim(xr)
    ax.set_ylim(yr)
    ax.set_zlim(zr)
    ax.set_box_aspect([8.4, 4.8, 2.9])
    ax.view_init(elev=19, azim=-68)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_zticks([])
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.fill = False
        axis.pane.set_edgecolor((0, 0, 0, 0))
    ax.set_title(cfg["title"], color="#e6edf3", fontsize=10.5, fontweight="bold", pad=-4)


def make_legend(fig):
    from matplotlib.lines import Line2D
    handles = [
        Line2D([0], [0], color=REGION_COLORS["head"], marker="o", lw=2.5, markersize=6, label="Head"),
        Line2D([0], [0], color=REGION_COLORS["torso"], marker="o", lw=2.5, markersize=6, label="Torso"),
        Line2D([0], [0], color=REGION_COLORS["arms"], marker="o", lw=2.5, markersize=6, label="Arms"),
        Line2D([0], [0], color=REGION_COLORS["legs"], marker="o", lw=2.5, markersize=6, label="Legs"),
        Line2D([0], [0], color=WAVE_COLOR, lw=1.6, alpha=0.75, label="WiFi Wave Mesh"),
    ]
    fig.legend(
        handles=handles, loc="lower center", ncol=5, frameon=True,
        facecolor="#161b22", edgecolor="#30363d", labelcolor="#c9d1d9",
        fontsize=8.3, bbox_to_anchor=(0.5, 0.03)
    )


def save_single(pose_key, out_path):
    fig = plt.figure(figsize=(8.2, 5.2), facecolor=BG_COLOR)
    ax = fig.add_subplot(111, projection="3d")
    draw_scene(ax, pose_key)
    fig.text(
        0.5, 0.96,
        "Conceptual 3D Python Simulation Render — Hardware-Free Model (Not Live Hardware Data)",
        color="#7dd3fc", fontsize=9.0, ha="center", va="top", fontweight="bold"
    )
    fig.text(
        0.5, 0.008,
        "Illustration by Pankaj Ahirwar • Matplotlib 3D Conceptual Model",
        color="#8b949e", fontsize=7.6, ha="center", va="bottom"
    )
    make_legend(fig)
    plt.subplots_adjust(left=0.01, right=0.99, bottom=0.11, top=0.89)
    fig.savefig(out_path, dpi=300, facecolor=BG_COLOR)
    plt.close(fig)
    print(f"SAVED: {out_path}")


def save_combined(out_path):
    fig = plt.figure(figsize=(15.5, 5.6), facecolor=BG_COLOR)
    for i, key in enumerate(["standing", "walking", "falling"], start=1):
        ax = fig.add_subplot(1, 3, i, projection="3d")
        draw_scene(ax, key)
    fig.suptitle(
        "WiFi-DensePose Conceptual 3D Python Simulation Renders (Hardware-Free Model — Not Live Hardware Data)",
        color="#f0f6fc", fontsize=12.5, fontweight="bold", y=0.955
    )
    fig.text(
        0.5, 0.012,
        "Created by Pankaj Ahirwar • Dark-Mode Matplotlib 3D Wireframe Comparison (Standing vs. Walking vs. Falling)",
        color="#8b949e", fontsize=8.4, ha="center", va="bottom"
    )
    make_legend(fig)
    plt.subplots_adjust(left=0.01, right=0.99, bottom=0.11, top=0.80, wspace=0.02)
    fig.savefig(out_path, dpi=300, facecolor=BG_COLOR)
    plt.close(fig)
    print(f"SAVED: {out_path}")


if __name__ == "__main__":
    save_single("standing", "python_3d_standing.png")
    save_single("walking", "python_3d_walking.png")
    save_single("falling", "python_3d_falling.png")
    save_combined("python_3d_combined_grid.png")
    print("ALL_PYTHON_3D_DONE")
