#!/usr/bin/env python
"""Build the 45-project core-hub covariate table."""

from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
DATA = ROOT / "数据"


SYSTEM = {
    "PRJNA662201": ("field", "field experiments ... five growth stages", "high"),
    "PRJNA608090": ("pot/greenhouse", "different distances from maize root treated with ammonium and nitrate (rhizobox/pot inferred)", "low"),
    "PRJNA753114": ("greenhouse", "This greenhouse study included 12 different maize genotypes", "high"),
    "PRJNA967263": ("field", "sloping maize farmland ... field in-situ monitoring", "high"),
    "PRJNA771712": ("field", "field experiments under low N and high N", "high"),
    "PRJNA771711": ("field", "field experiments under low N and high N", "high"),
    "PRJEB21590": ("field", "we conducted a field study of 27 maize lines", "high"),
    "PRJEB21600": ("field", "we conducted a field study of 27 maize lines", "high"),
    "PRJNA816337": ("pot/greenhouse", "Pot experiment: maize seeds inoculated with Sphingomonas sp. Hbc-6 under drought stress", "high"),
    "PRJNA401395": ("field", "effect of transgenic maize on rhizosphere communities (field trial inferred)", "low"),
    "PRJNA1479906": ("pot/greenhouse", "salt-stressed maize inoculated with Bacillus strains (controlled trial inferred)", "medium"),
    "PRJNA593708": ("pot/greenhouse", "X-ray micro-CT scan on rhizosphere bacteria of maize plants; potted plants", "high"),
    "PRJNA781096": ("field", "maize rhizosphere bacteria community in field grown under different N level", "high"),
    "PRJNA874674": ("field", "rhizosphere-rhizoplane-endosphere sampling (field inferred)", "low"),
    "PRJNA633917": ("growth chamber", "elevated CO2 grown in four kinds of soil (controlled CO2 facility)", "medium"),
    "PRJNA1157226": ("pot/greenhouse", "aluminium-tolerant growth promoters colonised into rice rhizosphere (inoculation trial)", "medium"),
    "PRJNA1146338": ("pot/greenhouse", "saline-alkali stress on tolerant and sensitive rice (controlled trial inferred)", "medium"),
    "PRJNA509515": ("pot/greenhouse", "water-saving patterns investigated by simulation experiment", "high"),
    "PRJNA1476760": ("field", "field experimental units in East and North Uruguay", "high"),
    "PRJNA554261": ("pot/greenhouse", "rice seedling trial with Rhodopseudomonas applications", "medium"),
    "PRJNA1261944": ("pot/greenhouse", "arsenic particle stress on rice rhizosphere (controlled trial inferred)", "medium"),
    "PRJNA715843": ("pot/greenhouse", "Pseudomonas TCd-1 inoculation and Cd accumulation (pot trial inferred)", "medium"),
    "PRJDB20184": ("pot/greenhouse", "control soil, silicate fertiliser and Burkholderia treatment (pot trial inferred)", "medium"),
    "PRJNA858795": ("pot/greenhouse", "two Italian paddy soils with and without sulfate amendment (microcosm inferred)", "medium"),
    "PRJNA1282585": ("pot/greenhouse", "PGPB and GABA application trial (pot trial inferred)", "medium"),
    "PRJNA665860": ("field", "rice rhizosphere in three climate regions", "high"),
    "PRJNA611687": ("pot/greenhouse", "arsenic mobilisation in rice rhizosphere (controlled trial inferred)", "medium"),
    "PRJNA1101437": ("pot/greenhouse", "aluminium stress on tolerant and sensitive rice genotypes (controlled trial inferred)", "medium"),
    "PRJNA596848": ("field", "soil type, climate and variety across sites", "high"),
    "PRJEB45605": ("pot/greenhouse", "rice paddy pot experiment with four fertiliser treatments", "high"),
    "PRJNA454003": ("pot/greenhouse", "soil from Broadbalk sown with seeds; 4-week-old and flowering plants", "high"),
    "PRJNA601112": ("field", "wheat plants grown under field conditions", "high"),
    "PRJNA996548": ("mixed", "two field locations plus growth chamber experiments under drought", "high"),
    "PRJNA607209": ("field", "wheat field with a cadmium concentration gradient", "high"),
    "PRJEB6400": ("field", "experimental field study in the Southern Sonoran Desert", "high"),
    "PRJNA1136486": ("field", "biochar on the wheat rhizosphere (field trial inferred)", "low"),
    "PRJNA1189047": ("pot/greenhouse", "plants grown in soil and compared with field-grown plants", "high"),
    "PRJNA1301106": ("pot/greenhouse", "dibutyl phthalate stress on wheat (controlled trial inferred)", "medium"),
    "PRJNA1169405": ("pot/greenhouse", "sequential propagation of the wheat rhizosphere microbiome", "high"),
    "PRJNA548437": ("pot/greenhouse", "biochar and durum wheat (controlled trial inferred)", "medium"),
    "PRJNA661129": ("field", "bacterial communities in wheat field soils", "high"),
    "PRJNA1037063": ("field", "farming practices under field conditions", "high"),
    "PRJNA1334676": ("field", "wheat and couchgrass rhizosphere (field inferred)", "medium"),
    "PRJNA578725": ("pot/greenhouse", "multiple growth cycles and rhizosphere microbiome transplants", "high"),
    "PRJNA506457": ("pot/greenhouse", "nested replicated experiment with two soil types", "high"),
}

MEASURED = {
    "PRJNA662201": {
        "ph": "5.51",
        "ph_method": "soil pH, top 20 cm (method not stated in snippet)",
        "soc": "18.15",
        "soc_note": "organic matter 31.3 g/kg x 0.58",
        "tn": "1.99",
        "clay": "",
        "silt": "",
        "sand": "",
        "source": "Li et al. 2022 BMC Microbiol, soil chemical properties in top 20 cm",
        "confidence": "high",
    },
    "PRJNA454003": {
        "ph": "6.73",
        "ph_method": "water (10 g soil : 25 mL water); mean of four N treatments",
        "soc": "15.7",
        "soc_note": "mean organic C = %C - %IC across four treatments",
        "tn": "1.67",
        "clay": "",
        "silt": "",
        "sand": "",
        "source": "Table 2, four fertilisation regimes; project-level mean",
        "confidence": "high",
    },
    "PRJNA548437": {
        "ph": "5.17",
        "ph_method": "water, initial soil (T0)",
        "soc": "2.87",
        "soc_note": "TOC 2.87 mg/g in Table 1 (treated as g/kg)",
        "tn": "0.20",
        "clay": "",
        "silt": "",
        "sand": "",
        "source": "Table 1, initial soil T0",
        "confidence": "high",
    },
    "PRJNA554261": {
        "ph": "7.16",
        "ph_method": "water (soil : water = 1:5); mean of range",
        "soc": "",
        "soc_note": "",
        "tn": "",
        "clay": "",
        "silt": "",
        "sand": "",
        "source": "Results: soil pH varied from 6.99 to 7.32",
        "confidence": "high",
    },
    "PRJNA661129": {
        "ph": "6.12",
        "ph_method": "water; mean of range",
        "soc": "",
        "soc_note": "",
        "tn": "",
        "clay": "30",
        "silt": "54",
        "sand": "16",
        "source": "Results: pH 5.44-6.79; silty clay loam 30 +/- 9% clay, 54 +/- 8% silt, 16 +/- 4% sand",
        "confidence": "high",
    },
    "PRJNA607209": {
        "ph": "6.12",
        "ph_method": "water; mean of range 5.44-6.79 (same publication/field as PRJNA661129)",
        "soc": "",
        "soc_note": "",
        "tn": "",
        "clay": "30",
        "silt": "54",
        "sand": "16",
        "source": "PeerJ 10302, same field/publication as PRJNA661129 (link inferred from identical title and team)",
        "confidence": "medium",
    },
    "PRJNA1189047": {
        "ph": "",
        "ph_method": "",
        "soc": "9.86",
        "soc_note": "organic matter 17 g/kg x 0.58",
        "tn": "",
        "clay": "16.4",
        "silt": "17.3",
        "sand": "64.5",
        "source": "Field soil: 164 g/kg clay, 173 g/kg silt, 333 g/kg fine sand, 312 g/kg coarse sand, 17 g/kg organic matter",
        "confidence": "high",
    },
    "PRJNA1301106": {
        "ph": "7.93",
        "ph_method": "soil pH (method not stated in snippet)",
        "soc": "7.03",
        "soc_note": "organic matter 12.12 g/kg x 0.58",
        "tn": "0.87",
        "clay": "",
        "silt": "",
        "sand": "",
        "source": "Soil physicochemical properties reported in Methods",
        "confidence": "high",
    },
    "PRJNA858795": {
        "ph": "",
        "ph_method": "",
        "soc": "33.5",
        "soc_note": "two paddy soils with 2.0% and 4.7% organic carbon; mean",
        "tn": "",
        "clay": "",
        "silt": "",
        "sand": "",
        "source": "Abstract: two paddy soils (2.0% and 4.7% organic carbon)",
        "confidence": "high",
    },
}

COUNTRY_FIX = {
    "PRJNA967263": ("China:Yunnan, Songhuaba (Kunming)", "Songhuaba watershed, Kunming"),
    "PRJNA593708": ("Germany: Braunschweig", "Julius-Kuehn Institut, Braunschweig"),
    "PRJNA874674": ("China:Beijing", "China Agricultural University, Beijing"),
    "PRJNA607209": ("China:Jiangsu, Yangzhou", "Yangzhou University wheat field"),
    "PRJNA661129": ("China:Jiangsu, Yangzhou", "Yangzhou University wheat field"),
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def texture_class(sand: float | None, silt: float | None, clay: float | None) -> str:
    if sand is None or silt is None or clay is None:
        return ""
    if clay >= 40 and silt >= 40:
        return "silty clay"
    if clay >= 40:
        return "clay"
    if clay >= 35 and sand >= 45:
        return "sandy clay"
    if clay >= 27 and sand <= 20:
        return "silty clay loam"
    if clay >= 27 and sand >= 45:
        return "sandy clay loam"
    if clay >= 27:
        return "clay loam"
    if silt >= 80 and clay < 12:
        return "silt"
    if silt >= 50:
        return "silt loam"
    if sand >= 85 and clay < 10:
        return "sand"
    if sand >= 70 and clay < 15:
        return "loamy sand"
    if sand >= 50 and clay < 20:
        return "sandy loam"
    return "loam"


def fmt(value: str | None) -> str:
    if value is None or value == "":
        return ""
    try:
        return f"{float(value):.3f}".rstrip("0").rstrip(".")
    except ValueError:
        return value


def main() -> None:
    seed = read_csv(DATA / "projects_seed.csv")
    ena = {r["project"]: r for r in read_csv(DATA / "ena_project_metadata.csv")}
    soil = {r["project"]: r for r in read_csv(DATA / "soilgrids_project.csv")}
    pubs = {r["project"]: r for r in read_csv(DATA / "project_publications.csv")}

    rows = []
    for item in seed:
        project = item["project"]
        e = ena.get(project, {})
        s = soil.get(project, {})
        p = pubs.get(project, {})
        system, evidence, confidence = SYSTEM.get(project, ("unknown", "", "none"))
        system_group = (
            "field"
            if system == "field"
            else "controlled"
            if system in {"pot/greenhouse", "greenhouse", "growth chamber"}
            else system
        )

        sand = s.get("sand_0-5cm_mean", "")
        silt = s.get("silt_0-5cm_mean", "")
        clay = s.get("clay_0-5cm_mean", "")

        row = {
            "project": project,
            "crop": item["crop"],
            "centre": item["centre"],
            "country": e.get("country_top", ""),
            "site": e.get("location_top", ""),
            "lat": s.get("lat_mean", ""),
            "lon": s.get("lon_mean", ""),
            "n_coord_points": s.get("n_points", ""),
            "coord_source": s.get("coord_source", ""),
            "coord_confidence": s.get("coord_confidence", ""),
            "system_type": system,
            "system_group": system_group,
            "system_evidence": evidence,
            "system_confidence": confidence,
            "pmid": p.get("pmid", ""),
            "doi": p.get("doi", ""),
            "paper_title": p.get("title", ""),
            "paper_year": p.get("year", ""),
            "ph_soilgrids_0_5": fmt(s.get("phh2o_0-5cm_mean")),
            "soc_soilgrids_0_5_g_kg": fmt(s.get("soc_0-5cm_mean")),
            "clay_soilgrids_0_5_pct": fmt(clay),
            "silt_soilgrids_0_5_pct": fmt(silt),
            "sand_soilgrids_0_5_pct": fmt(sand),
            "texture_soilgrids": texture_class(
                float(sand) if sand else None,
                float(silt) if silt else None,
                float(clay) if clay else None,
            ),
            "n_soilgrids_0_5_pct": fmt(s.get("nitrogen_0-5cm_mean")),
            "cec_soilgrids_0_5_cmol_kg": fmt(s.get("cec_0-5cm_mean")),
            "ph_soilgrids_5_15": fmt(s.get("phh2o_5-15cm_mean")),
            "soc_soilgrids_5_15_g_kg": fmt(s.get("soc_5-15cm_mean")),
            "clay_soilgrids_5_15_pct": fmt(s.get("clay_5-15cm_mean")),
            "silt_soilgrids_5_15_pct": fmt(s.get("silt_5-15cm_mean")),
            "sand_soilgrids_5_15_pct": fmt(s.get("sand_5-15cm_mean")),
            "ph_measured": "",
            "ph_method": "",
            "soc_measured_g_kg": "",
            "tn_measured_g_kg": "",
            "clay_measured_pct": "",
            "silt_measured_pct": "",
            "sand_measured_pct": "",
            "texture_measured": "",
            "measured_source": "",
            "measured_confidence": "",
            "notes": "",
        }
        if project in COUNTRY_FIX and (
            not row["country"] or row["country"].lower().startswith("missing")
        ):
            row["country"], row["site"] = COUNTRY_FIX[project]
        measured = MEASURED.get(project)
        if measured:
            row["ph_measured"] = measured["ph"]
            row["ph_method"] = measured["ph_method"]
            row["soc_measured_g_kg"] = measured["soc"]
            row["tn_measured_g_kg"] = measured["tn"]
            row["clay_measured_pct"] = measured["clay"]
            row["silt_measured_pct"] = measured["silt"]
            row["sand_measured_pct"] = measured["sand"]
            row["texture_measured"] = texture_class(
                float(measured["sand"]) if measured["sand"] else None,
                float(measured["silt"]) if measured["silt"] else None,
                float(measured["clay"]) if measured["clay"] else None,
            )
            row["measured_source"] = measured["source"]
            row["measured_confidence"] = measured["confidence"]
            row["notes"] = measured["soc_note"]
        row["ph_best"] = row["ph_measured"] or row["ph_soilgrids_0_5"]
        row["ph_best_source"] = (
            "measured" if row["ph_measured"] else ("SoilGrids 0-5cm" if row["ph_soilgrids_0_5"] else "")
        )
        row["soc_best_g_kg"] = row["soc_measured_g_kg"] or row["soc_soilgrids_0_5_g_kg"]
        row["soc_best_source"] = (
            "measured" if row["soc_measured_g_kg"] else ("SoilGrids 0-5cm" if row["soc_soilgrids_0_5_g_kg"] else "")
        )
        row["texture_best"] = row["texture_measured"] or row["texture_soilgrids"]
        row["texture_best_source"] = (
            "measured" if row["texture_measured"] else ("SoilGrids 0-5cm" if row["texture_soilgrids"] else "")
        )
        gaps = []
        if not row["ph_best"]:
            gaps.append("pH_missing")
        if not row["soc_best_g_kg"]:
            gaps.append("SOC_missing")
        if not row["texture_best"]:
            gaps.append("texture_missing")
        if row["coord_confidence"] in {"medium", "low"} and "ENA" not in row["coord_source"]:
            gaps.append("coord_manual")
        if row["system_confidence"] == "low":
            gaps.append("system_low_confidence")
        row["gap_flags"] = ";".join(gaps)
        rows.append(row)

    fields = list(rows[0].keys())
    with (DATA / "45_project_covariates.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    lines = [
        "# 45 个项目核心-枢纽协变量表",
        "",
        "坐标来自 ENA 样本的 lat/lon；缺失时按 BioProject 描述或机构所在地补，置信度见 coord_confidence。",
        "土壤理化主口径为 SoilGrids 250 m 预测值（0–5 cm 与 5–15 cm），不是各论文实测值；",
        "实测值另列在 CSV 的 ph_measured、soc_measured_g_kg 等字段，未做插补。",
        "",
        "| project | crop | country | lat | lon | system | pH best | pH source | SOC best g/kg | SOC source | texture best |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        lines.append(
            f"| {row['project']} | {row['crop']} | {row['country'][:40]} | {row['lat']} | {row['lon']} | "
            f"{row['system_type']} | {row['ph_best']} | {row['ph_best_source']} | "
            f"{row['soc_best_g_kg']} | {row['soc_best_source']} | {row['texture_best']} |"
        )
    (DATA / "45_project_covariates.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"rows={len(rows)}")


if __name__ == "__main__":
    main()
