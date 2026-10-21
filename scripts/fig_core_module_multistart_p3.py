#!/usr/bin/env python
"""Fig. 5: continuous core-module associations after multi-start Louvain."""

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
METRICS = [
    ("within-module degree z-score", "Zi"),
    ("participation coefficient", "Pi"),
    ("within-module edge density", "Density"),
    ("mean absolute within-module correlation", "Mean |r|"),
]


def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype("C:/Windows/Fonts/arial.ttf", size=size)


def color(value: float) -> tuple[int, int, int]:
    v = max(-0.35, min(0.35, value)) / 0.35
    if v >= 0:
        return (255, int(255 * (1 - 0.72 * v)), int(255 * (1 - 0.72 * v)))
    x = -v
    return (int(255 * (1 - 0.72 * x)), int(255 * (1 - 0.72 * x)), 255)


def main() -> None:
    metrics = pd.read_csv(OUT / "core_module_metrics_multistart.csv")
    table = metrics.pivot(
        index="estimator", columns="metric", values="rho_module_size_adjusted"
    )
    raw = metrics.pivot(index="estimator", columns="metric", values="rho_raw")
    table = table.reindex(index=ORDER)
    raw = raw.reindex(index=ORDER)

    width, height = 1600, 780
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)

    draw.text(
        (50, 28),
        "Core score and continuous module-position metrics",
        fill="black",
        font=font(27),
    )
    draw.text(
        (50, 65),
        "Cell text: raw ρ / ρ adjusted for prevalence, abundance and module size",
        fill="black",
        font=font(18),
    )

    left, top = 220, 150
    cell_w, cell_h = 320, 112
    for j, (_, short) in enumerate(METRICS):
        draw.text(
            (left + j * cell_w + 95, top - 38),
            short,
            fill="black",
            font=font(20),
        )
    for i, estimator in enumerate(ORDER):
        y = top + i * cell_h
        draw.text((40, y + 40), EST_LABEL[estimator], fill="black", font=font(20))
        for j, (metric, _) in enumerate(METRICS):
            x = left + j * cell_w
            adj = table.loc[estimator, metric]
            raw_value = raw.loc[estimator, metric]
            draw.rounded_rectangle(
                (x, y, x + cell_w - 10, y + cell_h - 10),
                radius=5,
                fill=(235, 235, 235) if pd.isna(adj) else color(float(adj)),
                outline=(245, 245, 245),
            )
            if pd.isna(raw_value):
                label = "NA"
            else:
                label = f"{raw_value:.3f} / {adj:.3f}"
            f = font(20)
            bbox = draw.textbbox((0, 0), label, font=f)
            tx = x + (cell_w - 10 - (bbox[2] - bbox[0])) / 2
            ty = y + (cell_h - 10 - (bbox[3] - bbox[1])) / 2 - 4
            draw.text((tx, ty), label, fill="black", font=f)

    draw.text(
        (50, height - 64),
        "Louvain: 20 seeded starts, resolution = 1, maximum-modularity partition retained; unsigned association modules.",
        fill=(55, 55, 55),
        font=font(16),
    )
    draw.text(
        (50, height - 40),
        "These are continuous associations, not Zi/Pi role classifications.",
        fill=(55, 55, 55),
        font=font(16),
    )
    out = OUT / "fig_core_module_metrics_multistart.png"
    img.save(out, dpi=(300, 300))
    print(out)


if __name__ == "__main__":
    main()
