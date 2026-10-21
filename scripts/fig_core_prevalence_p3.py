#!/usr/bin/env python
"""Figure 1: crop-specific core fractions for top core features."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"


def main() -> None:
    df = pd.read_csv(OUT / "core_prevalence.csv")
    df = df[df["feature"] != "unassigned"]
    df = df.sort_values("min_crop_core_fraction", ascending=False).head(12)
    df = df.iloc[::-1].reset_index(drop=True)

    width, height = 900, 520
    left, top, right, bottom = 260, 70, 820, 460
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default()
    draw.text((20, 18), "Crop-specific core fractions (top 12 resolved features)", fill="black", font=font)
    draw.text((20, 36), "green = maize; blue = rice; orange = wheat; black = minimum", fill=(80, 80, 80), font=font)

    for tick in [0, 0.2, 0.4, 0.6, 0.8, 1.0]:
        x = left + tick * (right - left)
        draw.line([x, top, x, bottom], fill=(230, 230, 230))
        draw.text((x - 8, bottom + 8), f"{tick:.1f}", fill=(80, 80, 80), font=font)

    colors = {"maize": (60, 150, 90), "rice": (60, 100, 200), "wheat": (230, 140, 50)}
    n = len(df)
    step = (bottom - top) / max(1, n)
    for i, row in df.iterrows():
        y = top + (n - 1 - i) * step + step / 2
        draw.text((10, y - 6), row["feature"].replace("g__", "").replace("f__", ""), fill="black", font=font)
        for crop in ["maize", "rice", "wheat"]:
            val = float(row[f"core_fraction_{crop}"])
            x = left + val * (right - left)
            draw.ellipse([x - 4, y - 4, x + 4, y + 4], fill=colors[crop])
        xmin = left + float(row["min_crop_core_fraction"]) * (right - left)
        draw.rectangle([xmin - 4, y - 4, xmin + 4, y + 4], fill=(20, 20, 20))

    out = OUT / "fig_core_prevalence.png"
    img.save(out, dpi=(300, 300))
    print(out)


if __name__ == "__main__":
    main()
