#!/usr/bin/env python
"""Fig. 3: descriptive null-z associations across settings."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"
SETTINGS = ["g3000", "l010", "main", "norare", "s015", "s040"]
SETTING_LABEL = {
    "g3000": "Depth ≥3,000",
    "l010": "λ ratio 0.1",
    "main": "Primary",
    "norare": "No rare filter",
    "s015": "Prevalence 15%",
    "s040": "Prevalence 40%",
}
ESTIMATORS = ["sparcc", "spearman_clr", "mb_adj", "glasso_wi"]
EST_LABEL = {
    "sparcc": "SparCC",
    "spearman_clr": "CLR-Spearman",
    "mb_adj": "MB",
    "glasso_wi": "GLasso",
}


def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype("C:/Windows/Fonts/arial.ttf", size=size)


def color(value: float, vmax: float = 0.5) -> tuple[int, int, int]:
    v = max(-vmax, min(vmax, value)) / vmax
    if v >= 0:
        return (255, int(255 * (1 - 0.72 * v)), int(255 * (1 - 0.72 * v)))
    x = -v
    return (int(255 * (1 - 0.72 * x)), int(255 * (1 - 0.72 * x)), 255)


def panel(draw, df, value_col, title, origin, color_vmax=0.5) -> None:
    x0, y0 = origin
    cell_w, cell_h = 185, 78
    draw.text((x0, y0), title, fill="black", font=font(23))
    top = y0 + 70
    for j, setting in enumerate(SETTINGS):
        draw.text(
            (x0 + 190 + j * cell_w + 12, top - 30),
            SETTING_LABEL[setting],
            fill="black",
            font=font(15),
        )
    for i, estimator in enumerate(ESTIMATORS):
        y = top + i * cell_h
        draw.text((x0, y + 26), EST_LABEL[estimator], fill="black", font=font(18))
        for j, setting in enumerate(SETTINGS):
            row = df[(df["setting"] == setting) & (df["estimator"] == estimator)]
            x = x0 + 190 + j * cell_w
            if row.empty:
                value = float("nan")
            else:
                value = float(row.iloc[0][value_col])
            fill = (235, 235, 235) if pd.isna(value) else color(value, color_vmax)
            draw.rounded_rectangle(
                (x, y, x + cell_w - 8, y + cell_h - 8),
                radius=4,
                fill=fill,
                outline=(245, 245, 245),
            )
            label = "NA" if pd.isna(value) else f"{value:.3f}"
            f = font(18)
            bbox = draw.textbbox((0, 0), label, font=f)
            draw.text(
                (
                    x + (cell_w - 8 - (bbox[2] - bbox[0])) / 2,
                    y + (cell_h - 8 - (bbox[3] - bbox[1])) / 2 - 2,
                ),
                label,
                fill="black",
                font=f,
            )


def main() -> None:
    df = pd.read_csv(OUT / "core_hub_null_lcc_settings.csv")
    width, height = 1600, 1080
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    draw.text(
        (40, 25),
        "Core score and degree-preserving null centrality",
        fill="black",
        font=font(28),
    )
    panel(
        draw,
        df,
        "rho_core_btw_null",
        "A  Betweenness null z",
        (35, 80),
        color_vmax=0.5,
    )
    panel(
        draw,
        df,
        "rho_core_eig_null",
        "B  Eigenvector null z",
        (35, 555),
        color_vmax=0.45,
    )
    draw.text(
        (40, height - 42),
        "Descriptive raw Spearman rho. Confounder-adjusted partial correlations and p values are in Table S18.",
        fill=(55, 55, 55),
        font=font(16),
    )
    out = OUT / "fig_null_lcc_sensitivity.png"
    img.save(out, dpi=(300, 300))
    print(out)


if __name__ == "__main__":
    main()
