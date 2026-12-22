#!/usr/bin/env Rscript

args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 5) {
  stop("Usage: revision_stars_worker.R <cluster> <side> <method> <start_rep> <end_rep>")
}

cluster_id <- args[[1]]
side_id <- args[[2]]
method_id <- args[[3]]
start_rep <- as.integer(args[[4]])
end_rep <- as.integer(args[[5]])

suppressPackageStartupMessages({
  .libPaths(c("D:/CodexWork/mic-re/Rlib", .libPaths()))
  library(huge)
  library(vegan)
  library(pulsar)
})

root <- "D:/CodexWork/mic-re"
input_dir <- file.path(root, "paper3_revision_20261222", "inputs")
out_dir <- file.path(root, "paper3_revision_20261222", "stars_chunks")
dir.create(out_dir, recursive = TRUE, showWarnings = FALSE)

fm <- read.csv(file.path(input_dir, "feature_matrix.csv"), check.names = FALSE)
fm <- fm[fm$all_reads >= 5000, ]
defs <- read.csv(file.path(input_dir, "net_pair_definitions_rev.csv"), check.names = FALSE)
definition <- defs[defs$cluster == cluster_id, ]
if (nrow(definition) != 1) stop("Pair definition not found or not unique")

rds_path <- file.path(input_dir, "net_assoc_main", paste0(cluster_id, "__rep01.rds"))
x <- readRDS(rds_path)
side_index <- if (side_id == "A") 1L else 2L
project <- x$projects[[side_index]]
d <- fm[fm$project == project, ]
counts <- as.matrix(d[, x$nodes, drop = FALSE])
storage.mode(counts) <- "numeric"
counts <- counts[rowSums(counts) >= 1000, , drop = FALSE]
counts <- suppressWarnings(vegan::rrarefy(counts, x$depth))

cluster_index <- match(cluster_id, sort(unique(defs$cluster)))
sample_seed <- 20261222L + cluster_index * 1000L + side_index
set.seed(sample_seed)
selected <- sample(nrow(counts), x$n_use, replace = FALSE)
sample_matrix <- counts[selected, , drop = FALSE]
transformed <- as.matrix(compositions::clr(sample_matrix + 1, 1))

lambda_max <- pulsar::getMaxCov(stats::cor(transformed))
lambda_path <- pulsar::getLamPath(
  lambda_max,
  lambda_max * 0.2,
  20L,
  log = TRUE
)

d <- ncol(transformed)
merge <- vector("list", length(lambda_path))
for (j in seq_along(lambda_path)) {
  merge[[j]] <- matrix(0, d, d)
}

for (rep_index in seq.int(start_rep, end_rep)) {
  set.seed(20270000L + cluster_index * 1000L + side_index * 100L + rep_index)
  rows <- sample(nrow(transformed), floor(0.8 * nrow(transformed)), replace = FALSE)
  fit <- huge::huge(
    transformed[rows, , drop = FALSE],
    method = method_id,
    lambda = lambda_path,
    verbose = FALSE,
    cov.output = FALSE
  )
  for (j in seq_along(lambda_path)) {
    merge[[j]] <- merge[[j]] + (abs(fit$path[[j]]) > 0)
  }
  rm(fit)
  invisible(gc())
}

out <- list(
  cluster = cluster_id,
  side = side_id,
  method = method_id,
  start_rep = start_rep,
  end_rep = end_rep,
  lambda = lambda_path,
  merge = merge,
  n_nodes = d,
  n_samples = nrow(transformed)
)
target <- file.path(
  out_dir,
  sprintf("%s__%s__%s__%02d_%02d.rds", cluster_id, side_id, method_id, start_rep, end_rep)
)
saveRDS(out, target)
cat("saved", target, "\n")
