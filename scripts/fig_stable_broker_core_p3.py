#!/usr/bin/env python
"""Scatter of stable-broker score versus core score."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"


def main() -> None:
    df = pd.read_csv(OUT / "stable_broker_taxa.csv")
    df = df.dropna(subset=["stable_broker_score", "min_crop_core_fraction"])
    width, height = 1400, 900
    left, top, right, bottom = 130, 95, 1260, 760
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 17)
    small = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14)
    title = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 25)

    def sx(x):
        return left + x * (right - left)

    def sy(y):
        return bottom - y * (bottom - top)

    for tick in [0, 0.2, 0.4, 0.6, 0.8, 1.0]:
        draw.line([sx(tick), top, sx(tick), bottom], fill=(235, 235, 235))
        draw.line([left, sy(tick), right, sy(tick)], fill=(235, 235, 235))
        draw.text((sx(tick) - 12, bottom + 10), f"{tick:.1f}", fill=(80, 80, 80), font=small)
        draw.text((left - 55, sy(tick) - 8), f"{tick:.1f}", fill=(80, 80, 80), font=small)

    for _, r in df.iterrows():
        x = float(r["min_crop_core_fraction"])
        y = float(r["stable_broker_score"])
        if bool(r["strict_stable_broker"]):
            color, radius = (170, 0, 0), 8
        elif bool(r["candidate_stable_broker"]):
            color, radius = (225, 70, 55), 7
        elif x >= 0.40:
            color, radius = (45, 95, 190), 4
        else:
            color, radius = (175, 175, 175), 3
        draw.ellipse([sx(x) - radius, sy(y) - radius, sx(x) + radius, sy(y) + radius], fill=color)

    labels = list(
        df[df["candidate_stable_broker"]]
        .sort_values("stable_broker_score", ascending=False)
        .head(4)["feature"]
    )
    label_positions = {
        "g__Kutzneria": (0.12, 0.91),
        "g__Flavisolibacter sp.": (0.23, 0.86),
        "g__Sinorhizobium sp. RAC02": (0.17, 0.73),
        "g__Actinosynnema pretiosum": (0.30, 0.68),
    }
    for idx, name in enumerate(labels):
        r = df[df["feature"] == name].iloc[0]
        x = float(r["min_crop_core_fraction"])
        y = float(r["stable_broker_score"])
        px, py = sx(x), sy(y)
        label_x, label_y = label_positions.get(name, (x + 0.08, y + 0.02))
        tx, ty = sx(label_x), sy(label_y)
        draw.line([px, py, tx, ty + 12], fill=(110, 110, 110))
        text = name.replace("g__", "")
        draw.text((tx, ty), text, fill=(20, 20, 20), font=small)

    draw.text((35, 24), "Stable broker score versus cross-study core score", fill="black", font=title)
    draw.text(
        (35, 58),
        "Dark red, strict broker; red, candidate broker; blue, core (score >=0.40); grey, other feature",
        fill=(70, 70, 70),
        font=small,
    )
    draw.text(
        (sx(0.3), bottom + 40),
        "Cross-study core score (minimum crop-level core fraction)",
        fill="black",
        font=font,
    )
    draw.text((35, top - 5), "Stable broker score", fill="black", font=font)
    out = OUT / "fig_stable_broker_core.png"
    img.save(out, dpi=(300, 300))
    print(out)


if __name__ == "__main__":
    main()
