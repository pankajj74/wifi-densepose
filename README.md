# WiFi-DensePose 3D Conceptual Visualizer & Research Paper

**Author:** Pankaj Ahirwar

An accessible, theory-first IEEE two-column research paper and an interactive, hardware-free Three.js 3D conceptual simulation demonstrating how ambient WiFi radio waves interact with a human body across five poses and a privacy-noise obfuscation defense.

> **Important Note:** The 3D visualizer and screenshots in this repository are **conceptual, hardware-free illustrations** created to explain WiFi-DensePose physics clearly—they are **not** live hardware captures or experimental benchmark data.

## Live Interactive 3D Demo
- **Interactive 3D Visualizer (GitHub Pages):** https://pankajj74.github.io/wifi-densepose/
- **Direct File:** `wifi_densepose_3d.html` (works completely offline in any modern browser with Three.js loaded from CDN)

## Features of `wifi_densepose_3d.html`
- Dark-mode sci-fi lab room with grid floor, wireframe walls, labeled **Tx: WiFi Router**, and **Rx: Receiver**
- Animated translucent blue spherical radio waves sweeping from Tx toward the human body with reflected scatter rings
- Color-coded 3D human skeleton with **5 selectable poses**:
  1. Empty Room (waves only)
  2. Standing
  3. Walking (animated arms & legs)
  4. Falling (elderly fall detection concept with alert ring)
  5. Sleeping / Breathing (gentle chest motion)
- **Privacy Noise Obfuscation** toggle displaying scattered orange noise particles and jittery wave rings around the transmitter
- URL query shortcuts: `?pose=walking`, `?pose=falling`, `?pose=sleeping`, `?pose=walking&noise=1`

## Preview Screenshots
| Walking Pose (Wave Bounce) | Fall Detection Pose | Privacy Noise Obfuscation |
| :---: | :---: | :---: |
| ![Walking Pose](pose_walking_3d.png) | ![Fall Detection Pose](pose_fall_3d.png) | ![Privacy Noise Obfuscation](pose_privacy_noise_3d.png) |

## Repository Contents
- `main.pdf` — Complete IEEE two-column theory research paper (with embedded 2D conceptual diagrams & 3D simulation renders)
- `main.tex` — Overleaf-ready IEEEtran LaTeX source
- `wifi_densepose_3d.html` / `index.html` — Single-file interactive Three.js 3D visualizer
- `pose_walking_3d.png`, `pose_fall_3d.png`, `pose_privacy_noise_3d.png` — High-resolution 3D simulation renders
- `diagram_multipath.png`, `diagram_pipeline.png`, `diagram_teacher_student.png`, `diagram_neighbor_privacy.png` — Conceptual theory diagrams
