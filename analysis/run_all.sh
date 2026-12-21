#!/usr/bin/env bash
set -euo pipefail
Rscript analysis/reproduce_tornado.R
Rscript analysis/reproduce_monte_carlo.R
Rscript analysis/reproduce_break_even.R
Rscript analysis/regression_net_benefit.R
echo "ALL R ANALYSES COMPLETED"