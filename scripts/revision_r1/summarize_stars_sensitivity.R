#!/usr/bin/env Rscript

suppressPackageStartupMessages({
  .libPaths(c("D:/CodexWork/mic-re/Rlib", .libPaths()))
  library(huge)
  library(igraph)
  library(vegan)
  library(pulsar)
})

root <- "D:/CodexWork/mic-re"
input_dir <- file.path(root, "paper3_revision_20261222", "inputs")
chunk_dir <- file.path(root, "paper3_revision_20261222", "stars_chunks")
out_dir <- file.path(root, "paper3_revision_20261222", "analysis")

clusters <- c(
  "RND_MA_05", "RND_WH_12", "RND_CROSS_02",
  "RND_MA_01", "GX_YZU_RICE_CLIMATE", "RND_MA_02"
)

fm <- read.csv(file.path(input_dir, "feature_matrix.csv"), check.names = FALSE)
fm <- fm[fm$all_reads >= 5000, ]
defs <- read.csv(file.path(input_dir, "net_pair_definitions_rev.csv"), check.names = FALSE)

edge_count <- function(adj) sum(adj[upper.tri(adj)])
density <- function(adj) {
  p <- nrow(adj)
  if (p < 2) return(NA_real_)
  edge_count(adj) / (p * (p - 1) / 2)
}
lcc_fraction <- function(adj) {
  if (!any(adj)) return(0)
  g <- graph_from_adjacency_matrix(adj, mode = "undirected", diag = FALSE)
  max(components(g)$csize) / vcount(g)
}

rows <- list()
feature_rows <- list()
for (cluster_id in clusters) {
  x <- readRDS(file.path(
    input_dir, "net_assoc_main", paste0(cluster_id, "__rep01.rds")
  ))
  cluster_index <- match(cluster_id, sort(unique(defs$cluster)))

  for (side_id in c("A", "B")) {
    side_index <- if (side_id == "A") 1 else 2
    project <- x$projects[[side_index]]
    d <- fm[fm$project == project, ]
    counts <- as.matrix(d[, x$nodes, drop = FALSE])
    storage.mode(counts) <- "numeric"
    counts <- counts[rowSums(counts) >= 1000, , drop = FALSE]
    counts <- suppressWarnings(rrarefy(counts, x$depth))
    set.seed(20261222L + cluster_index * 1000L + side_index)
    selected <- sample(nrow(counts), x$n_use, replace = FALSE)
    sample_matrix <- counts[selected, , drop = FALSE]
    transformed <- as.matrix(compositions::clr(sample_matrix + 1, 1))
    d_features <- ncol(transformed)
    lambda_max <- getMaxCov(stats::cor(transformed))
    lambda_path <- getLamPath(lambda_max, lambda_max * 0.2, 20L, log = TRUE)

    for (method_id in c("glasso", "mb")) {
      files <- file.path(
        chunk_dir,
        sprintf(
          "%s__%s__%s__%02d_%02d.rds",
          cluster_id, side_id, method_id,
          c(1, 5, 9, 13, 17),
          c(4, 8, 12, 16, 20)
        )
      )
      if (!all(file.exists(files))) {
        stop("Missing StARS chunks for ", cluster_id, " ", side_id, " ", method_id)
      }
      chunks <- lapply(files, readRDS)
      merge <- vector("list", length(lambda_path))
      for (j in seq_along(lambda_path)) {
        merge[[j]] <- matrix(0, d_features, d_features)
      }
      for (chunk in chunks) {
        for (j in seq_along(lambda_path)) {
          merge[[j]] <- merge[[j]] + chunk$merge[[j]]
        }
      }
      variability <- vapply(
        seq_along(lambda_path),
        function(j) {
          m <- merge[[j]] / 20
          4 * (sum(m) - sum(m^2)) / (d_features * (d_features - 1))
        },
        numeric(1)
      )
      cross <- which(variability >= 0.05)
      opt_index <- if (length(cross)) max(cross[[1]] - 1, 1) else length(lambda_path)

      expanded_fit <- huge(
        transformed,
        method = method_id,
        lambda = lambda_path[[opt_index]],
        verbose = FALSE,
        cov.output = FALSE
      )
      expanded_adj <- abs(as.matrix(expanded_fit$path[[1]])) > 0
      diag(expanded_adj) <- FALSE

      original_estimator <- if (method_id == "glasso") "glasso_wi" else "mb_adj"
      original <- as.matrix(x[[original_estimator]][[side_id]])
      diag(original) <- 0
      original_adj <- abs(original) > 0

      z_from_adj <- function(adj) {
        degree <- colSums(adj)
        s <- stats::sd(degree)
        if (!is.finite(s) || s == 0) return(rep(NA_real_, length(degree)))
        (degree - mean(degree)) / s
      }
      primary_z <- z_from_adj(original_adj)
      expanded_z <- z_from_adj(expanded_adj)
      feature_rows[[length(feature_rows) + 1L]] <- data.frame(
        cluster = cluster_id,
        side = side_id,
        project = project,
        method = method_id,
        specification = c(
          rep("primary", length(x$nodes)),
          rep("expanded", length(x$nodes))
        ),
        feature = c(x$nodes, x$nodes),
        degree_z = c(primary_z, expanded_z),
        stringsAsFactors = FALSE
      )

      rows[[length(rows) + 1L]] <- data.frame(
        cluster = cluster_id,
        side = side_id,
        project = project,
        method = method_id,
        n_nodes = d_features,
        n_samples = nrow(transformed),
        primary_edges = edge_count(original_adj),
        primary_density = density(original_adj),
        primary_lcc_fraction = lcc_fraction(original_adj),
        expanded_opt_index = opt_index,
        expanded_lambda = lambda_path[[opt_index]],
        expanded_edges = edge_count(expanded_adj),
        expanded_density = density(expanded_adj),
        expanded_lcc_fraction = lcc_fraction(expanded_adj),
        instability_at_opt = variability[[opt_index]],
        stringsAsFactors = FALSE
      )
    }
  }
}

result <- do.call(rbind, rows)
write.csv(
  result,
  file.path(out_dir, "revision_stars_extended_sensitivity.csv"),
  row.names = FALSE
)
print(result)

feature_long <- do.call(rbind, feature_rows)
write.csv(
  feature_long,
  file.path(out_dir, "revision_stars_feature_z_long.csv"),
  row.names = FALSE
)
core <- read.csv(file.path(input_dir, "core_prevalence.csv"), check.names = FALSE)
feature_mean <- aggregate(
  degree_z ~ method + specification + feature + project,
  data = feature_long,
  FUN = function(x) mean(x, na.rm = TRUE)
)
feature_mean <- aggregate(
  degree_z ~ method + specification + feature,
  data = feature_mean,
  FUN = function(x) mean(x, na.rm = TRUE)
)
instance_counts <- aggregate(
  project ~ method + specification + feature,
  data = unique(feature_long[, c("project", "method", "specification", "feature")]),
  FUN = length
)
names(instance_counts)[names(instance_counts) == "project"] <- "n_instances"
feature_mean <- merge(feature_mean, instance_counts, by = c("method", "specification", "feature"))
feature_mean <- merge(feature_mean, core, by = "feature", all.x = TRUE)
feature_mean <- feature_mean[
  feature_mean$n_instances >= 3 & feature_mean$prevalence_all >= 0.50,
]
feature_summary <- list()
for (method_id in c("glasso", "mb")) {
  for (spec in c("primary", "expanded")) {
    x <- feature_mean[
      feature_mean$method == method_id & feature_mean$specification == spec,
    ]
    feature_summary[[length(feature_summary) + 1L]] <- data.frame(
      method = method_id,
      specification = spec,
      n_features = nrow(x),
      rho = stats::cor(
        x$min_crop_core_fraction,
        x$degree_z,
        method = "spearman",
        use = "complete.obs"
      ),
      stringsAsFactors = FALSE
    )
  }
}
feature_summary <- do.call(rbind, feature_summary)
write.csv(
  feature_summary,
  file.path(out_dir, "revision_stars_core_degree_summary.csv"),
  row.names = FALSE
)
print(feature_summary)
