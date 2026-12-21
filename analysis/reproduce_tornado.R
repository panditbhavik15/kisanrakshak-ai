args <- commandArgs(trailingOnly = TRUE)
inp <- if (length(args) >= 1) args[1] else "eval/outputs/phase5/sweeps/tornado.csv"
out_dir <- if (length(args) >= 2) args[2] else "analysis/outputs"
dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)
df <- read.csv(inp, stringsAsFactors = FALSE)
summ <- aggregate(swing_abs ~ parameter, data = df, FUN = max)
write.csv(summ, file.path(out_dir, "tornado_r.csv"), row.names = FALSE)
png(file.path(out_dir, "tornado_r.png"), width = 800, height = 600)
barplot(setNames(summ$swing_abs, summ$parameter), horiz = TRUE, las = 1,
        main = "Tornado (illustrative, synthetic data)", xlab = "swing_abs")
dev.off()
print(summ)
cat("TORNADO R OK\n")
