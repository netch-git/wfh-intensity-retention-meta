# 04_meta_analysis_metafor.R
# Three-level REML meta-analysis with CR2 cluster-robust variance estimation
# Requires R packages: metafor, clubSandwich, readr, dplyr
#
# Usage:
#   Rscript src/04_meta_analysis_metafor.R \
#     data/processed/effect_sizes.csv \
#     audited_outputs/tables

suppressPackageStartupMessages({
  library(metafor)
  library(clubSandwich)
})

args <- commandArgs(trailingOnly = TRUE)
input_csv <- if (length(args) >= 1) args[1] else "data/processed/effect_sizes.csv"
out_dir <- if (length(args) >= 2) args[2] else "audited_outputs/tables"
dir.create(out_dir, recursive = TRUE, showWarnings = FALSE)

set.seed(42)
df <- read.csv(input_csv, stringsAsFactors = FALSE)
outcomes <- unique(df$outcome)

summary_list <- list()

for (out_name in outcomes) {
  sub <- df[df$outcome == out_name, ]
  if (nrow(sub) < 3 || length(unique(sub$study_id)) < 2) {
    next
  }
  mod <- rma.mv(
    yi = yi,
    V = vi,
    random = ~ 1 | study_id / effect_id,
    data = sub,
    method = "REML"
  )
  cr2 <- coef_test(mod, vcov = "CR2", cluster = sub$study_id)
  summary_list[[out_name]] <- data.frame(
    outcome = out_name,
    k_effects = nrow(sub),
    n_studies = length(unique(sub$study_id)),
    estimate_z = cr2$beta[1],
    se_cr2 = cr2$SE[1],
    df_satt = cr2$df_Satt[1],
    t_stat = cr2$tstat[1],
    p_satt = cr2$p_Satt[1],
    sigma2_between = mod$sigma2[1],
    sigma2_within = mod$sigma2[2],
    QE = mod$QE,
    QE_pval = mod$QEp,
    stringsAsFactors = FALSE
  )
}

if (length(summary_list) > 0) {
  out_df <- do.call(rbind, summary_list)
  write.csv(out_df, file.path(out_dir, "meta_3level_cr2_summary.csv"), row.names = FALSE)
  message("Wrote 3-level CR2 summary to ", file.path(out_dir, "meta_3level_cr2_summary.csv"))
}
