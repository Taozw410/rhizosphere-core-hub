#!/usr/bin/env python
"""Within-study split-half reproducibility of centrality ranks."""

from __future__ import annotations

from collections import deque
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"
MATRIX = Path(r"D:\CodexWork\mic-re\out_analysis\feature_matrix.csv")

META = [
    "project", "base", "crop", "sample", "all_reads", "bacteria_reads",
    "organelle_reads", "genus_reads", "family_reads", "unassigned_reads", "n_asv",
]


def lcc(adj: np.ndarray) -> np.ndarray:
    n = adj.shape[0]
    seen = np.zeros(n, dtype=bool)
    best = []
    for start in range(n):
        if seen[start]:
            continue
        q = deque([start])
        seen[start] = True
        comp = []
        while q:
            v = q.popleft()
            comp.append(v)
            for w in np.where(adj[v])[0]:
                if not seen[w]:
                    seen[w] = True
                    q.append(w)
        if len(comp) > len(best):
            best = comp
    return np.array(best, dtype=int)


def degree_centrality(adj: np.ndarray) -> np.ndarray:
    return adj.sum(axis=1)


def eigen_centrality(adj: np.ndarray) -> np.ndarray:
    vals, vecs = np.linalg.eigh(adj.astype(float))
    v = np.abs(vecs[:, np.argmax(vals)])
    return v / v.sum() if v.sum() > 0 else v


def betweenness(adj: np.ndarray) -> np.ndarray:
    n = adj.shape[0]
    bc = np.zeros(n)
    for s in range(n):
        stack = []
        preds = [[] for _ in range(n)]
        sigma = np.zeros(n)
        sigma[s] = 1
        dist = np.full(n, -1)
        dist[s] = 0
        q = deque([s])
        while q:
            v = q.popleft()
            stack.append(v)
            for w in np.where(adj[v])[0]:
                if dist[w] < 0:
                    dist[w] = dist[v] + 1
                    q.append(w)
                if dist[w] == dist[v] + 1:
                    sigma[w] += sigma[v]
                    preds[w].append(v)
        delta = np.zeros(n)
        while stack:
            w = stack.pop()
            for v in preds[w]:
                if sigma[w] > 0:
                    delta[v] += (1 + delta[w]) * sigma[v] / sigma[w]
            if w != s:
                bc[w] += delta[w]
    return bc / 2


def network_for_half(counts: pd.DataFrame) -> tuple[list[str], np.ndarray]:
    prev = (counts > 0).mean(axis=0)
    keep = prev[prev >= 0.50].index
    if len(keep) < 10:
        return [], np.zeros((0, 0))
    x = counts[keep].to_numpy(dtype=float)
    clr = np.log(x + 0.5)
    clr = clr - clr.mean(axis=1, keepdims=True)
    ranks = pd.DataFrame(clr).rank(axis=0).to_numpy()
    corr = np.corrcoef(ranks, rowvar=False)
    np.fill_diagonal(corr, np.nan)
    a = np.abs(corr)
    finite = a[np.isfinite(a)]
    if finite.size == 0:
        return [], np.zeros((0, 0))
    thr = np.quantile(finite, 0.90)
    adj = (a >= thr)
    adj[np.isnan(adj)] = False
    np.fill_diagonal(adj, False)
    nodes = lcc(adj)
    return list(keep[nodes]), adj[np.ix_(nodes, nodes)]


def top_jaccard(a: np.ndarray, b: np.ndarray, frac: float = 0.20) -> float:
    na = max(1, int(np.ceil(len(a) * frac)))
    nb = max(1, int(np.ceil(len(b) * frac)))
    sa = set(np.argsort(a)[-na:])
    sb = set(np.argsort(b)[-nb:])
    return len(sa & sb) / len(sa | sb) if sa | sb else np.nan


def spearman(a: np.ndarray, b: np.ndarray) -> float:
    ra = pd.Series(a).rank().to_numpy()
    rb = pd.Series(b).rank().to_numpy()
    return float(np.corrcoef(ra, rb)[0, 1])


def main() -> None:
    df = pd.read_csv(MATRIX)
    features = [c for c in df.columns if c not in META]
    rng = np.random.default_rng(20261020)
    rows = []
    for project, sub in df.groupby("project"):
        if len(sub) < 8:
            continue
        idx = rng.permutation(len(sub))
        half = len(idx) // 2
        a = sub.iloc[idx[:half]]
        b = sub.iloc[idx[half:]]
        nodes_a, adj_a = network_for_half(a[features].fillna(0))
        nodes_b, adj_b = network_for_half(b[features].fillna(0))
        common = sorted(set(nodes_a) & set(nodes_b))
        if len(common) < 10:
            continue
        ia = [nodes_a.index(x) for x in common]
        ib = [nodes_b.index(x) for x in common]
        adj_a = adj_a[np.ix_(ia, ia)]
        adj_b = adj_b[np.ix_(ib, ib)]
        metrics = {
            "degree": (degree_centrality, adj_a, adj_b),
            "eigen": (eigen_centrality, adj_a, adj_b),
            "between": (betweenness, adj_a, adj_b),
        }
        row = {"project": project, "crop": sub["crop"].iloc[0], "n_samples": len(sub), "n_features": len(common)}
        for name, (func, aa, bb) in metrics.items():
            va = func(aa)
            vb = func(bb)
            rho = spearman(va, vb) if len(set(va)) > 1 and len(set(vb)) > 1 else np.nan
            row[f"{name}_rho"] = rho
            row[f"{name}_top20_jaccard"] = top_jaccard(va, vb)
        rows.append(row)
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "within_study_split_half.csv", index=False, encoding="utf-8-sig")
    summary = out[["degree_rho", "eigen_rho", "between_rho", "degree_top20_jaccard", "eigen_top20_jaccard", "between_top20_jaccard"]].agg(["count", "mean", "median", "std"])
    summary.to_csv(OUT / "within_study_split_half_summary.csv", encoding="utf-8-sig")
    print(out.to_string(index=False))
    print(summary.to_string())


if __name__ == "__main__":
    main()
