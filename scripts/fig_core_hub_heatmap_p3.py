#!/usr/bin/env python
"""Fig. 2: raw and prevalence/abundance-adjusted core-hub associations."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"

ORDER = ["sparcc", "spearman_clr", "mb_adj", "glasso_wi"]
EST_LABEL = {
    "sparcc": "SparCC",
    "spearman_clr": "CLR-Spearman",
    "mb_adj": "MB",
    "glasso_wi": "GLasso",
}
SETTING_LABEL = {
    "g3000": "Depth ≥3,000",
    "l010": "λ ratio 0.1",
    "main": "Primary",
    "norare": "No rare filter",
    "s015": "Prevalence 15%",
    "s040": "Prevalence 40%",
}


def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype("C:/Windows/Fonts/arial.ttf", size=size)


def color(value: float) -> tuple[int, int, int]:
    v = max(-0.65, min(0.65, value)) / 0.65
    if v >= 0:
        return (255, int(255 * (1 - 0.72 * v)), int(255 * (1 - 0.72 * v)))
    x = -v
    return (int(255 * (1 - 0.72 * x)), int(255 * (1 - 0.72 * x)), 255)


def draw_cell(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    value: float,
    p: float,
    include_star: bool,
) -> None:
    draw.rounded_rectangle(box, radius=4, fill=color(value), outline=(245, 245, 245))
    label = f"{value:.3f}" + ("*" if include_star and p < 0.05 else "")
    f = font(18)
    bbox = draw.textbbox((0, 0), label, font=f)
    x = box[0] + (box[2] - box[0] - (bbox[2] - bbox[0])) / 2
    y = box[1] + (box[3] - box[1] - (bbox[3] - bbox[1])) / 2 - 2
    draw.text((x, y), label, fill="black", font=f)


def main() -> None:
    rho = pd.read_csv(OUT / "core_hub_net_settings_pivot.csv", index_col=0)
    pvals = pd.read_csv(OUT / "core_hub_net_settings.csv")
    p_map = {(r.estimator, r.setting): r.p for r in pvals.itertuples()}
    partial = pd.read_csv(OUT / "partial_core_hub_freedman_lane.csv")
    partial = partial.set_index(["estimator", "metric"])

    settings = [c for c in rho.columns if c in SETTING_LABEL]
    rho = rho.reindex(ORDER)

    width, height = 1600, 960
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)

    draw.text(
        (55, 28),
        "Core-hub coupling by estimator and analysis setting",
        fill="black",
        font=font(27),
    )
    draw.text(
        (55, 65),
        "A  Descriptive raw association | numbers are Spearman's rank correlation (rho)",
        fill="black",
        font=font(18),
    )

    left_a, top_a = 220, 130
    cell_w, cell_h = 205, 76
    for j, setting in enumerate(settings):
        draw.text(
            (left_a + j * cell_w + 10, top_a - 35),
            SETTING_LABEL[setting],
            fill="black",
            font=font(17),
        )
    for i, estimator in enumerate(ORDER):
        y = top_a + i * cell_h
        draw.text(
            (45, y + 24),
            EST_LABEL[estimator],
            fill="black",
            font=font(19),
        )
        for j, setting in enumerate(settings):
            x = left_a + j * cell_w
            draw_cell(
                draw,
                (x, y, x + cell_w - 8, y + cell_h - 7),
                float(rho.loc[estimator, setting]),
                p_map.get((estimator, setting), 1.0),
                False,
            )

    draw.text(
        (55, 480),
        "B  Rank-residual partial association controlling prevalence and relative abundance",
        fill="black",
        font=font(20),
    )
    left_b, top_b = 220, 560
    cell_w_b = 410
    metrics = [("degree", "Degree"), ("eigenvector", "Eigenvector")]
    for j, (_, label) in enumerate(metrics):
        draw.text(
            (left_b + j * cell_w_b + 145, top_b - 32),
            label,
            fill="black",
            font=font(18),
        )
    for i, estimator in enumerate(ORDER):
        y = top_b + i * cell_h
        label = EST_LABEL[estimator]
        draw.text((45, y + 24), label, fill="black", font=font(19))
        for j, (metric, _) in enumerate(metrics):
            x = left_b + j * cell_w_b
            row = partial.loc[(label, metric)]
            draw_cell(
                draw,
                (x, y, x + cell_w_b - 10, y + cell_h - 7),
                float(row["partial_rho"]),
                float(row["p_freedman_lane"]),
                True,
            )

    draw.text(
        (55, height - 45),
        "SparCC and CLR-Spearman estimate co-variation; MB and GLasso estimate conditional dependence.",
        fill=(55, 55, 55),
        font=font(16),
    )
    out = OUT / "fig_core_hub_estimator_heatmap.png"
    img.save(out, dpi=(300, 300))
    print(out)


if __name__ == "__main__":
    main()
