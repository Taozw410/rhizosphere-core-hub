suppressPackageStartupMessages(library(lmerTest))

df <- read.csv(
  "D:/CodexWork/mic-re/project_level_interaction_long.csv",
  fileEncoding = "UTF-8-BOM"
)
df$estimator <- factor(df$estimator, levels = c("sparcc", "spearman_clr", "mb_adj", "glasso_wi"))
df$project <- factor(df$project)
df$feature <- factor(df$feature)
df$core_score <- df$min_crop_core_fraction
df$prevalence_z <- as.numeric(scale(df$prevalence_all))

run_model <- function(outcome, label) {
  full <- lmer(
    as.formula(paste0(
      outcome,
      " ~ core_score * estimator + prevalence_z + abundance_z + (1 | feature) + (1 | project)"
    )),
    data = df,
    REML = FALSE
  )
  additive <- lmer(
    as.formula(paste0(
      outcome,
      " ~ core_score + estimator + prevalence_z + abundance_z + (1 | feature) + (1 | project)"
    )),
    data = df,
    REML = FALSE
  )
  lrt <- anova(full, additive)
  fe <- fixef(full)
  vc <- names(fe)
  make_L <- function(terms) {
    missing <- setdiff(names(terms), vc)
    if (length(missing) > 0) stop(paste("Missing:", paste(missing, collapse = ", ")))
    L <- setNames(rep(0, length(fe)), vc)
    L[names(terms)] <- terms
    L
  }
  slope_terms <- list(
    sparcc = c(core_score = 1),
    spearman_clr = c(core_score = 1, `core_score:estimatorspearman_clr` = 1),
    mb_adj = c(core_score = 1, `core_score:estimatormb_adj` = 1),
    glasso_wi = c(core_score = 1, `core_score:estimatorglasso_wi` = 1)
  )
  slope_rows <- list()
  for (nm in names(slope_terms)) {
    ct <- contest(full, make_L(slope_terms[[nm]]), joint = FALSE)
    slope_rows[[nm]] <- data.frame(
      model = label,
      contrast = paste0("slope_", nm),
      estimate = ct$Estimate[1],
      se = ct$`Std. Error`[1],
      p = ct$`Pr(>|t|)`[1],
      type = "slope",
      p_BH = NA_real_
    )
  }
  pairs <- list(
    c("sparcc", "spearman_clr"), c("sparcc", "mb_adj"), c("sparcc", "glasso_wi"),
    c("spearman_clr", "mb_adj"), c("spearman_clr", "glasso_wi"), c("mb_adj", "glasso_wi")
  )
  pair_rows <- list()
  for (pair in pairs) {
    a <- slope_terms[[pair[1]]]
    b <- slope_terms[[pair[2]]]
    terms <- a
    for (nm in names(b)) {
      terms[nm] <- ifelse(is.na(terms[nm]), 0, terms[nm]) - b[[nm]]
    }
    ct <- contest(full, make_L(terms), joint = FALSE)
    pair_rows[[length(pair_rows) + 1]] <- data.frame(
      model = label,
      contrast = paste0("slope_", pair[1], "_minus_", pair[2]),
      estimate = ct$Estimate[1],
      se = ct$`Std. Error`[1],
      p = ct$`Pr(>|t|)`[1],
      type = "pairwise"
    )
  }
  pairs_df <- do.call(rbind, pair_rows)
  pairs_df$p_BH <- p.adjust(pairs_df$p, method = "BH")
  list(lrt = lrt, rows = rbind(do.call(rbind, slope_rows), pairs_df))
}

deg <- run_model("z", "degree")
eig <- run_model("eigen_z", "eigenvector")
out <- rbind(deg$rows, eig$rows)
out$interaction_Chisq <- c(rep(deg$lrt$Chisq[2], nrow(deg$rows)), rep(eig$lrt$Chisq[2], nrow(eig$rows)))
out$interaction_p <- c(rep(deg$lrt$`Pr(>Chisq)`[2], nrow(deg$rows)), rep(eig$lrt$`Pr(>Chisq)`[2], nrow(eig$rows)))
write.csv(
  out,
  "D:/CodexWork/mic-re/project_random_interaction_results.csv",
  row.names = FALSE,
  fileEncoding = "UTF-8"
)
cat("DEGREE\n")
print(deg$lrt)
cat("EIGEN\n")
print(eig$lrt)
print(out)

