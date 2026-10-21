#!/usr/bin/env Rscript
# Multi-start Louvain module metrics for paper 3.
#
# For every network, Louvain is run from 20 fixed seeds at resolution 1.
# The partition with the highest modularity is retained. No consensus
# partition is imposed: diagnostics record how many distinct partitions were
# recovered among the seeded runs.

suppressPackageStartupMessages(library(igraph))

root <- "D:/CodexWork/mic-re"
files <- list.files(
  file.path(root, "net_rds_alt", "main"),
  pattern = "\\.rds$",
  full.names = TRUE
)
stopifnot(length(files) > 0)

n_seeds <- 20L
seed0 <- 20261021L
out <- list()

for (f in files) {
  x <- readRDS(f)
  nodes <- x$nodes
  n <- length(nodes)
  for (side in c("A", "B")) {
    project <- x$projects[ifelse(side == "A", 1, 2)]
    for (est in c("sparcc", "glasso_wi", "mb_adj", "spearman_clr")) {
      m <- x[[est]][[side]]
      if (is.null(m)) next
      m <- as.matrix(m)
      diag(m) <- NA
      a <- abs(m)
      if (est %in% c("glasso_wi", "mb_adj")) {
        adj <- (m != 0)
        adj[is.na(adj)] <- FALSE
        w <- adj * 1
      } else {
        thr <- quantile(a, 0.90, na.rm = TRUE)
        adj <- (a >= thr)
        adj[is.na(adj)] <- FALSE
        w <- a
        w[is.na(w)] <- 0
        w[!adj] <- 0
      }
      diag(adj) <- FALSE
      diag(w) <- 0
      if (sum(adj) == 0) next

      g <- graph_from_adjacency_matrix(
        w, mode = "max", weighted = TRUE, diag = FALSE
      )

      best <- NULL
      best_q <- -Inf
      partitions <- list()
      for (s in seq_len(n_seeds)) {
        set.seed(seed0 + s)
        comm <- cluster_louvain(g, weights = E(g)$weight, resolution = 1)
        q <- modularity(comm)
        partitions[[s]] <- as.integer(membership(comm))
        if (q > best_q) {
          best_q <- q
          best <- comm
        }
      }
      memb <- as.integer(membership(best))
      n_unique <- length(unique(vapply(partitions, paste, "", collapse = ",")))
      deg <- as.numeric(degree(g))

      zi <- rep(NA_real_, n)
      pi <- rep(NA_real_, n)
      module_size <- rep(NA_integer_, n)
      module_density <- rep(NA_real_, n)
      module_mean_absr <- rep(NA_real_, n)

      for (mod in unique(memb)) {
        idx <- which(memb == mod)
        module_size[idx] <- length(idx)
        k <- deg[idx]
        if (length(idx) >= 2 && sd(k) > 0) {
          zi[idx] <- (k - mean(k)) / sd(k)
        } else {
          zi[idx] <- 0
        }
        subA <- adj[idx, idx, drop = FALSE]
        diag(subA) <- FALSE
        if (length(idx) >= 2) {
          module_density[idx] <- sum(subA) / (length(idx) * (length(idx) - 1))
        } else {
          module_density[idx] <- 0
        }
        if (est %in% c("sparcc", "spearman_clr") && length(idx) >= 2) {
          subM <- a[idx, idx, drop = FALSE]
          diag(subM) <- NA
          # This is the mean over ALL off-diagonal feature pairs in the module,
          # not only retained edges.
          module_mean_absr[idx] <- mean(subM, na.rm = TRUE)
        }
      }

      for (i in seq_len(n)) {
        if (deg[i] == 0) next
        kis <- tapply(adj[i, ], memb, sum)
        pi[i] <- 1 - sum((kis / deg[i])^2)
      }

      out[[length(out) + 1]] <- data.frame(
        project = project,
        cluster = x$cluster,
        crop = x$crop,
        rep = x$rep,
        side = side,
        estimator = est,
        feature = nodes,
        module = memb,
        module_size = module_size,
        degree = deg,
        zi = zi,
        pi = pi,
        module_density = module_density,
        module_mean_absr = module_mean_absr,
        n_louvain_starts = n_seeds,
        best_modularity = best_q,
        n_unique_partitions = n_unique,
        stringsAsFactors = FALSE
      )
    }
  }
  cat("processed", basename(f), "| rows:", length(out), "\n")
  flush.console()
}

res <- do.call(rbind, out)
write.csv(
  res,
  file.path(root, "module_metrics_multistart_p3.csv"),
  row.names = FALSE,
  fileEncoding = "UTF-8"
)
cat("rows:", nrow(res), "\n")
