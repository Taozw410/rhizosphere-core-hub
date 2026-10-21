suppressPackageStartupMessages(library(igraph))
suppressPackageStartupMessages(library(parallel))

n_null <- 10
null_types <- c("configuration", "gnm")

process_file <- function(f, n_null = 10, null_types = c("configuration", "gnm")) {
  x <- readRDS(f)
  nodes <- x$nodes
  rows <- list()
  for (side in c("A", "B")) {
    project <- x$projects[ifelse(side == "A", 1, 2)]
    for (est in c("sparcc", "spearman_clr", "mb_adj", "glasso_wi")) {
      m <- x[[est]][[side]]
      if (is.null(m)) next
      m <- as.matrix(m)
      diag(m) <- NA
      a <- abs(m)
      if (est %in% c("glasso_wi", "mb_adj")) {
        adj <- (m != 0)
        adj[is.na(adj)] <- FALSE
      } else {
        thr <- quantile(a, 0.90, na.rm = TRUE)
        adj <- (a >= thr)
        adj[is.na(adj)] <- FALSE
      }
      diag(adj) <- FALSE
      if (sum(adj) == 0) next
      g <- graph_from_adjacency_matrix(adj, mode = "max")
      comp <- components(g)
      lcc <- induced_subgraph(g, which(comp$membership == which.max(comp$csize)))
      n_lcc <- vcount(lcc)
      m_lcc <- ecount(lcc)
      if (n_lcc < 10) next
      obs_btw <- betweenness(lcc, directed = FALSE, normalized = TRUE)
      obs_eig <- tryCatch(
        abs(eigen(as.matrix(as_adjacency_matrix(lcc, sparse = FALSE)), symmetric = TRUE)$vectors[, 1]),
        error = function(e) rep(NA_real_, n_lcc)
      )
      obs_eig <- obs_eig / sum(obs_eig, na.rm = TRUE)

      for (nt in null_types) {
        null_btw <- matrix(NA_real_, nrow = n_lcc, ncol = n_null)
        null_eig <- matrix(NA_real_, nrow = n_lcc, ncol = n_null)
        valid <- 0
        for (k in seq_len(n_null)) {
          g2 <- NULL
          if (nt == "configuration") {
            g2 <- tryCatch(
              simplify(sample_degseq(degree(lcc), method = "configuration")),
              error = function(e) NULL
            )
          } else if (nt == "gnm") {
            g2 <- tryCatch(
              sample_gnm(n_lcc, m_lcc, directed = FALSE, loops = FALSE),
              error = function(e) NULL
            )
          }
          if (is.null(g2)) next
          valid <- valid + 1
          null_btw[, valid] <- betweenness(g2, directed = FALSE, normalized = TRUE)
          ev <- tryCatch(
            abs(eigen(as.matrix(as_adjacency_matrix(g2, sparse = FALSE)), symmetric = TRUE)$vectors[, 1]),
            error = function(e) rep(NA_real_, n_lcc)
          )
          null_eig[, valid] <- ev / sum(ev, na.rm = TRUE)
        }
        if (valid < 3) next
        null_btw <- null_btw[, seq_len(valid), drop = FALSE]
        null_eig <- null_eig[, seq_len(valid), drop = FALSE]
        robust_z <- function(obs, mat) {
          med <- apply(mat, 1, median, na.rm = TRUE)
          mad <- apply(mat, 1, mad, na.rm = TRUE)
          sdv <- apply(mat, 1, sd, na.rm = TRUE)
          scale <- ifelse(mad > 0, 1.4826 * mad, sdv)
          z <- ifelse(scale > 0, (obs - med) / scale, 0)
          pmin(pmax(z, -10), 10)
        }
        rows[[length(rows) + 1]] <- data.frame(
          null_type = nt,
          project = project,
          estimator = est,
          feature = nodes[which(comp$membership == which.max(comp$csize))],
          btw_null_z = robust_z(obs_btw, null_btw),
          eig_null_z = robust_z(obs_eig, null_eig),
          n_null = valid,
          stringsAsFactors = FALSE
        )
      }
    }
  }
  do.call(rbind, rows)
}

files <- list.files("D:/CodexWork/mic-re/net_rds_alt/main", pattern = "\\.rds$", full.names = TRUE)
cl <- makeCluster(4)
clusterEvalQ(cl, suppressPackageStartupMessages(library(igraph)))
res <- parLapply(cl, files, process_file, n_null = n_null, null_types = null_types)
stopCluster(cl)
res <- do.call(rbind, res)
write.csv(res, "D:/CodexWork/mic-re/alternative_null_long.csv", row.names = FALSE, fileEncoding = "UTF-8")
cat("rows", nrow(res), "\n")
