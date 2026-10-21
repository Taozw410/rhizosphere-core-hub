#!/usr/bin/env python
"""Export the revised Paper 3 figures as 300-dpi TIFF files."""

from __future__ import annotations

from pathlib import Path

from PIL import Image


ROOT = Path(r"D:\CodexWork\mic-re") / "论文3-core_hub"
OUT = ROOT / "分析输出"
DEST = ROOT / "投稿" / "04_Figures"

MAP = {
    "Fig1.tif": "fig_core_prevalence.png",
    "Fig2.tif": "fig_core_hub_estimator_heatmap.png",
    "Fig3.tif": "fig_null_lcc_sensitivity.png",
    "Fig4.tif": "fig_core_noncore_null_means.png",
    "Fig5.tif": "fig_core_module_metrics.png",
    "Fig6.tif": "fig_stable_broker_core.png",
    "FigS1.tif": "fig_core_role_space.png",
}


def main() -> None:
    DEST.mkdir(parents=True, exist_ok=True)
    for target, source in MAP.items():
        with Image.open(OUT / source) as image:
            image.convert("RGB").save(
                DEST / target,
                format="TIFF",
                compression="tiff_lzw",
                dpi=(300, 300),
            )
        print(DEST / target)


if __name__ == "__main__":
    main()
