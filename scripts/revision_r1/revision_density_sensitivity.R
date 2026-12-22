#!/usr/bin/env Rscript

suppressPackageStartupMessages(library(igraph))

root <- "D:/CodexWork/mic-re"
out_dir <- file.path(root, "paper3_revision_20261222", "analysis")
input_dir <- file.path(root, "paper3_revision_20261222", "inputs")
dir.create(out_dir, recursive = TRUE, showWarnings = FALSE)

edge_count <- function(adj) {
  sum(adj[upper.tri(adj)]) 
}

density <- function(adj) {
  p <- nrow(adj)
  if (p < 2) return(NA_real_)
  edge_count(adj) / (p * (p - 1) / 2)
}

native_adj <- function(mat, estimator) {
  m <- as.matrix(mat)
  diag(m) <- 0
  if (estimator %in% c("sparcc", "spearman_clr")) {
    vals <- abs(m[upper.tri(m)])
    vals <- vals[is.finite(vals)]
    if (!length(vals)) return(matrix(FALSE, nrow(m), ncol(m)))
    threshold <- stats::quantile(vals, 0.90, na.rm = TRUE, names = FALSE)
    adj <- abs(m) >= threshold
  } else {
    adj <- abs(m) > 0
  }
  diag(adj) <- FALSE
  storage.mode(adj) <- "logical"
  adj
}

top_density_adj <- function(mat, target) {
  m <- as.matrix(mat)
  diag(m) <- 0
  p <- nrow(m)
  total_pairs <- p * (p - 1) / 2
  k <- max(0L, min(total_pairs, round(target * total_pairs)))
  adj <- matrix(FALSE, p, p)
  if (k == 0L) return(adj)
  upper <- which(upper.tri(m), arr.ind = TRUE)
  values <- abs(m[upper])
  keep <- order(values, decreasing = TRUE, na.last = NA)[seq_len(k)]
  pos <- upper[keep, , drop = FALSE]
  adj[pos] <- TRUE
  adj <- adj | t(adj)
  diag(adj) <- FALSE
  adj
}

lcc_fraction <- function(adj) {
  if (!any(adj)) return(0)
  g <- igraph::graph_from_adjacency_matrix(adj, mode = "undirected", diag = FALSE)
  components <- igraph::components(g)
  max(components$csize) / igraph::vcount(g)
}

z_degree <- function(adj) {
  degree <- colSums(adj)
  s <- stats::sd(degree)
  if (!is.finite(s) || s == 0) return(rep(NA_real_, length(degree)))
  (degree - mean(degree)) / s
}

files <- list.files(file.path(input_dir, "net_assoc_main"), pattern = "\\.rds$", full.names = TRUE)
rows <- list()
network_rows <- list()

for (file in files) {
  x <- readRDS(file)
  nodes <- as.character(x$nodes)
  for (side in c("A", "B")) {
    mats <- list(
      sparcc = x$sparcc[[side]],
      spearman_clr = x$spearman_clr[[side]],
      mb_adj = x$mb_adj[[side]],
      glasso_wi = x$glasso_wi[[side]]
    )
    native <- lapply(names(mats), function(est) native_adj(mats[[est]], est))
    names(native) <- names(mats)
    mb_density <- density(native$mb_adj)
    gl_density <- density(native$glasso_wi)
    target <- mean(c(mb_density, gl_density), na.rm = TRUE)
    target <- min(0.10, max(0, target))

    for (est in names(mats)) {
      if (est %in% c("sparcc", "spearman_clr")) {
        configurations <- list(native10 = native[[est]], matched_sparse = top_density_adj(mats[[est]], target))
      } else {
        configurations <- list(native = native[[est]])
      }
      for (spec in names(configurations)) {
        adj <- configurations[[spec]]
        z <- z_degree(adj)
        if (all(!is.finite(z))) next
        rows[[length(rows) + 1L]] <- data.frame(
          cluster = x$cluster,
          crop = x$crop,
          project = x$projects[ifelse(side == "A", 1, 2)],
          rep = x$rep,
          side = side,
          estimator = est,
          specification = spec,
          feature = nodes,
          degree_z = z,
          stringsAsFactors = FALSE
        )
        network_rows[[length(network_rows) + 1L]] <- data.frame(
          cluster = x$cluster,
          project = x$projects[ifelse(side == "A", 1, 2)],
          rep = x$rep,
          side = side,
          estimator = est,
          specification = spec,
          n_nodes = nrow(adj),
          edges = edge_count(adj),
          density = density(adj),
          lcc_fraction = lcc_fraction(adj),
          target_sparse_density = target,
          stringsAsFactors = FALSE
        )
      }
    }
  }
}

long <- do.call(rbind, rows)
networks <- do.call(rbind, network_rows)
write.csv(long, file.path(out_dir, "revision_density_centrality_long.csv"), row.names = FALSE)
write.csv(networks, file.path(out_dir, "revision_density_network_summary.csv"), row.names = FALSE)

core <- read.csv(file.path(input_dir, "core_prevalence.csv"), check.names = FALSE)

project_mean <- aggregate(
  degree_z ~ cluster + project + estimator + specification + feature,
  data = long,
  FUN = function(x) mean(x, na.rm = TRUE)
)

feature_mean <- aggregate(
  degree_z ~ estimator + specification + feature,
  data = project_mean,
  FUN = function(x) mean(x, na.rm = TRUE)
)
names(feature_mean)[names(feature_mean) == "degree_z"] <- "mean_degree_z"

counts <- aggregate(
  project ~ estimator + specification + feature,
  data = unique(project_mean[, c("project", "estimator", "specification", "feature")]),
  FUN = length
)
names(counts)[names(counts) == "project"] <- "n_projects"
feature_mean <- merge(feature_mean, counts, by = c("estimator", "specification", "feature"))
feature_mean <- merge(feature_mean, core, by = "feature", all.x = TRUE)
feature_mean <- feature_mean[
  feature_mean$n_projects >= 10 & feature_mean$prevalence_all >= 0.50,
]

summaries <- list()
for (key in unique(paste(feature_mean$estimator, feature_mean$specification, sep = "::"))) {
  parts <- strsplit(key, "::", fixed = TRUE)[[1]]
  subset <- feature_mean[
    feature_mean$estimator == parts[1] &
      feature_mean$specification == parts[2],
  ]
  rho <- stats::cor(
    subset$min_crop_core_fraction,
    subset$mean_degree_z,
    method = "spearman",
    use = "complete.obs"
  )
  summaries[[length(summaries) + 1L]] <- data.frame(
    estimator = parts[1],
    specification = parts[2],
    n_features = nrow(subset),
    rho = rho
  )
}
summaries <- do.call(rbind, summaries)
summaries <- summaries[order(summaries$estimator, summaries$specification), ]
write.csv(summaries, file.path(out_dir, "revision_density_core_degree_summary.csv"), row.names = FALSE)

aggregate_network <- aggregate(
  cbind(edges, density, lcc_fraction, target_sparse_density) ~ estimator + specification,
  data = networks,
  FUN = function(x) c(mean = mean(x, na.rm = TRUE), median = stats::median(x, na.rm = TRUE), min = min(x, na.rm = TRUE), max = max(x, na.rm = TRUE))
)
saveRDS(list(summaries = summaries, networks = networks, feature_level = feature_mean), file.path(out_dir, "revision_density_results.rds"))
print(summaries)
