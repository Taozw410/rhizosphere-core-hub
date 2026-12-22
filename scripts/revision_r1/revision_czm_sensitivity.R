#!/usr/bin/env Rscript

suppressPackageStartupMessages({
  library(zCompositions)
  library(compositions)
})

input_dir <- "D:/CodexWork/mic-re/paper3_revision_20261222/inputs"
out_dir <- "D:/CodexWork/mic-re/paper3_revision_20261222/analysis"
dir.create(out_dir, recursive = TRUE, showWarnings = FALSE)

fm <- read.csv(file.path(input_dir, "feature_matrix.csv"), check.names = FALSE)
core <- read.csv(file.path(input_dir, "core_prevalence.csv"), check.names = FALSE)
genus <- grep("^g__", names(fm), value = TRUE)

clr_pseudo <- function(counts, pseudo = 0.5) {
  x <- log(as.matrix(counts) + pseudo)
  x - rowMeans(x)
}

z_from_adj <- function(adj) {
  degree <- colSums(adj)
  s <- stats::sd(degree)
  if (!is.finite(s) || s == 0) return(rep(NA_real_, length(degree)))
  (degree - mean(degree)) / s
}

network_z <- function(clr_matrix) {
  corr <- suppressWarnings(stats::cor(clr_matrix, method = "spearman"))
  diag(corr) <- NA
  abs_corr <- abs(corr)
  upper <- upper.tri(abs_corr) & is.finite(abs_corr)
  threshold <- stats::quantile(abs_corr[upper], 0.90, na.rm = TRUE, names = FALSE)
  adj <- abs_corr >= threshold
  diag(adj) <- FALSE
  z_from_adj(adj)
}

records <- list()
project_rows <- list()
for (project in sort(unique(fm$project))) {
  d <- fm[fm$project == project, ]
  if (nrow(d) < 20) next
  counts <- as.matrix(d[, genus, drop = FALSE])
  storage.mode(counts) <- "numeric"
  prevalence <- colMeans(counts > 0)
  keep <- prevalence >= 0.50 & colSums(counts) > 0
  counts <- counts[, keep, drop = FALSE]
  if (ncol(counts) < 15) next
  cat(sprintf("%s n=%d features=%d\n", project, nrow(counts), ncol(counts)))

  pseudo_z <- network_z(clr_pseudo(counts))

  repl <- tryCatch(
    zCompositions::cmultRepl(counts, method = "CZM", output = "p-counts", suppress.print = TRUE),
    error = function(e) {
      cat("CZM_FAILED", project, conditionMessage(e), "\n")
      NULL
    }
  )
  if (is.null(repl)) next
  czm_clr <- as.matrix(compositions::clr(repl))
  czm_z <- network_z(czm_clr)

  records[[length(records) + 1L]] <- data.frame(
    project = project,
    crop = d$crop[1],
    feature = colnames(counts),
    pseudo_z = pseudo_z,
    czm_z = czm_z,
    stringsAsFactors = FALSE
  )
  project_rows[[length(project_rows) + 1L]] <- data.frame(
    project = project,
    n_samples = nrow(counts),
    n_features = ncol(counts),
    zero_fraction = mean(counts == 0),
    czm_vs_pseudo_cor = suppressWarnings(stats::cor(pseudo_z, czm_z, method = "spearman")),
    stringsAsFactors = FALSE
  )
}

long <- do.call(rbind, records)
projects <- do.call(rbind, project_rows)
write.csv(long, file.path(out_dir, "revision_czm_feature_z_long.csv"), row.names = FALSE)
write.csv(projects, file.path(out_dir, "revision_czm_project_summary.csv"), row.names = FALSE)

feat <- aggregate(cbind(pseudo_z, czm_z) ~ feature, data = long, FUN = function(x) mean(x, na.rm = TRUE))
counts_n <- aggregate(project ~ feature, data = unique(long[, c("project", "feature")]), FUN = length)
names(counts_n)[names(counts_n) == "project"] <- "n_projects"
feat <- merge(feat, counts_n, by = "feature")
feat <- merge(feat, core, by = "feature", all.x = TRUE)
feat <- feat[feat$n_projects >= 10 & feat$prevalence_all >= 0.50, ]

summ <- data.frame(
  method = c("pseudo0.5", "CZM"),
  n_projects = length(unique(long$project)),
  n_features = nrow(feat),
  rho = c(
    stats::cor(feat$min_crop_core_fraction, feat$pseudo_z, method = "spearman", use = "complete.obs"),
    stats::cor(feat$min_crop_core_fraction, feat$czm_z, method = "spearman", use = "complete.obs")
  ),
  feature_level_method_cor = stats::cor(feat$pseudo_z, feat$czm_z, method = "spearman", use = "complete.obs")
)
write.csv(summ, file.path(out_dir, "revision_czm_core_degree_summary.csv"), row.names = FALSE)
write.csv(feat, file.path(out_dir, "revision_czm_feature_summary.csv"), row.names = FALSE)
print(summ)
