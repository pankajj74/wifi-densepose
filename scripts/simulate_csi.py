"""
Hardware-free 30-subcarrier WiFi CSI simulation and MLP attacker evaluation.
Generates:
  - colab_subcarrier_graph.png (3-panel Subcarrier-10 amplitude comparison)
  - obfuscation_tradeoff.png (Attacker accuracy vs. obfuscation noise sigma)
  - sim_results.json (Exact reproducible metrics for main.tex and main.pdf)
"""
import json
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SEED = 42
rng = np.random.default_rng(SEED)

# Simulation parameters
NUM_SUBCARRIERS = 30
DURATION_SEC = 10.0
SAMPLE_RATE_HZ = 20.0
NUM_SAMPLES = int(DURATION_SEC * SAMPLE_RATE_HZ)  # 200 samples per 10s window
TIME_AXIS = np.linspace(0.0, DURATION_SEC, NUM_SAMPLES, endpoint=False)
FREQ_START_GHZ = 5.18
BANDWIDTH_MHZ = 20.0
SUBCARRIER_FREQS = FREQ_START_GHZ + np.linspace(
    -BANDWIDTH_MHZ / 2000.0, BANDWIDTH_MHZ / 2000.0, NUM_SUBCARRIERS
)

# Fixed static multipath components (distance in meters, base attenuation)
STATIC_PATHS = [
    (3.2, 1.00),   # Direct LoS
    (4.9, 0.42),   # Wall reflection 1
    (6.1, 0.28),   # Floor/ceiling bounce
    (7.4, 0.19),   # Furniture scatter
]
C_LIGHT = 299792458.0


def synthesize_csi_window(scenario: str, noise_sigma: float = 0.0, local_rng=None):
    """Return complex CSI matrix H of shape (NUM_SAMPLES, NUM_SUBCARRIERS)."""
    if local_rng is None:
        local_rng = rng
    H = np.zeros((NUM_SAMPLES, NUM_SUBCARRIERS), dtype=np.complex128)
    freqs_hz = SUBCARRIER_FREQS * 1e9

    # Static multipath sum
    for d, a in STATIC_PATHS:
        tau = d / C_LIGHT
        phase = -2.0 * np.pi * freqs_hz * tau
        H += a * np.exp(1j * phase)[None, :]

    # Baseline thermal noise
    thermal_sigma = 0.035
    H += thermal_sigma * (
        local_rng.standard_normal(H.shape) + 1j * local_rng.standard_normal(H.shape)
    )

    if scenario in ("motion", "obfuscated"):
        # Dynamic human body scattering path traversing Fresnel zone
        # Walking speed modulation + subtle arm swing + breathing micro-motion
        walk_freq = local_rng.uniform(0.55, 0.95)
        walk_phase0 = local_rng.uniform(0, 2 * np.pi)
        arm_freq = walk_freq * 2.0
        breath_freq = local_rng.uniform(0.22, 0.32)

        d_base = local_rng.uniform(3.8, 5.2)
        d_dyn = (
            d_base
            + 0.42 * np.sin(2.0 * np.pi * walk_freq * TIME_AXIS + walk_phase0)
            + 0.09 * np.sin(2.0 * np.pi * arm_freq * TIME_AXIS + walk_phase0 * 0.7)
            + 0.018 * np.sin(2.0 * np.pi * breath_freq * TIME_AXIS)
        )
        amp_dyn = local_rng.uniform(0.30, 0.42) * (
            1.0 + 0.16 * np.cos(2.0 * np.pi * walk_freq * TIME_AXIS + walk_phase0)
        )
        tau_dyn = d_dyn[:, None] / C_LIGHT
        phase_dyn = -2.0 * np.pi * tau_dyn * freqs_hz[None, :]
        H += amp_dyn[:, None] * np.exp(1j * phase_dyn)

    if scenario == "obfuscated":
        # Artificial Gaussian noise injection on CSI amplitude/complex response
        inj = noise_sigma * (
            local_rng.standard_normal(H.shape) + 1j * local_rng.standard_normal(H.shape)
        )
        H += inj

    # Apply realistic subtle CFO/SFO phase drift (un-sanitized phase before cleaning)
    # Amplitude |H| is invariant to pure phase offsets
    return H


def extract_features(H_amp: np.ndarray) -> np.ndarray:
    """
    Extract summary statistical features per subcarrier from a 10s amplitude window.
    Shape: (30 * 4,) = 120 features (mean, std, max-min range, mean abs first diff).
    """
    f_mean = H_amp.mean(axis=0)
    f_std = H_amp.std(axis=0)
    f_rng = H_amp.max(axis=0) - H_amp.min(axis=0)
    f_diff = np.abs(np.diff(H_amp, axis=0)).mean(axis=0)
    return np.concatenate([f_mean, f_std, f_rng, f_diff])


# Simple 2-layer MLPClassifier (ReLU hidden layer + softmax/sigmoid cross-entropy, Adam optimizer)
class NumpyMLPClassifier:
    def __init__(self, hidden_dim=32, lr=0.01, epochs=180, seed=42):
        self.hidden_dim = hidden_dim
        self.lr = lr
        self.epochs = epochs
        self.seed = seed

    def _init_params(self, in_dim):
        r = np.random.default_rng(self.seed)
        self.W1 = r.normal(0, np.sqrt(2.0 / in_dim), (in_dim, self.hidden_dim))
        self.b1 = np.zeros(self.hidden_dim)
        self.W2 = r.normal(0, np.sqrt(2.0 / self.hidden_dim), (self.hidden_dim, 1))
        self.b2 = np.zeros(1)

    @staticmethod
    def _sigmoid(z):
        z = np.clip(z, -30, 30)
        return 1.0 / (1.0 + np.exp(-z))

    def fit(self, X, y):
        self.mu = X.mean(axis=0)
        self.sigma = X.std(axis=0) + 1e-8
        Xn = (X - self.mu) / self.sigma
        yv = y.reshape(-1, 1).astype(np.float64)
        self._init_params(Xn.shape[1])

        mW1 = np.zeros_like(self.W1); vW1 = np.zeros_like(self.W1)
        mb1 = np.zeros_like(self.b1); vb1 = np.zeros_like(self.b1)
        mW2 = np.zeros_like(self.W2); vW2 = np.zeros_like(self.W2)
        mb2 = np.zeros_like(self.b2); vb2 = np.zeros_like(self.b2)
        beta1, beta2, eps = 0.9, 0.999, 1e-8
        n = len(Xn)

        for t in range(1, self.epochs + 1):
            z1 = Xn @ self.W1 + self.b1
            a1 = np.maximum(0.0, z1)
            z2 = a1 @ self.W2 + self.b2
            p = self._sigmoid(z2)

            dz2 = (p - yv) / n
            dW2 = a1.T @ dz2 + 1e-3 * self.W2
            db2 = dz2.sum(axis=0)
            da1 = dz2 @ self.W2.T
            dz1 = da1 * (z1 > 0)
            dW1 = Xn.T @ dz1 + 1e-3 * self.W1
            db1 = dz1.sum(axis=0)

            for param, grad, m, v in [
                (self.W1, dW1, mW1, vW1),
                (self.b1, db1, mb1, vb1),
                (self.W2, dW2, mW2, vW2),
                (self.b2, db2, mb2, vb2),
            ]:
                m *= beta1; m += (1 - beta1) * grad
                v *= beta2; v += (1 - beta2) * (grad * grad)
                m_hat = m / (1 - beta1 ** t)
                v_hat = v / (1 - beta2 ** t)
                param -= self.lr * m_hat / (np.sqrt(v_hat) + eps)

    def predict(self, X):
        Xn = (X - self.mu) / self.sigma
        a1 = np.maximum(0.0, Xn @ self.W1 + self.b1)
        p = self._sigmoid(a1 @ self.W2 + self.b2)
        return (p.ravel() >= 0.5).astype(int)


# Build balanced dataset: 300 Empty Room + 300 Human Motion (train 70% / test 30%)
N_PER_CLASS = 300
X_clean, y_clean = [], []
for _ in range(N_PER_CLASS):
    H_e = synthesize_csi_window("empty")
    X_clean.append(extract_features(np.abs(H_e)))
    y_clean.append(0)
    H_m = synthesize_csi_window("motion")
    X_clean.append(extract_features(np.abs(H_m)))
    y_clean.append(1)

X_clean = np.array(X_clean)
y_clean = np.array(y_clean)
perm = rng.permutation(len(X_clean))
X_clean, y_clean = X_clean[perm], y_clean[perm]

split = int(0.7 * len(X_clean))
X_train, y_train = X_clean[:split], y_clean[:split]
X_test, y_test = X_clean[split:], y_clean[split:]

clf = NumpyMLPClassifier(hidden_dim=32, lr=0.01, epochs=180, seed=42)
clf.fit(X_train, y_train)

pred_clean = clf.predict(X_test)
acc_clean = float((pred_clean == y_test).mean())

# Confusion matrix for clean test set
tp_c = int(((pred_clean == 1) & (y_test == 1)).sum())
tn_c = int(((pred_clean == 0) & (y_test == 0)).sum())
fp_c = int(((pred_clean == 1) & (y_test == 0)).sum())
fn_c = int(((pred_clean == 0) & (y_test == 1)).sum())

# Evaluate noise obfuscation across multiple sigma values
# Crucially: defender injects noise into BOTH empty and motion transmissions so
# the attacker cannot simply distinguish "noisy = motion".
sigmas = [0.0, 0.05, 0.10, 0.15, 0.20, 0.30, 0.45, 0.60, 0.80]
sweep_results = []
for s in sigmas:
    X_obf, y_obf = [], []
    local_r = np.random.default_rng(1000 + int(s * 1000))
    for _ in range(150):
        # Empty + obfuscation noise
        H_e = synthesize_csi_window("empty", local_rng=local_r)
        if s > 0:
            H_e = H_e + s * (local_r.standard_normal(H_e.shape) + 1j * local_r.standard_normal(H_e.shape))
        X_obf.append(extract_features(np.abs(H_e)))
        y_obf.append(0)
        # Motion + obfuscation noise
        H_m = synthesize_csi_window("motion", local_rng=local_r)
        if s > 0:
            H_m = H_m + s * (local_r.standard_normal(H_m.shape) + 1j * local_r.standard_normal(H_m.shape))
        X_obf.append(extract_features(np.abs(H_m)))
        y_obf.append(1)
    X_obf = np.array(X_obf)
    y_obf = np.array(y_obf)
    preds = clf.predict(X_obf)
    acc = float((preds == y_obf).mean())
    motion_recall = float(((preds == 1) & (y_obf == 1)).sum() / (y_obf == 1).sum())
    empty_tnr = float(((preds == 0) & (y_obf == 0)).sum() / (y_obf == 0).sum())
    sweep_results.append({
        "sigma": s,
        "accuracy": round(acc * 100, 2),
        "motion_recall": round(motion_recall * 100, 2),
        "empty_tnr": round(empty_tnr * 100, 2),
    })

# Also evaluate adaptive attacker (re-trained directly on noisy data at sigma=0.30)
X_adapt, y_adapt = [], []
ar = np.random.default_rng(777)
OBF_SIGMA_DEMO = 0.30
for _ in range(N_PER_CLASS):
    H_e = synthesize_csi_window("empty", local_rng=ar)
    H_e += OBF_SIGMA_DEMO * (ar.standard_normal(H_e.shape) + 1j * ar.standard_normal(H_e.shape))
    X_adapt.append(extract_features(np.abs(H_e)))
    y_adapt.append(0)
    H_m = synthesize_csi_window("motion", local_rng=ar)
    H_m += OBF_SIGMA_DEMO * (ar.standard_normal(H_m.shape) + 1j * ar.standard_normal(H_m.shape))
    X_adapt.append(extract_features(np.abs(H_m)))
    y_adapt.append(1)
X_adapt = np.array(X_adapt); y_adapt = np.array(y_adapt)
perm2 = ar.permutation(len(X_adapt))
X_adapt, y_adapt = X_adapt[perm2], y_adapt[perm2]
clf_adapt = NumpyMLPClassifier(hidden_dim=32, lr=0.01, epochs=180, seed=99)
clf_adapt.fit(X_adapt[:split], y_adapt[:split])
pred_adapt = clf_adapt.predict(X_adapt[split:])
acc_adapt_030 = float((pred_adapt == y_adapt[split:]).mean())

# Representative Subcarrier-10 traces for the 3-panel plot
prng = np.random.default_rng(2025)
H_empty_plot = synthesize_csi_window("empty", local_rng=prng)
H_motion_plot = synthesize_csi_window("motion", local_rng=prng)
H_obf_plot = synthesize_csi_window("obfuscated", noise_sigma=OBF_SIGMA_DEMO, local_rng=prng)

sub_idx = 10  # Subcarrier-10
amp_empty = np.abs(H_empty_plot[:, sub_idx])
amp_motion = np.abs(H_motion_plot[:, sub_idx])
amp_obf = np.abs(H_obf_plot[:, sub_idx])

stats = {
    "subcarrier_10_empty_mean": round(float(amp_empty.mean()), 4),
    "subcarrier_10_empty_std": round(float(amp_empty.std()), 4),
    "subcarrier_10_motion_mean": round(float(amp_motion.mean()), 4),
    "subcarrier_10_motion_std": round(float(amp_motion.std()), 4),
    "subcarrier_10_obf_mean": round(float(amp_obf.mean()), 4),
    "subcarrier_10_obf_std": round(float(amp_obf.std()), 4),
    "clean_test_accuracy_pct": round(acc_clean * 100, 2),
    "clean_confusion_matrix": {"TP": tp_c, "TN": tn_c, "FP": fp_c, "FN": fn_c},
    "obf_demo_sigma": OBF_SIGMA_DEMO,
    "adaptive_attacker_accuracy_sigma_030_pct": round(acc_adapt_030 * 100, 2),
    "sweep": sweep_results,
    "train_samples": int(split),
    "test_samples": int(len(X_clean) - split),
    "num_subcarriers": NUM_SUBCARRIERS,
    "duration_sec": DURATION_SEC,
    "sample_rate_hz": SAMPLE_RATE_HZ,
}

with open("sim_results.json", "w", encoding="utf-8") as f:
    json.dump(stats, f, indent=2)


def get_font(size, bold=False):
    candidates = [
        ("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"),
        ("C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf"),
        ("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf"),
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


# =========================================================
# Plot 1: colab_subcarrier_graph.png (3-Panel stacked chart)
# =========================================================
W, H_IMG = 1800, 1280
img = Image.new("RGB", (W, H_IMG), (255, 255, 255))
draw = ImageDraw.Draw(img)

f_title = get_font(34, bold=True)
f_sub = get_font(26, bold=True)
f_label = get_font(22, bold=False)
f_tick = get_font(20, bold=False)

draw.text(
    (W // 2, 34),
    "Subcarrier-10 Amplitude Comparison (30-Subcarrier Synthetic CSI, 10 s Window)",
    fill=(20, 25, 35),
    font=f_title,
    anchor="mm",
)

panels = [
    ("(a) Empty Room Baseline (Static Multipath + Thermal Noise)", amp_empty, (31, 119, 180), 0.0, 2.2),
    ("(b) Human Motion (Dynamic Fresnel Zone Scattering)", amp_motion, (214, 79, 40), 0.0, 2.2),
    ("(c) Noise Obfuscation Defense (Artificial Noise Injection, sigma = 0.30)", amp_obf, (44, 140, 82), 0.0, 2.8),
]

left, right = 130, W - 55
top_start = 95
panel_h = 310
gap = 78

for idx, (title, yvals, color, ymin, ymax) in enumerate(panels):
    y0 = top_start + idx * (panel_h + gap)
    y1 = y0 + panel_h

    # Panel background & border
    draw.rectangle([left, y0, right, y1], fill=(250, 251, 253), outline=(90, 98, 110), width=2)

    # Grid lines
    n_yticks = 4
    for k in range(n_yticks + 1):
        val = ymin + (ymax - ymin) * (k / n_yticks)
        py = y1 - int((val - ymin) / (ymax - ymin) * panel_h)
        draw.line([(left, py), (right, py)], fill=(224, 228, 234), width=1)
        draw.text((left - 12, py), f"{val:.1f}", fill=(55, 62, 72), font=f_tick, anchor="rm")

    for t in range(0, 11, 2):
        px = left + int((t / 10.0) * (right - left))
        draw.line([(px, y0), (px, y1)], fill=(224, 228, 234), width=1)
        draw.text((px, y1 + 10), f"{t}", fill=(55, 62, 72), font=f_tick, anchor="ma")

    # Title above panel
    draw.text((left, y0 - 30), title, fill=(25, 32, 42), font=f_sub, anchor="la")

    # Stats badge inside top-right
    badge = f"mean = {yvals.mean():.2f},  std = {yvals.std():.2f}"
    draw.rectangle([right - 340, y0 + 10, right - 12, y0 + 46], fill=(255, 255, 255), outline=(180, 186, 196), width=1)
    draw.text((right - 176, y0 + 28), badge, fill=(40, 48, 58), font=f_tick, anchor="mm")

    # Plot waveform
    pts = []
    for i in range(len(TIME_AXIS)):
        px = left + (TIME_AXIS[i] / DURATION_SEC) * (right - left)
        clipped = min(max(yvals[i], ymin), ymax)
        py = y1 - ((clipped - ymin) / (ymax - ymin)) * panel_h
        pts.append((px, py))
    draw.line(pts, fill=color, width=3)

    # Y-axis label
    y_lbl = Image.new("RGBA", (220, 40), (255, 255, 255, 0))
    yd = ImageDraw.Draw(y_lbl)
    yd.text((110, 20), "|H(f10, t)| (a.u.)", fill=(35, 42, 52), font=f_label, anchor="mm")
    y_lbl_rot = y_lbl.rotate(90, expand=True)
    img.paste(y_lbl_rot, (32, (y0 + y1) // 2 - 110), y_lbl_rot)

draw.text(((left + right) // 2, H_IMG - 28), "Time (seconds)", fill=(25, 32, 42), font=f_label, anchor="mm")
img.save("colab_subcarrier_graph.png", dpi=(300, 300))

# =========================================================
# Plot 2: obfuscation_tradeoff.png (Accuracy vs Sigma)
# =========================================================
W2, H2 = 1600, 820
img2 = Image.new("RGB", (W2, H2), (255, 255, 255))
d2 = ImageDraw.Draw(img2)

d2.text(
    (W2 // 2, 40),
    "Adversarial MLPClassifier Accuracy vs. Artificial Noise Injection Level",
    fill=(20, 25, 35),
    font=f_title,
    anchor="mm",
)

l2, r2, t2, b2 = 135, W2 - 70, 95, H2 - 110
d2.rectangle([l2, t2, r2, b2], fill=(250, 251, 253), outline=(90, 98, 110), width=2)

s_vals = [row["sigma"] for row in sweep_results]
a_vals = [row["accuracy"] for row in sweep_results]
rec_vals = [row["motion_recall"] for row in sweep_results]

s_max = 0.85
y_min2, y_max2 = 40.0, 105.0

for yv in [40, 50, 60, 70, 80, 90, 100]:
    py = b2 - int((yv - y_min2) / (y_max2 - y_min2) * (b2 - t2))
    d2.line([(l2, py), (r2, py)], fill=(224, 228, 234), width=1)
    d2.text((l2 - 12, py), f"{yv}%", fill=(55, 62, 72), font=f_tick, anchor="rm")

for sv in [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]:
    px = l2 + int((sv / s_max) * (r2 - l2))
    d2.line([(px, t2), (px, b2)], fill=(224, 228, 234), width=1)
    d2.text((px, b2 + 12), f"{sv:.1f}", fill=(55, 62, 72), font=f_tick, anchor="ma")

# Random-guess dashed baseline (50%)
py50 = b2 - int((50.0 - y_min2) / (y_max2 - y_min2) * (b2 - t2))
for xx in range(l2, r2, 22):
    d2.line([(xx, py50), (min(xx + 12, r2), py50)], fill=(150, 60, 60), width=2)
d2.text((r2 - 12, py50 - 16), "Random Guessing Baseline (50%)", fill=(150, 60, 60), font=f_tick, anchor="rb")

# Plot overall accuracy curve
acc_pts = []
rec_pts = []
for s, a, rc in zip(s_vals, a_vals, rec_vals):
    px = l2 + (s / s_max) * (r2 - l2)
    pya = b2 - ((a - y_min2) / (y_max2 - y_min2)) * (b2 - t2)
    pyr = b2 - ((rc - y_min2) / (y_max2 - y_min2)) * (b2 - t2)
    acc_pts.append((px, pya))
    rec_pts.append((px, pyr))

d2.line(acc_pts, fill=(31, 95, 168), width=5)
d2.line(rec_pts, fill=(214, 110, 35), width=3)

for px, py in acc_pts:
    d2.ellipse([px - 7, py - 7, px + 7, py + 7], fill=(31, 95, 168), outline=(255, 255, 255), width=2)
for px, py in rec_pts:
    d2.rectangle([px - 5, py - 5, px + 5, py + 5], fill=(214, 110, 35), outline=(255, 255, 255), width=1)

# Legend
d2.rectangle([r2 - 390, t2 + 18, r2 - 18, t2 + 96], fill=(255, 255, 255), outline=(170, 178, 190), width=1)
d2.line([(r2 - 372, t2 + 40), (r2 - 322, t2 + 40)], fill=(31, 95, 168), width=5)
d2.text((r2 - 310, t2 + 40), "Overall Accuracy (%)", fill=(30, 36, 46), font=f_tick, anchor="lm")
d2.line([(r2 - 372, t2 + 72), (r2 - 322, t2 + 72)], fill=(214, 110, 35), width=3)
d2.text((r2 - 310, t2 + 72), "Human Motion Recall (%)", fill=(30, 36, 46), font=f_tick, anchor="lm")

d2.text(((l2 + r2) // 2, H2 - 42), "Injected Complex Noise Standard Deviation (sigma_obf)", fill=(25, 32, 42), font=f_label, anchor="mm")
y_lbl2 = Image.new("RGBA", (320, 44), (255, 255, 255, 0))
ImageDraw.Draw(y_lbl2).text((160, 22), "Classifier Score (%)", fill=(35, 42, 52), font=f_label, anchor="mm")
y_lbl2_rot = y_lbl2.rotate(90, expand=True)
img2.paste(y_lbl2_rot, (32, (t2 + b2) // 2 - 160), y_lbl2_rot)
img2.save("obfuscation_tradeoff.png", dpi=(300, 300))

print("SIMULATION_DONE")
print(json.dumps(stats, indent=2))
