#!/usr/bin/env python
"""Scatter of core taxa in betweenness/eigenvector null-z space."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"


def main() -> None:
    df = pd.read_csv(OUT / "core_taxon_profile.csv")
    df = df.dropna(subset=["btw_null_z_spearman_clr", "eig_null_z_spearman_clr"])
    width, height = 820, 640
    left, top, right, bottom = 90, 60, 760, 560
    xmin, xmax = -3.2, 3.2
    ymin, ymax = -1.6, 1.4

    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default()

    def sx(x):
        return left + (x - xmin) / (xmax - xmin) * (right - left)

    def sy(y):
        return bottom - (y - ymin) / (ymax - ymin) * (bottom - top)

    # axes
    draw.line([left, sy(0), right, sy(0)], fill=(120, 120, 120), width=1)
    draw.line([sx(0), top, sx(0), bottom], fill=(120, 120, 120), width=1)
    draw.text((sx(0) + 6, top + 4), "eigenvector null z > 0", fill=(80, 80, 80), font=font)
    draw.text((right - 150, sy(0) + 6), "betweenness null z > 0", fill=(80, 80, 80), font=font)
    draw.text((sx(-2.8), sy(1.2)), "clique / embedded", fill=(80, 80, 80), font=font)
    draw.text((sx(0.8), sy(1.2)), "broker-like", fill=(80, 80, 80), font=font)
    draw.text((sx(0.8), sy(-1.4)), "betweenness-only", fill=(80, 80, 80), font=font)
    draw.text((sx(-2.8), sy(-1.4)), "peripheral", fill=(80, 80, 80), font=font)

    for _, row in df.iterrows():
        x = float(row["btw_null_z_spearman_clr"])
        y = float(row["eig_null_z_spearman_clr"])
        core = float(row["min_crop_core_fraction"])
        r = int(255 * (1 - min(1.0, core)))
        color = (255, r, r)
        px, py = sx(x), sy(y)
        draw.ellipse([px - 5, py - 5, px + 5, py + 5], fill=color, outline=(80, 80, 80))

    labels = [
        "g__Sphingomonas",
        "g__Gemmatimonas",
        "g__Nitrospira",
        "g__Ellin6067",
        "g__Massilia",
        "g__Bacillus",
        "g__RB41",
        "g__Haliangium",
        "g__Bryobacter",
        "g__Pseudarthrobacter",
    ]
    for name in labels:
        row = df[df["feature"] == name]
        if row.empty:
            continue
        x = float(row.iloc[0]["btw_null_z_spearman_clr"])
        y = float(row.iloc[0]["eig_null_z_spearman_clr"])
        px, py = sx(x), sy(y)
        draw.text((px + 7, py - 12), name.replace("g__", ""), fill=(20, 20, 20), font=font)

    draw.text((20, 20), "Core taxa in betweenness / eigenvector null-z space (CLR)", fill="black", font=font)
    draw.text((20, 36), "Color intensity = cross-study core score; gray lines = zero", fill=(80, 80, 80), font=font)
    draw.text((sx(-3.1), bottom + 14), "betweenness null z", fill="black", font=font)
    draw.text((20, top - 2), "eigen null z", fill="black", font=font)
    out = OUT / "fig_core_role_space.png"
    img.save(out, dpi=(300, 300))
    print(out)


if __name__ == "__main__":
    main()
