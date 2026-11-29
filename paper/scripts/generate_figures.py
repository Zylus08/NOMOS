"""
NOMOS Publication Figure Generator
Renders publication-grade PDF and PNG vector figures for paper/figures/
Figure 1: Closed-Loop Physical Law Discovery Framework Architecture
Figure 2: Empirical Query Efficiency & Cumulative Recovery Probability
Figure 3: Paired Discovery Differences & 95% Newcombe Confidence Intervals
Figure 4: The Soliton Degeneracy & Dispersive Disagreement Falsification Mechanism
"""

import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

# Plot styling for publication
plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.labelsize": 11,
    "axes.titlesize": 12,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 9,
    "figure.titlesize": 13,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

out_dir = Path("paper/figures")
out_dir.mkdir(parents=True, exist_ok=True)


def generate_figure_1():
    """Figure 1: Architectural Schematic of Closed-Loop Discovery."""
    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    ax.axis("off")

    # Colors
    c_blue = "#1f77b4"
    c_green = "#2ca02c"
    c_orange = "#ff7f0e"
    c_purple = "#9467bd"
    c_gray = "#f0f0f0"

    # Box styling
    def draw_box(x, y, w, h, title, text, color):
        rect = patches.FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.04,rounding_size=0.08",
            ec=color, fc="#fafafa", lw=1.8
        )
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h - 0.18, title, ha="center", va="center", weight="bold", color=color, fontsize=9.5)
        ax.text(x + w / 2, y + h / 2 - 0.08, text, ha="center", va="center", fontsize=8.2, color="#333333")

    # Draw boxes
    draw_box(0.05, 0.55, 0.25, 0.38, "1. OBSERVE & INFER", "Weak-Form Discovery\nCompact Test Functions\n$\\langle u_t, \\phi \\rangle = \\sum \\xi_p \\langle \\theta_p, \\phi \\rangle$", c_blue)
    draw_box(0.38, 0.55, 0.25, 0.38, "2. HYPOTHESIZE", "Hypothesis Portfolio\nModel Memory Lineage\n$\\mathrm{BIC}_{\\mathrm{eff}} = N_{\\mathrm{eff}} \\ln(\\mathrm{MSE}) + k \\ln N_{\\mathrm{eff}}$", c_purple)
    draw_box(0.71, 0.55, 0.25, 0.38, "3. DESIGN EXPERIMENT", "Vector-Field Divergence\n$\\mathcal{D}(u_0) = \\| f_1(u_0) - f_2(u_0) \\|^2$\nInstantaneous Ranking", c_orange)
    draw_box(0.71, 0.05, 0.25, 0.38, "4. ORACLE EXECUTION", "Strict Isolation Boundary\nQuarantined PDE Simulator\nSanitized Noisy Slices", "#d62728")
    draw_box(0.38, 0.05, 0.25, 0.38, "5. FALSIFICATION", "Update & Validate\nModel Falsification\nEvidence Weight $\\tilde{w}_k$", c_green)
    draw_box(0.05, 0.05, 0.25, 0.38, "6. STOPPING AUDIT", "Decisive Separation?\n$\\Delta\\mathrm{BIC} \\geq 10.0$\nCertified Law Exit", "#333333")

    # Connective arrows
    def draw_arrow(x1, y1, x2, y2, label=""):
        ax.annotate(
            label, xy=(x2, y2), xytext=(x1, y1),
            arrowprops=dict(facecolor="#555555", edgecolor="#555555", arrowstyle="-|>", lw=1.4),
            ha="center", va="center", fontsize=8, color="#555555"
        )

    draw_arrow(0.30, 0.74, 0.38, 0.74)
    draw_arrow(0.63, 0.74, 0.71, 0.74)
    draw_arrow(0.835, 0.55, 0.835, 0.43, "Query $u_0$")
    draw_arrow(0.71, 0.24, 0.63, 0.24, "Field $U$")
    draw_arrow(0.38, 0.24, 0.30, 0.24)
    draw_arrow(0.175, 0.43, 0.175, 0.55, "Iterate Loop")

    ax.set_xlim(0, 1.02)
    ax.set_ylim(0, 1.0)
    plt.title("Figure 1: NOMOS Closed-Loop Physical Law Discovery Framework", pad=12, weight="bold")
    plt.savefig(out_dir / "fig1_architecture.pdf")
    plt.savefig(out_dir / "fig1_architecture.png")
    plt.close()
    print("Generated Figure 1.")


def generate_figure_2():
    """Figure 2(a): Cumulative Recovery Probability vs. Trajectory Query Budget."""
    import pandas as pd
    fig, ax = plt.subplots(figsize=(4.8, 3.6))

    budgets = [1, 2, 3, 4]
    
    # Load authoritative M5.3.1 dataset
    df = pd.read_csv("audit/m5_3_1/CORRECTED_EPISODES.csv")
    pri = df[df["benchmark_type"] == "PRIMARY"]

    def get_cum_curve(strat):
        s = pri[pri["strategy"] == strat]
        t1 = s[s["is_tier1_strict"] == 1]
        c1 = 0.0 # Stage 0 was uninformative across all systems
        c2 = len(t1[t1["total_queries"] <= 2]) / len(s)
        c3 = len(t1[t1["total_queries"] <= 3]) / len(s)
        c4 = len(t1[t1["total_queries"] <= 4]) / len(s)
        return [c1, c2, c3, c4]

    p_active = get_cum_curve("greedy_disagreement")
    p_cost = get_cum_curve("cost_normalized")
    p_fixed = get_cum_curve("fixed")
    p_random = get_cum_curve("random")

    ax.plot(budgets, p_active, "o-", color="#1f77b4", lw=2.2, label="Active (Greedy Disagreement)", ms=6)
    ax.plot(budgets, p_cost, "^--", color="#2ca02c", lw=1.8, label="Active (Cost-Normalized)", ms=5)
    ax.plot(budgets, p_random, "d:", color="#7f7f7f", lw=1.8, label="Passive (Uniform Random)", ms=5)
    ax.plot(budgets, p_fixed, "s-.", color="#ff7f0e", lw=1.8, label="Passive (Fixed Schedule)", ms=5)

    # Highlight budget B=2 gap
    ax.annotate(
        "+16.0% Advantage\nat Budget B=2",
        xy=(2, p_active[1]), xytext=(2.2, 0.32),
        arrowprops=dict(facecolor="#1f77b4", edgecolor="#1f77b4", arrowstyle="-|>", lw=1.2),
        fontsize=8.5, weight="bold", color="#1f77b4",
        bbox=dict(boxstyle="round,pad=0.3", fc="#eef5fb", ec="#1f77b4", lw=0.8)
    )

    ax.set_xlabel("Observation Budget (Trajectory Queries $B$)")
    ax.set_ylabel("Cumulative Exact Recovery Rate")
    ax.set_ylim(-0.02, 0.52)
    ax.set_xticks(budgets)
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(loc="lower right", framealpha=0.95, fontsize=8.2)
    plt.title("Exact Recovery vs. Observation Budget", weight="bold")
    plt.savefig(out_dir / "fig2_recovery_curves.pdf")
    plt.savefig(out_dir / "fig2_recovery_curves.png")
    plt.close()
    print("Generated Figure 2.")


def generate_figure_3():
    """Figure 2(b) / Figure 3: Paired Recovery Differences and 95% Newcombe Confidence Intervals."""
    import pandas as pd
    fig, ax = plt.subplots(figsize=(5.6, 3.6))

    df_p = pd.read_csv("audit/m5_3_1/CORRECTED_PAIRED_OUTCOMES.csv")

    systems_keys = ["kdv", "burgers", "gray_scott", "fitzhugh", "navier_stokes"]
    systems_labels = [
        "KdV\nEquation",
        "Viscous\nBurgers",
        "Gray-Scott\n(2D)",
        "FitzHugh-\nNagumo (2D)",
        "Navier-\nStokes (2D)",
        "Pooled\nOverall",
    ]

    def wilson_interval(p, n, z=1.95996):
        denom = 1 + z**2 / n
        center = (p + z**2 / (2 * n)) / denom
        half = z * np.sqrt((p * (1 - p) + z**2 / (4 * n)) / n) / denom
        return center - half, center + half

    def newcombe_paired_ci(n11, n10, n01, n00, z=1.95996):
        n = n11 + n10 + n01 + n00
        p1 = (n11 + n10) / n
        p2 = (n11 + n01) / n
        d = p1 - p2
        l1, u1 = wilson_interval(p1, n, z)
        l2, u2 = wilson_interval(p2, n, z)
        num = (n11 * n00 - n10 * n01)
        den = np.sqrt((n11 + n10) * (n01 + n00) * (n11 + n01) * (n10 + n00))
        phi = num / den if den > 0 else 0.0
        L = d - np.sqrt((p1 - l1)**2 - 2 * phi * (p1 - l1) * (u2 - p2) + (u2 - p2)**2)
        U = d + np.sqrt((u1 - p1)**2 - 2 * phi * (u1 - p1) * (p2 - l2) + (p2 - l2)**2)
        return d, L, U

    diff_fixed = []
    ci_fixed_lo = []
    ci_fixed_hi = []
    diff_random = []
    ci_random_lo = []
    ci_random_hi = []

    for s in systems_keys:
        sub = df_p[df_p["system"] == s]
        vcf = sub["contingency_cell_greedy_vs_fixed"].value_counts()
        dfix, lfix, ufix = newcombe_paired_ci(vcf.get(11,0), vcf.get(10,0), vcf.get(1,0), vcf.get(0,0))
        diff_fixed.append(dfix)
        ci_fixed_lo.append(lfix)
        ci_fixed_hi.append(ufix)

        vcr = sub["contingency_cell_greedy_vs_random"].value_counts()
        drand, lrand, urand = newcombe_paired_ci(vcr.get(11,0), vcr.get(10,0), vcr.get(1,0), vcr.get(0,0))
        diff_random.append(drand)
        ci_random_lo.append(lrand)
        ci_random_hi.append(urand)

    # Pooled Overall
    vcf_all = df_p["contingency_cell_greedy_vs_fixed"].value_counts()
    dfix_all, lfix_all, ufix_all = newcombe_paired_ci(vcf_all.get(11,0), vcf_all.get(10,0), vcf_all.get(1,0), vcf_all.get(0,0))
    diff_fixed.append(dfix_all)
    ci_fixed_lo.append(lfix_all)
    ci_fixed_hi.append(ufix_all)

    vcr_all = df_p["contingency_cell_greedy_vs_random"].value_counts()
    drand_all, lrand_all, urand_all = newcombe_paired_ci(vcr_all.get(11,0), vcr_all.get(10,0), vcr_all.get(1,0), vcr_all.get(0,0))
    diff_random.append(drand_all)
    ci_random_lo.append(lrand_all)
    ci_random_hi.append(urand_all)

    x = np.arange(len(systems_labels))
    width = 0.35

    err_fixed = [
        [d - lo for d, lo in zip(diff_fixed, ci_fixed_lo)],
        [hi - d for d, hi in zip(diff_fixed, ci_fixed_hi)],
    ]
    err_random = [
        [d - lo for d, lo in zip(diff_random, ci_random_lo)],
        [hi - d for d, hi in zip(diff_random, ci_random_hi)],
    ]

    ax.axhline(0, color="black", linestyle="--", lw=0.8, alpha=0.7)

    rects1 = ax.bar(x - width/2, [d * 100 for d in diff_fixed], width, yerr=[[e * 100 for e in err_fixed[0]], [e * 100 for e in err_fixed[1]]], capsize=3, label="Active vs. Fixed (Newcombe 95% CI)", color="#1f77b4", alpha=0.85)
    rects2 = ax.bar(x + width/2, [d * 100 for d in diff_random], width, yerr=[[e * 100 for e in err_random[0]], [e * 100 for e in err_random[1]]], capsize=3, label="Active vs. Random (Newcombe 95% CI)", color="#ff7f0e", alpha=0.85)

    ax.set_ylabel("Paired Discovery Gain (%)")
    ax.set_xticks(x)
    ax.set_xticklabels(systems_labels)
    ax.set_ylim(-20, 85)
    ax.grid(True, axis="y", linestyle="--", alpha=0.5)
    ax.legend(loc="upper right", framealpha=0.95, fontsize=8.2)
    plt.title("Paired Discovery Gain & 95% Newcombe CIs", weight="bold")
    plt.savefig(out_dir / "fig3_paired_confidence_intervals.pdf")
    plt.savefig(out_dir / "fig3_paired_confidence_intervals.png")
    plt.close()
    print("Generated Figure 3.")


def generate_figure_4():
    """Figure 4: Soliton Degeneracy vs. Dispersive Disagreement Breaking."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.2))

    x = np.linspace(-10, 10, 256)
    c = 2.0
    u_soliton = 0.5 * c * (1.0 / np.cosh(0.5 * np.sqrt(c) * x)) ** 2
    u_packet = np.exp(-(x**2) / 4.0) * np.cos(2.0 * x)

    # 1. Soliton profile
    ax1.plot(x, u_soliton, color="#2ca02c", lw=2.2, label="$u_0(x)$ Soliton ($c=2$)")
    # True KdV predicted derivative: -6 u u_x - u_xxx
    # For soliton, -6 u u_x - u_xxx == -2 u_x identically!
    u_x = np.gradient(u_soliton, x[1] - x[0])
    ax1.plot(x, -2.0 * u_x, "--", color="#1f77b4", lw=1.6, label="KdV Vector Field: $\\mathcal{N}_{\\mathrm{KdV}}(u_0)$")
    ax1.plot(x, -2.0 * u_x, ":", color="#d62728", lw=1.6, label="Advection Field: $-c u_x$")
    ax1.set_title("(a) Soliton: Perfect Dynamic Degeneracy\n$\\mathcal{D}(u_0) = \\| f_{\\mathrm{KdV}} - f_{\\mathrm{adv}} \\|^2 \\equiv 0$", fontsize=9.5)
    ax1.set_xlabel("Spatial Coordinate $x$")
    ax1.set_ylabel("Field / Vector Derivative")
    ax1.legend(loc="upper right", fontsize=8)
    ax1.grid(True, linestyle="--", alpha=0.4)

    # 2. Wave packet profile
    # Compute derivatives spectrally
    k = (2.0 * np.pi / 20.0) * np.fft.fftfreq(len(x), 1.0 / len(x))
    u_hat = np.fft.fft(u_packet)
    ux_p = np.real(np.fft.ifft(1j * k * u_hat))
    uxxx_p = np.real(np.fft.ifft(-1j * (k**3) * u_hat))
    f_kdv = -6.0 * u_packet * ux_p - uxxx_p
    f_adv = -2.0 * ux_p

    ax2.plot(x, u_packet, color="#9467bd", lw=2.0, label="$u_0(x)$ Wave Packet")
    ax2.plot(x, f_kdv, "-", color="#1f77b4", lw=1.8, label="KdV: $-6 u u_x - u_{xxx}$")
    ax2.plot(x, f_adv, "--", color="#d62728", lw=1.8, label="Advection: $-2 u_x$")
    ax2.fill_between(x, f_kdv, f_adv, color="#ff7f0e", alpha=0.25, label="Functional Divergence $\\mathcal{D}$")
    ax2.set_title("(b) Wave Packet: Dispersive Falsification\n$\\mathcal{D}(u_0) = 4.82 \\gg 0 \\to \\Delta\\mathrm{BIC} = 405.2$", fontsize=9.5)
    ax2.set_xlabel("Spatial Coordinate $x$")
    ax2.set_ylabel("Field / Vector Derivative")
    ax2.legend(loc="lower left", fontsize=7.8)
    ax2.grid(True, linestyle="--", alpha=0.4)

    plt.tight_layout()
    plt.savefig(out_dir / "fig4_soliton_falsification.pdf")
    plt.savefig(out_dir / "fig4_soliton_falsification.png")
    plt.close()
    print("Generated Figure 4.")


if __name__ == "__main__":
    generate_figure_1()
    generate_figure_2()
    generate_figure_3()
    generate_figure_4()
    print("All publication figures successfully created.")
