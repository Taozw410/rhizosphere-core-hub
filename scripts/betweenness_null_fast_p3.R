suppressPackageStartupMessages(library(igraph))
suppressPackageStartupMessages(library(parallel))

n_null <- 50
settings <- c("main")
estimators <- c("sparcc", "spearman_clr")

process_file <- function(f, n_null = 50, estimators = c("sparcc", "spearman_clr")) {
  x <- readRDS(f)
  nodes <- x$nodes
  n <- length(nodes)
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
      deg <- degree(g)
      obs_lcc <- max(components(g)$csize) / n

      obs_btw <- betweenness(g, directed = FALSE, normalized = TRUE)
      obs_eig <- tryCatch(
        abs(eigen(adj, symmetric = TRUE, only.values = FALSE)$vectors[, 1]),
        error = function(e) rep(NA_real_, n)
      )
      null_btw <- matrix(NA_real_, nrow = n, ncol = n_null)
      null_eig <- matrix(NA_real_, nrow = n, ncol = n_null)
      null_lcc <- rep(NA_real_, n_null)
      for (k in seq_len(n_null)) {
        g2 <- tryCatch(
          rewire(
            g,
            with = keeping_degseq(loops = FALSE, niter = max(1000, 5 * ecount(g)))
          ),
          error = function(e) NULL
        )
        if (is.null(g2)) next
        a2 <- as.matrix(as_adjacency_matrix(g2, sparse = FALSE))
        null_lcc[k] <- max(components(g2)$csize) / n
        null_btw[, k] <- betweenness(g2, directed = FALSE, normalized = TRUE)
        null_eig[, k] <- tryCatch(
          abs(eigen(a2, symmetric = TRUE, only.values = FALSE)$vectors[, 1]),
          error = function(e) rep(NA_real_, n)
        )
      }
      obs_eig <- obs_eig / sum(obs_eig, na.rm = TRUE)
      null_eig <- sweep(null_eig, 2, colSums(null_eig, na.rm = TRUE), "/")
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
        feature = nodes,
        degree = as.numeric(deg),
        betweenness = as.numeric(obs_btw),
        eigen = as.numeric(obs_eig),
        btw_null_z = as.numeric(btw_z),
        eig_null_z = as.numeric(eig_z),
        n_null = sum(!is.na(null_btw[1, ])),
          obs_lcc_frac = obs_lcc,
          null_lcc_mean = mean(null_lcc, na.rm = TRUE),
        stringsAsFactors = FALSE
      )
    }
  }
  do.call(rbind, rows)
}

files <- unlist(lapply(
  settings,
  function(s) list.files(
    file.path("D:/CodexWork/mic-re/net_rds_tmp2", s),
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
  "D:/CodexWork/mic-re/betweenness_null_long.csv",
  row.names = FALSE,
  fileEncoding = "UTF-8"
)
cat("rows:", nrow(res), "files:", length(files), "\n")
