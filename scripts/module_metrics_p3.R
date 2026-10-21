suppressPackageStartupMessages(library(igraph))

files <- list.files(
  "D:/CodexWork/mic-re/net_rds_tmp/main",
  pattern = "\\.rds$",
  full.names = TRUE
)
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

      g <- graph_from_adjacency_matrix(adj, mode = "max", weighted = TRUE, diag = FALSE)
      comm <- cluster_louvain(g, weights = E(g)$weight)
      memb <- as.integer(membership(comm))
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
        stringsAsFactors = FALSE
      )
    }
  }
}

res <- do.call(rbind, out)
write.csv(
  res,
  "D:/CodexWork/mic-re/module_metrics_long.csv",
  row.names = FALSE,
  fileEncoding = "UTF-8"
)
cat("rows:", nrow(res), "\n")
