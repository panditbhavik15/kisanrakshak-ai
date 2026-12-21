options(repos = c(CRAN = "https://cloud.r-project.org"))
pkgs <- c("ggplot2", "dplyr", "jsonlite", "readr")
for (p in pkgs) {
  if (!requireNamespace(p, quietly = TRUE)) {
    install.packages(p, dependencies = TRUE)
  }
}
cat("R packages ready\n")