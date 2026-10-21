out <- list()
settings <- c("main", "g3000", "l010", "s015", "s040", "norare")
for (setting in settings) {
  files <- list.files(
    file.path("D:/CodexWork/mic-re/net_rds_tmp", setting),
    pattern = "\\.rds$",
    full.names = TRUE
  )
  for (f in files) {
    x <- readRDS(f)
    nodes <- x$nodes
    for (side in c("A", "B")) {
      project <- x$projects[ifelse(side == "A", 1, 2)]
      for (est in c("sparcc", "glasso_wi", "mb_adj", "spearman_clr")) {
        m <- x[[est]][[side]]
        if (is.null(m)) next
        m <- as.matrix(m)
        diag(m) <- NA
        if (est %in% c("glasso_wi", "mb_adj")) {
          deg <- colSums(m != 0, na.rm = TRUE)
        } else {
          a <- abs(m)
          thr <- quantile(a, 0.90, na.rm = TRUE)
          deg <- colSums(a >= thr, na.rm = TRUE)
        }
        s <- sd(deg)
        if (is.na(s) || s == 0) next
        z <- (deg - mean(deg)) / s
        out[[length(out) + 1]] <- data.frame(
          setting = setting,
          project = project,
          cluster = x$cluster,
          crop = x$crop,
          rep = x$rep,
          side = side,
          estimator = est,
          feature = nodes,
          degree = as.numeric(deg),
          z = as.numeric(z),
          n_nodes = length(nodes),
          stringsAsFactors = FALSE
        )
      }
    }
  }
}
res <- do.call(rbind, out)
write.csv(
  res,
  "D:/CodexWork/mic-re/core_hub_net_centrality_all.csv",
  row.names = FALSE,
  fileEncoding = "UTF-8"
)
cat("rows:", nrow(res), "\n")
