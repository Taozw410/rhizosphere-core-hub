#!/usr/bin/env python
"""Fig. 4: core versus non-core null-z means with bootstrap intervals."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"

ESTIMATORS = ["sparcc", "spearman_clr", "mb_adj", "glasso_wi"]
LABEL = {
    "sparcc": "SparCC",
    "spearman_clr": "CLR-Spearman",
    "mb_adj": "MB",
    "glasso_wi": "GLasso",
}
METRICS = [
    ("btw_null_z", "A  Betweenness null z"),
    ("eig_null_z", "B  Eigenvector null z"),
]


def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype("C:/Windows/Fonts/arial.ttf", size=size)


def main() -> None:
    df = pd.read_csv(OUT / "core_null_group_summary.csv")
    width, height = 1500, 760
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)

    draw.text(
        (40, 24),
        "Core and non-core centrality relative to degree-preserving nulls",
        fill="black",
        font=font(27),
    )

    for panel, (metric, title) in enumerate(METRICS):
        x0 = 105 + panel * 720
        y0 = 120
        plot_w, plot_h = 565, 500
        draw.text((x0, y0 - 50), title, fill="black", font=font(21))
        vals = df[df["metric"] == metric]
        all_vals = list(vals["ci_low"].dropna()) + list(vals["ci_high"].dropna())
        vmin = min(0.0, min(all_vals))
        vmax = max(0.0, max(all_vals))
        span = vmax - vmin if vmax > vmin else 1.0

        def ypos(value: float) -> float:
            return y0 + plot_h - (value - vmin) / span * plot_h

        for tick in [vmin + i * span / 5 for i in range(6)]:
            y = ypos(tick)
            draw.line([x0, y, x0 + plot_w, y], fill=(235, 235, 235))
            draw.text((x0 - 58, y - 9), f"{tick:.1f}", fill=(70, 70, 70), font=font(14))

        zero_y = ypos(0)
        draw.line([x0, zero_y, x0 + plot_w, zero_y], fill=(80, 80, 80), width=2)
        draw.line([x0, y0 + plot_h, x0 + plot_w, y0 + plot_h], fill=(80, 80, 80))

        group_offset = [-24, 24]
        for i, estimator in enumerate(ESTIMATORS):
            cx = x0 + 80 + i * 135
            sub = vals[vals["estimator"] == estimator]
            for j, group in enumerate(["core", "noncore"]):
                row = sub[sub["group"] == group]
                if row.empty:
                    continue
                row = row.iloc[0]
                x = cx + group_offset[j]
                color = (210, 55, 55) if group == "core" else (65, 105, 200)
                mean = float(row["mean"])
                low = float(row["ci_low"])
                high = float(row["ci_high"])
                top = min(ypos(mean), ypos(0))
                bottom = max(ypos(mean), ypos(0))
                draw.rectangle([x - 15, top, x + 15, bottom], fill=color)
                draw.line([x, ypos(low), x, ypos(high)], fill=(35, 35, 35), width=2)
                draw.line([x - 5, ypos(low), x + 5, ypos(low)], fill=(35, 35, 35), width=2)
                draw.line([x - 5, ypos(high), x + 5, ypos(high)], fill=(35, 35, 35), width=2)
            draw.text(
                (cx - 42, y0 + plot_h + 15),
                LABEL[estimator],
                fill="black",
                font=font(14),
            )

    draw.text(
        (40, height - 38),
        "Red, core features (core score >=0.40); blue, non-core features. Bars, means; whiskers, 95% percentile bootstrap intervals.",
        fill=(55, 55, 55),
        font=font(16),
    )
    out = OUT / "fig_core_noncore_null_means.png"
    img.save(out, dpi=(300, 300))
    print(out)


if __name__ == "__main__":
    main()
