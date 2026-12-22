#!/usr/bin/env Rscript

suppressPackageStartupMessages(library(igraph))

input_dir <- "D:/CodexWork/mic-re/paper3_revision_20261222/inputs"
out_dir <- "D:/CodexWork/mic-re/paper3_revision_20261222/analysis"
settings <- c("main", "g3000", "l010", "s015", "s040", "norare")
estimators <- c("sparcc", "spearman_clr", "mb_adj", "glasso_wi")

edge_count <- function(adj) sum(adj[upper.tri(adj)])
density <- function(adj) {
  p <- nrow(adj)
  if (p < 2) return(NA_real_)
  edge_count(adj) / (p * (p - 1) / 2)
}
adjacency <- function(mat, estimator) {
  m <- as.matrix(mat)
  diag(m) <- 0
  if (estimator %in% c("sparcc", "spearman_clr")) {
    values <- abs(m[upper.tri(m)])
    values <- values[is.finite(values)]
    threshold <- stats::quantile(values, 0.90, na.rm = TRUE, names = FALSE)
    ans <- abs(m) >= threshold
  } else {
    ans <- abs(m) > 0
  }
  diag(ans) <- FALSE
  ans
}
lcc_components <- function(adj) {
  if (!any(adj)) return(c(lcc_n = 0, n_components = 0))
  g <- graph_from_adjacency_matrix(adj, mode = "undirected", diag = FALSE)
  comp <- components(g)
  c(lcc_n = max(comp$csize), n_components = comp$no)
}

rows <- list()
for (setting in settings) {
  files <- list.files(
    file.path(input_dir, paste0("net_assoc_", setting)),
    pattern = "\\.rds$",
    full.names = TRUE
  )
  for (file in files) {
    x <- readRDS(file)
    for (side in c("A", "B")) {
      for (estimator in estimators) {
        mat <- x[[estimator]][[side]]
        if (is.null(mat)) next
        adj <- adjacency(mat, estimator)
        lc <- lcc_components(adj)
        p <- nrow(adj)
        rows[[length(rows) + 1L]] <- data.frame(
          setting = setting,
          cluster = x$cluster,
          crop = x$crop,
          project = x$projects[ifelse(side == "A", 1, 2)],
          rep = x$rep,
          side = side,
          estimator = estimator,
          n_nodes = p,
          edges = edge_count(adj),
          density = density(adj),
          lcc_n = lc[["lcc_n"]],
          lcc_fraction = lc[["lcc_n"]] / p,
          n_components = lc[["n_components"]],
          stringsAsFactors = FALSE
        )
      }
    }
  }
}

result <- do.call(rbind, rows)
write.csv(
  result,
  file.path(out_dir, "revision_lcc_retention_all_networks.csv"),
  row.names = FALSE
)

summary <- aggregate(
  cbind(edges, density, lcc_fraction, lcc_n, n_components) ~ setting + estimator,
  data = result,
  FUN = function(x) c(
    mean = mean(x, na.rm = TRUE),
    median = stats::median(x, na.rm = TRUE),
    min = min(x, na.rm = TRUE),
    max = max(x, na.rm = TRUE)
  )
)
write.csv(
  summary,
  file.path(out_dir, "revision_lcc_retention_all_networks_summary.csv"),
  row.names = FALSE
)
print(summary)
