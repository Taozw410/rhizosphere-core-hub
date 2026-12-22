#!/usr/bin/env Rscript

suppressPackageStartupMessages({
  library(lme4)
  library(lmerTest)
})

input <- "D:/CodexWork/mic-re/paper3_revision_20261222/analysis/revision_lcc_stable_long_main.csv"
out <- "D:/CodexWork/mic-re/paper3_revision_20261222/analysis/revision_lcc_mixed_model_results.csv"

d <- read.csv(input, check.names = FALSE)
d$group <- factor(d$group, levels = c("noncore", "core"))
d$feature <- factor(d$feature)
d$project <- factor(d$project)
d$cluster <- factor(d$cluster)

rows <- list()
for (est in unique(d$estimator)) {
  for (metric in unique(d$metric)) {
    x <- d[d$estimator == est & d$metric == metric, ]
    x$group <- droplevels(x$group)
    x$feature <- droplevels(x$feature)
    x$project <- droplevels(x$project)
    x$cluster <- droplevels(x$cluster)
    if (nlevels(x$group) < 2) next
    fit <- suppressMessages(suppressWarnings(
      lmerTest::lmer(
        value ~ group + (1 | project) + (1 | feature),
        data = x,
        REML = TRUE,
        control = lmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))
      )
    ))
    co <- summary(fit)$coefficients
    row_name <- grep("^groupcore$", rownames(co), value = TRUE)
    beta <- co[row_name, "Estimate"]
    se <- co[row_name, "Std. Error"]
    df <- co[row_name, "df"]
    tcrit <- stats::qt(0.975, df)
    rows[[length(rows) + 1L]] <- data.frame(
      estimator = est,
      metric = metric,
      n_rows = nrow(x),
      n_features = nlevels(x$feature),
      n_projects = nlevels(x$project),
      beta = beta,
      se = se,
      df = df,
      ci_low = beta - tcrit * se,
      ci_high = beta + tcrit * se,
      p = co[row_name, "Pr(>|t|)"],
      stringsAsFactors = FALSE
    )
  }
}

ans <- do.call(rbind, rows)
write.csv(ans, out, row.names = FALSE)
print(ans)
