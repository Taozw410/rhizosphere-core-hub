#!/usr/bin/env python
"""Write the second-round reviewer change tracker."""

from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re") / "论文3-core_hub" / "稿件" / "_review_round2"

TEXT = r'''# 第二轮审稿修改条目表（2026-10-21）

| 审稿意见 | 本轮处理 | 正文/文件位置 | 状态 |
| --- | --- | --- | --- |
| core score 与中心性的计算层级不清 | 给出 core_i、degree z、feature 平均中心性和参与网络数的公式；明确未出现节点不记 0；补充 present-only/zero-imputed 敏感性 | Methods 5.2-5.3；Results 3.2；Table S18c | 已完成 |
| prevalence 与 abundance 混杂 | 在正式交互模型中加入 prevalence_z 和 abundance_z；新增 Freedman-Lane partial rho 和 prevalence×abundance 联合分层置换 | Methods 5.7；Results 3.2；Fig. 2B；Table S18a-b | 已完成 |
| 72 个网络与 27/28 个项目的关系不清 | 明确 33 个 study-pair cluster、72 个配对抽样、144 个单研究网络实例、28 个实际项目；推断单位为 project | Methods 5.4、5.7；Results 3.2 | 已完成 |
| 网络重复导致伪重复 | 增加 project + feature random intercept 模型；采用按作物的 project bootstrap 和 leave-one-project-out | Results 3.2；Methods 5.7；Tables S19-S20 | 已完成 |
| 估计器目标不同，不能解释为“真假生态角色” | 统一表述为 co-variation vs conditional dependence；不再用某方法“揭示真实枢纽” | Introduction；Discussion 4.2 | 已完成 |
| 估计器参数、边阈值和符号处理缺失 | 补 lambda.min.ratio、nlambda、StARS、seed、10% 非对角候选对、native refit、binary adjacency 和负边绝对值处理 | Methods 5.4-5.5 | 已完成 |
| Fig. 5 图注与图像展示方法不一致 | 重画 Fig. 5 为四估计器连续指标热图；逐项说明 Zi、Pi、density、mean |r| 和统计定义 | Fig. 5；caption | 已完成 |
| “module hubs and connectors”分类证据不足 | 取消 Zi-Pi 角色阈值和 hub/connector 分类，只报告连续、模块大小调整后的关联 | Results 3.4；Discussion 4.3；Table S21 | 已完成 |
| Louvain 随机性、负边、加权和模块大小 | 20 个固定种子、resolution=1、保留最高 modularity 分区；说明无共识分区、无符号模块、Zi/Pi 用无权 degree；控制 log(module size) | Methods 5.5；Results 3.4；Table S21 | 已完成 |
| 多重检验和主/次/探索分析未分层 | 明确 primary/secondary/exploratory；估计器两两比较用 BH-FDR；其余 Monte Carlo p 标注为未校正敏感性 | Methods 5.7 | 已完成 |
| null z 不是原始中心性 | 清楚定义 median/MAD null-z；同时报告绝对值与 core−non-core 差值；补充 confounder-adjusted null-z 分析 | Methods 5.6；Results 3.3；Fig. 3-4；Table S18 | 已完成 |
| pH 只能写“未检出关联” | 改为项目级 pH 与核心—中心性 Fisher z 无统计显著关联；报告 95% CI、5 measured/22 SoilGrids、model R² 与 partial R² | Results 3.7；Discussion 4.5；Table S4 | 已完成 |
| p=0 与过长小数 | 所有 Monte Carlo p 使用 (b+1)/(B+1)；正文统一三位小数；低于 0.001 写 p < 0.001 | 全文与补充表 | 已完成 |
| 英文与术语不一致 | 统一使用 core、hub、broker、keystone、feature、SparCC、CLR-Spearman、MB、GLasso；降低因果和角色推断 | Abstract-Conclusion | 已完成 |
| 外部独立 cohort | 增加 within-study split-half 与 held-out crop；但仍是 45 项目内部的验证 | Results 3.6；Tables S15-S16 | 部分完成 |
| Data/code 可复现链接 | 方法与题名页保留 1 个明确的作者输入占位符 | Methods 5.10；题名页 | 待作者提供 |

## 当前边界

- 不能写 functional keystone；本文没有功能实验或扰动实验。
- 不能写 stable broker 为可跨作物移植的 keystone 名单。
- pH 只能写未检出统计关联，不能写“没有影响”。
- external cohort 尚未获得。
'''


def main() -> None:
    path = ROOT / "修改条目表.md"
    path.write_text(TEXT, encoding="utf-8")
    print(path)


if __name__ == "__main__":
    main()
