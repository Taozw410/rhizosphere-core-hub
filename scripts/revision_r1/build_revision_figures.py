from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


ROOT = Path(r"D:\CodexWork\mic-re")
INPUT = ROOT / "paper3_revision_20261222" / "inputs"
ANALYSIS = ROOT / "paper3_revision_20261222" / "analysis"
OUT = ROOT / "paper3_revision_20261222" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.labelsize": 9,
        "axes.titlesize": 10,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "legend.fontsize": 8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    }
)

EST_ORDER = ["sparcc", "spearman_clr", "mb_adj", "glasso_wi"]
EST_LABEL = {
    "sparcc": "SparCC",
    "spearman_clr": "CLR-Spearman",
    "mb_adj": "MB",
    "glasso_wi": "GLasso",
}
COLORS = {
    "sparcc": "#D55E00",
    "spearman_clr": "#E69F00",
    "mb_adj": "#009E73",
    "glasso_wi": "#0072B2",
}


def save_figure(fig: plt.Figure, stem: str) -> None:
    fig.savefig(OUT / f"{stem}.pdf", bbox_inches="tight")
    fig.savefig(OUT / f"{stem}.tiff", dpi=600, bbox_inches="tight", pil_kwargs={"compression": "tiff_lzw"})
    plt.close(fig)


def figure1() -> None:
    df = pd.read_csv(INPUT / "core_prevalence.csv")
    df = df[df["feature"] != "unassigned"].sort_values(
        "min_crop_core_fraction", ascending=False
    ).head(12)
    df = df.iloc[::-1].reset_index(drop=True)
    labels = [
        x.replace("g__", "").replace("f__", "")
        for x in df["feature"]
    ]
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    y = np.arange(len(df))
    crop_colors = {"maize": "#0072B2", "rice": "#009E73", "wheat": "#E69F00"}
    for crop in ("maize", "rice", "wheat"):
        ax.scatter(
            df[f"core_fraction_{crop}"],
            y,
            s=34,
            color=crop_colors[crop],
            label=crop,
            zorder=3,
        )
    ax.scatter(
        df["min_crop_core_fraction"],
        y,
        marker="s",
        s=24,
        color="black",
        label="minimum",
        zorder=4,
    )
    ax.set_yticks(y, labels)
    ax.set_xlim(0, 1.02)
    ax.set_xlabel("Crop-level core fraction")
    ax.grid(axis="x", color="#E5E7EB", lw=0.6)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.09))
    save_figure(fig, "Figure_1")


def figure2() -> None:
    raw = pd.read_csv(INPUT / "core_hub_net_settings.csv")
    settings = ["main", "g3000", "l010", "norare", "s015", "s040"]
    setting_label = {
        "main": "Primary",
        "g3000": "Depth >=3,000",
        "l010": "lambda ratio 0.1",
        "norare": "No rare filter",
        "s015": "Prevalence 15%",
        "s040": "Prevalence 40%",
    }
    matrix = raw.pivot(index="estimator", columns="setting", values="rho").reindex(
        index=EST_ORDER, columns=settings
    )
    partial = pd.read_csv(INPUT / "partial_core_hub_freedman_lane.csv")
    partial["estimator_key"] = partial["estimator"].map(
        {"SparCC": "sparcc", "CLR-Spearman": "spearman_clr", "MB": "mb_adj", "GLasso": "glasso_wi"}
    )
    pmat = partial.pivot(index="estimator_key", columns="metric", values="partial_rho").reindex(
        index=EST_ORDER, columns=["degree", "eigenvector"]
    )

    fig, axes = plt.subplots(2, 1, figsize=(7.4, 6.2), gridspec_kw={"height_ratios": [1.15, 0.85]})
    for ax, data, title, fmt, star in [
        (axes[0], matrix, "A  Raw core-hub association", "{:.2f}", False),
        (axes[1], pmat, "B  Prevalence/abundance-adjusted association", "{:.2f}", True),
    ]:
        im = ax.imshow(data.to_numpy(), cmap="RdBu_r", vmin=-0.65, vmax=0.65, aspect="auto")
        ax.set_title(title, loc="left", fontweight="bold")
        ax.set_yticks(np.arange(len(EST_ORDER)), [EST_LABEL[x] for x in EST_ORDER])
        if ax is axes[0]:
            ax.set_xticks(np.arange(len(settings)), [setting_label[x] for x in settings], rotation=20, ha="right")
        else:
            ax.set_xticks(np.arange(len(data.columns)), ["Degree", "Eigenvector"])
        for i in range(data.shape[0]):
            for j in range(data.shape[1]):
                value = data.iloc[i, j]
                if pd.isna(value):
                    text = "NA"
                else:
                    text = fmt.format(value)
                if star and not pd.isna(value):
                    p_key = "degree" if j == 0 else "eigenvector"
                    pval = partial[(partial["estimator_key"] == EST_ORDER[i]) & (partial["metric"] == p_key)][
                        "p_freedman_lane"
                    ].iloc[0]
                    if pval < 0.05:
                        text += "*"
                ax.text(j, i, text, ha="center", va="center", fontsize=8)
    fig.subplots_adjust(hspace=0.65)
    save_figure(fig, "Figure_2")


def figure3() -> None:
    lcc = pd.read_csv(ANALYSIS / "revision_lcc_retention_all_networks.csv")
    lcc = lcc[lcc["setting"] == "main"]
    common = pd.read_csv(ANALYSIS / "revision_lcc_common_intersection_counts.csv")
    common = common[common["setting"] == "main"]

    fig, axes = plt.subplots(1, 2, figsize=(7.6, 4.2), gridspec_kw={"width_ratios": [1, 1]})
    data = [
        lcc.loc[lcc["estimator"] == est, "lcc_fraction"].to_numpy()
        for est in EST_ORDER
    ]
    bp = axes[0].boxplot(
        data,
        patch_artist=True,
        tick_labels=[EST_LABEL[x] for x in EST_ORDER],
        showfliers=False,
        widths=0.62,
    )
    for patch, est in zip(bp["boxes"], EST_ORDER):
        patch.set_facecolor(COLORS[est])
        patch.set_alpha(0.65)
    for i, est in enumerate(EST_ORDER, start=1):
        vals = data[i - 1]
        jitter = np.linspace(-0.14, 0.14, len(vals))
        axes[0].scatter(i + jitter, vals, s=5, color="#222222", alpha=0.25, linewidths=0)
    axes[0].set_ylim(-0.03, 1.03)
    axes[0].set_ylabel("Proportion of nodes retained in LCC")
    axes[0].tick_params(axis="x", rotation=20)
    axes[0].set_title("A  LCC retention", loc="left", fontweight="bold")

    axes[1].hist(common["common_n"], bins=np.arange(-0.5, max(common["common_n"]) + 10, 10), color="#56B4E9", edgecolor="white")
    axes[1].axvline(common["common_n"].median(), color="#D55E00", lw=1.5, label=f"median = {common['common_n'].median():.0f}")
    axes[1].set_xlabel("Features shared by all four LCCs")
    axes[1].set_ylabel("Paired networks")
    axes[1].set_title("B  Common-node coverage", loc="left", fontweight="bold")
    axes[1].legend(frameon=False, loc="upper right")
    save_figure(fig, "Figure_3")


def figure4() -> None:
    df = pd.read_csv(ANALYSIS / "revision_cluster_bootstrap_group_diff.csv")
    metrics = [
        ("btw_null_z", "A  Betweenness"),
        ("eig_null_z", "B  Eigenvector"),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 4.1), sharey=False)
    for ax, (metric, title) in zip(axes, metrics):
        part = df[df["metric"] == metric].set_index("estimator").reindex(EST_ORDER)
        x = np.arange(len(EST_ORDER))
        y = part["difference"].to_numpy()
        low = y - part["ci_low"].to_numpy()
        high = part["ci_high"].to_numpy() - y
        ax.axhline(0, color="#6B7280", lw=0.9, ls=":")
        ax.errorbar(
            x,
            y,
            yerr=np.vstack([low, high]),
            fmt="none",
            ecolor="#374151",
            elinewidth=1.2,
            capsize=3,
        )
        ax.scatter(x, y, s=42, c=[COLORS[e] for e in EST_ORDER], zorder=3)
        ax.set_xticks(x, [EST_LABEL[e] for e in EST_ORDER], rotation=20, ha="right")
        ax.set_title(title, loc="left", fontweight="bold")
        ax.grid(axis="y", color="#E5E7EB", lw=0.5)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("Core minus non-core null z")
    save_figure(fig, "Figure_4")


def figure5() -> None:
    df = pd.read_csv(INPUT / "stable_broker_taxa.csv").dropna(
        subset=["stable_broker_score", "min_crop_core_fraction"]
    )
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    candidate = df["candidate_stable_broker"].astype(bool)
    strict = df["strict_stable_broker"].astype(bool)
    core = df["min_crop_core_fraction"] >= 0.40
    other = ~(candidate | core)
    ax.scatter(
        df.loc[other, "min_crop_core_fraction"],
        df.loc[other, "stable_broker_score"],
        s=8,
        color="#B8BEC7",
        alpha=0.55,
        linewidths=0,
        label="other feature",
    )
    ax.scatter(
        df.loc[core, "min_crop_core_fraction"],
        df.loc[core, "stable_broker_score"],
        s=18,
        color="#0072B2",
        alpha=0.8,
        linewidths=0,
        label="core (score >=0.40)",
    )
    ax.scatter(
        df.loc[candidate & ~strict, "min_crop_core_fraction"],
        df.loc[candidate & ~strict, "stable_broker_score"],
        s=38,
        color="#E69F00",
        edgecolors="white",
        linewidths=0.5,
        label="candidate stable broker",
    )
    ax.scatter(
        df.loc[strict, "min_crop_core_fraction"],
        df.loc[strict, "stable_broker_score"],
        s=50,
        color="#D55E00",
        edgecolors="white",
        linewidths=0.5,
        label="strict stable broker",
    )
    label_offsets = {
        "g__Kutzneria": (0.10, 0.93),
        "g__Flavisolibacter sp.": (0.17, 0.86),
        "g__Sinorhizobium sp. RAC02": (0.14, 0.75),
        "g__Actinosynnema pretiosum": (0.25, 0.69),
    }
    for feature, text_pos in label_offsets.items():
        row = df[df["feature"] == feature]
        if row.empty:
            continue
        r = row.iloc[0]
        ax.annotate(
            feature.replace("g__", ""),
            (r["min_crop_core_fraction"], r["stable_broker_score"]),
            xytext=text_pos,
            textcoords="data",
            fontsize=7,
            arrowprops={"arrowstyle": "-", "color": "#7B8794", "lw": 0.5},
        )
    ax.set_xlabel("Cross-study core score")
    ax.set_ylabel("Stable-broker score")
    ax.set_xlim(-0.03, 1.03)
    ax.set_ylim(0, 1.03)
    ax.grid(color="#EEF0F3", lw=0.5)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.11))
    save_figure(fig, "Figure_5")


def graphical_abstract() -> None:
    fig, ax = plt.subplots(figsize=(10.5, 5.4))
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 5.4)
    ax.axis("off")
    ax.text(
        0.35,
        5.02,
        "Core status is not a proxy for rhizosphere network role",
        fontsize=19,
        fontweight="bold",
        color="#172B3A",
    )
    boxes = [
        (0.45, 3.55, 4.55, 1.05, "45 rhizosphere projects\n1,219 samples | maize, rice, wheat", "#DDEAF2"),
        (5.35, 3.55, 4.55, 1.05, "4 estimators x 6 settings\nmatched paired networks", "#E5DDF4"),
        (0.45, 2.18, 4.55, 1.05, "Prevalence and abundance\nadjusted associations", "#F4E1D5"),
        (5.35, 2.18, 4.55, 1.05, "Density, StARS and LCC\nsensitivity analyses", "#DDEFE4"),
    ]
    for x, y, w, h, text, color in boxes:
        patch = FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.08,rounding_size=0.12",
            facecolor=color,
            edgecolor="#708090",
            linewidth=1.2,
        )
        ax.add_patch(patch)
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=11, color="#1F2933", linespacing=1.35)
    for x1, x2 in [(2.72, 2.72), (7.62, 7.62)]:
        ax.add_patch(FancyArrowPatch((x1, 3.47), (x2, 3.28), arrowstyle="-|>", mutation_scale=14, lw=1.5, color="#52606D"))
    panel = FancyBboxPatch(
        (1.3, 0.92),
        7.9,
        0.92,
        boxstyle="round,pad=0.08,rounding_size=0.12",
        facecolor="#F4F5F7",
        edgecolor="#9AA5B1",
        linewidth=1.1,
    )
    ax.add_patch(panel)
    ax.text(5.25, 1.52, "Core = occupancy", ha="center", fontsize=16, fontweight="bold", color="#0072B2")
    ax.text(5.25, 1.15, "Hub or broker = topology; keystone = function", ha="center", fontsize=13, color="#D55E00")
    ax.text(
        0.4,
        0.56,
        "Core features were not generally more broker-like than non-core features; report estimator, density and node retention.",
        fontsize=11,
        color="#52606D",
    )
    save_figure(fig, "Graphical_Abstract")


def main() -> None:
    figure1()
    figure2()
    figure3()
    figure4()
    figure5()
    graphical_abstract()


if __name__ == "__main__":
    main()
