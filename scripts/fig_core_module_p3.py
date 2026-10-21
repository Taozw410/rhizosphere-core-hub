#!/usr/bin/env python
"""Heatmap of core-module metrics by estimator."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"


def color(value: float) -> tuple[int, int, int]:
    v = max(-0.6, min(0.6, value)) / 0.6
    if v >= 0:
        return (255, int(255 * (1 - v)), int(255 * (1 - v)))
    return (int(255 * (1 + v)), int(255 * (1 + v)), 255)


def main() -> None:
    df = pd.read_csv(OUT / "core_module_metrics.csv").set_index("estimator")
    cols = [
        "rho_core_zi",
        "rho_core_pi",
        "rho_core_module_density",
        "rho_core_module_absr",
        "rho_core_zi_nonhub",
    ]
    labels = ["core-Zi", "core-Pi", "core-module density", "core-module |r|", "core-Zi (non-hub)"]
    order = ["sparcc", "spearman_clr", "mb_adj", "glasso_wi"]
    df = df.reindex(order)

    cell_w, cell_h = 150, 54
    left, top = 160, 100
    width = left + cell_w * len(cols) + 30
    height = top + cell_h * len(df) + 60
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default()

    draw.text((20, 18), "Core status and module structure (Spearman rho)", fill="black", font=font)
    draw.text((20, 36), "Zi: within-module degree; Pi: participation; non-hub: global degree z < 0", fill="black", font=font)

    for j, label in enumerate(labels):
        draw.text((left + j * cell_w + 8, top - 24), label, fill="black", font=font)

    for i, estimator in enumerate(df.index):
        y = top + i * cell_h
        draw.text((20, y + 20), estimator, fill="black", font=font)
        for j, col in enumerate(cols):
            value = df.loc[estimator, col]
            x = left + j * cell_w
            if pd.isna(value):
                draw.rectangle([x, y, x + cell_w - 2, y + cell_h - 2], fill=(235, 235, 235))
                draw.text((x + 35, y + 20), "NA", fill="black", font=font)
            else:
                draw.rectangle([x, y, x + cell_w - 2, y + cell_h - 2], fill=color(float(value)))
                draw.text((x + 40, y + 20), f"{float(value):.2f}", fill="black", font=font)

    out = OUT / "fig_core_module_metrics.png"
    img.save(out, dpi=(300, 300))
    print(out)


if __name__ == "__main__":
    main()
