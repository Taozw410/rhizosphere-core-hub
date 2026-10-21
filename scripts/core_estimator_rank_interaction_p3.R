suppressPackageStartupMessages(library(lmerTest))

df <- read.csv(
  "D:/CodexWork/mic-re/core_estimator_rank_long.csv",
  fileEncoding = "UTF-8-BOM"
)
df$estimator <- factor(
  df$estimator,
  levels = c("sparcc", "spearman_clr", "mb_adj", "glasso_wi")
)
df$core_score <- df$min_crop_core_fraction
df$prevalence_z <- as.numeric(scale(df$prevalence_all))

run_model <- function(outcome, label) {
  full <- lmer(
    as.formula(paste0(
      outcome,
      " ~ core_score * estimator + prevalence_z + abundance_z + n_projects_z + (1 | feature)"
    )),
    data = df,
    REML = FALSE
  )
  additive <- lmer(
    as.formula(paste0(
      outcome,
      " ~ core_score + estimator + prevalence_z + abundance_z + n_projects_z + (1 | feature)"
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

  rows <- list()
  for (nm in names(slope_terms)) {
    ct <- contest(full, make_L(slope_terms[[nm]]), joint = FALSE)
    rows[[length(rows) + 1]] <- data.frame(
      model = label,
      contrast = paste0("slope_", nm),
      estimate = ct$Estimate[1],
      se = ct$`Std. Error`[1],
      p = ct$`Pr(>|t|)`[1]
    )
  }
  list(lrt = lrt, rows = do.call(rbind, rows))
}

deg <- run_model("rank_z", "rank_degree")
eig <- run_model("rank_eigen", "rank_eigenvector")
out <- rbind(deg$rows, eig$rows)
out$interaction_Chisq <- c(rep(deg$lrt$Chisq[2], nrow(deg$rows)), rep(eig$lrt$Chisq[2], nrow(eig$rows)))
out$interaction_p <- c(rep(deg$lrt$`Pr(>Chisq)`[2], nrow(deg$rows)), rep(eig$lrt$`Pr(>Chisq)`[2], nrow(eig$rows)))
write.csv(
  out,
  "D:/CodexWork/mic-re/core_estimator_rank_interaction_results.csv",
  row.names = FALSE,
  fileEncoding = "UTF-8"
)
cat("RANK DEGREE interaction\n")
print(deg$lrt)
cat("RANK EIGEN interaction\n")
print(eig$lrt)
print(out)

