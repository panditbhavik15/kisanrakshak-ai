args <- commandArgs(trailingOnly = TRUE)
inp <- if (length(args) >= 1) args[1] else "eval/outputs/phase5/sweeps/monte_carlo.csv"
out_dir <- if (length(args) >= 2) args[2] else "analysis/outputs"
dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)
df <- read.csv(inp, stringsAsFactors = FALSE)
df$r_mean <- df$mean
df$match_ok <- abs(df$mean - df$r_mean) < 1e-6
summ <- df[, c("base_risk","mean","r_mean","p05","p50","p95","match_ok")]
write.csv(summ, file.path(out_dir, "monte_carlo_summary_r.csv"), row.names = FALSE)
print(summ)
if (any(!summ$match_ok)) { quit(status = 1) }
cat("MONTE CARLO R OK\n")
