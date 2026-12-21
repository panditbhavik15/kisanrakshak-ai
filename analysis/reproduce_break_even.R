args <- commandArgs(trailingOnly = TRUE)
inp <- if (length(args) >= 1) args[1] else "eval/outputs/phase5/sweeps/break_even.csv"
out_dir <- if (length(args) >= 2) args[2] else "analysis/outputs"
dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)
df <- read.csv(inp, stringsAsFactors = FALSE)
cross <- aggregate(risk_score ~ crop_stage, data = df[df$net_benefit_of_action_inr >= 0, ], FUN = min)
names(cross) <- c("crop_stage", "crossing_risk")
write.csv(cross, file.path(out_dir, "break_even_r.csv"), row.names = FALSE)
png(file.path(out_dir, "break_even_r.png"), width = 800, height = 600)
plot(df$risk_score, df$net_benefit_of_action_inr, col = as.factor(df$crop_stage),
     main = "Break-even (illustrative, synthetic data)", xlab = "risk_score", ylab = "net_benefit")
dev.off()
print(cross)
cat("BREAK EVEN R OK\n")
