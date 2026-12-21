args <- commandArgs(trailingOnly = TRUE)
default_paths <- c("eval/outputs/phase5/p5_full_pipeline_typical/decisions_phase5.csv",
                   "eval/outputs/phase5/p5_full_pipeline_escalation_heavy/decisions_phase5.csv")
paths <- if (length(args) >= 1) args else default_paths
out_dir <- "analysis/outputs"
dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)
parts <- lapply(paths, function(p) read.csv(p, stringsAsFactors = FALSE))
df <- do.call(rbind, parts)
df$urgency_tier <- as.factor(df$urgency_tier)
m <- lm(net_benefit ~ risk_score + urgency_tier, data = df)
s <- summary(m)
cat("Synthetic data; regression is a design-time sanity check, not an empirical claim.\n")
print(s$coefficients)
cat("R-squared:", s$r.squared, "\n")
out <- c("Synthetic data; regression is a design-time sanity check, not an empirical claim.",
         capture.output(print(s$coefficients)),
         paste("R-squared:", s$r.squared))
writeLines(out, file.path(out_dir, "regression_summary_r.txt"))
cat("REGRESSION R OK\n")
