suppressPackageStartupMessages(library(lmerTest))

df <- read.csv(
  "D:/CodexWork/mic-re/core_estimator_interaction_long.csv",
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
  cat(label, "fixed effects:", paste(vc, collapse = " | "), "\n")

  make_L <- function(terms) {
    missing <- setdiff(names(terms), vc)
    if (length(missing) > 0) {
      stop(paste("Missing coefficient names:", paste(missing, collapse = ", ")))
    }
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
      t = ct$`t value`[1],
      p = ct$`Pr(>|t|)`[1]
    )
  }

  pairs <- list(
    c("sparcc", "spearman_clr"),
    c("sparcc", "mb_adj"),
    c("sparcc", "glasso_wi"),
    c("spearman_clr", "mb_adj"),
    c("spearman_clr", "glasso_wi"),
    c("mb_adj", "glasso_wi")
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
      t = ct$`t value`[1],
      p = ct$`Pr(>|t|)`[1]
    )
  }

  list(
    label = label,
    n = nrow(df),
    n_features = length(unique(df$feature)),
    lrt = lrt,
    slopes = do.call(rbind, slope_rows),
    pairs = do.call(rbind, pair_rows)
  )
}

res_degree <- run_model("degree_z", "degree")
res_eigen <- run_model("eigen_z", "eigenvector")

all_terms <- rbind(res_degree$slopes, res_degree$pairs, res_eigen$slopes, res_eigen$pairs)
all_terms$interaction_LRT_Chisq <- c(
  rep(res_degree$lrt$Chisq[2], nrow(res_degree$slopes) + nrow(res_degree$pairs)),
  rep(res_eigen$lrt$Chisq[2], nrow(res_eigen$slopes) + nrow(res_eigen$pairs))
)
all_terms$interaction_LRT_p <- c(
  rep(res_degree$lrt$`Pr(>Chisq)`[2], nrow(res_degree$slopes) + nrow(res_degree$pairs)),
  rep(res_eigen$lrt$`Pr(>Chisq)`[2], nrow(res_eigen$slopes) + nrow(res_eigen$pairs))
)

write.csv(
  all_terms,
  "D:/CodexWork/mic-re/core_estimator_interaction_results.csv",
  row.names = FALSE,
  fileEncoding = "UTF-8"
)

cat("DEGREE interaction LRT:\n")
print(res_degree$lrt)
cat("EIGEN interaction LRT:\n")
print(res_eigen$lrt)
cat("TERMS:\n")
print(all_terms)

