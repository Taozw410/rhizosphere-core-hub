suppressPackageStartupMessages(library(igraph))
suppressPackageStartupMessages(library(parallel))

n_null <- 20
settings <- c("main")
estimators <- c("sparcc", "spearman_clr", "mb_adj", "glasso_wi")

process_file <- function(f, n_null = 20, estimators = c("sparcc", "spearman_clr", "mb_adj", "glasso_wi")) {
  x <- readRDS(f)
  nodes <- x$nodes
  rows <- list()
  for (side in c("A", "B")) {
    project <- x$projects[ifelse(side == "A", 1, 2)]
    for (est in estimators) {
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
      lcc_id <- which.max(comp$csize)
      lcc_nodes <- which(comp$membership == lcc_id)
      g_lcc <- induced_subgraph(g, lcc_nodes)
      n_lcc <- length(lcc_nodes)
      if (n_lcc < 10) next

      obs_btw <- betweenness(g_lcc, directed = FALSE, normalized = TRUE)
      obs_eig <- tryCatch(
        abs(eigen(as.matrix(as_adjacency_matrix(g_lcc, sparse = FALSE)), symmetric = TRUE)$vectors[, 1]),
        error = function(e) rep(NA_real_, n_lcc)
      )
      obs_eig <- obs_eig / sum(obs_eig, na.rm = TRUE)

      null_btw <- matrix(NA_real_, nrow = n_lcc, ncol = n_null)
      null_eig <- matrix(NA_real_, nrow = n_lcc, ncol = n_null)
      valid <- 0
      for (k in seq_len(n_null)) {
        g2 <- NULL
        for (attempt in 1:5) {
          cand <- tryCatch(
            rewire(
              g_lcc,
              with = keeping_degseq(loops = FALSE, niter = max(1000, 5 * ecount(g_lcc)))
            ),
            error = function(e) NULL
          )
          if (!is.null(cand) && is_connected(cand)) {
            g2 <- cand
            break
          }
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
      if (valid < 5) next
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
      btw_z <- robust_z(obs_btw, null_btw)
      eig_z <- robust_z(obs_eig, null_eig)

      rows[[length(rows) + 1]] <- data.frame(
        setting = basename(dirname(f)),
        project = project,
        cluster = x$cluster,
        crop = x$crop,
        rep = x$rep,
        side = side,
        estimator = est,
        feature = nodes[lcc_nodes],
        lcc_n = n_lcc,
        lcc_frac = n_lcc / length(nodes),
        degree = as.numeric(degree(g_lcc)),
        betweenness = as.numeric(obs_btw),
        eigen = as.numeric(obs_eig),
        btw_null_z = as.numeric(btw_z),
        eig_null_z = as.numeric(eig_z),
        n_null = valid,
        stringsAsFactors = FALSE
      )
    }
  }
  do.call(rbind, rows)
}

files <- unlist(lapply(
  settings,
  function(s) list.files(
    file.path("D:/CodexWork/mic-re/net_rds_tmp3", s),
    pattern = "\\.rds$",
    full.names = TRUE
  )
))

cl <- makeCluster(4)
clusterEvalQ(cl, suppressPackageStartupMessages(library(igraph)))
res <- parLapply(cl, files, process_file, n_null = n_null, estimators = estimators)
stopCluster(cl)
res <- do.call(rbind, res)
write.csv(
  res,
  "D:/CodexWork/mic-re/betweenness_null_lcc_long.csv",
  row.names = FALSE,
  fileEncoding = "UTF-8"
)
cat("rows:", nrow(res), "files:", length(files), "\n")
