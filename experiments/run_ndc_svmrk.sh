#!/bin/bash
# Fair baseline for the Gaussian-kernel NDC test: a linear SVM (L2 loss, primal) on the SAME 500-anchor
# reduced-kernel features the twin and granular-ball models use (RSVM, Lee & Mangasarian 2001).
# Adds the model "SVM-RK" to results/ndc_kernel; restartable (finished entries are skipped).
cd "$(dirname "$0")"
for n in NDC32-10k NDC32-50k NDC32-100k NDC32-300k NDC32-500k NDC32-1m; do
  python3 run_ndc.py --kernel --datasets "$n" --noise 0 0.2 --models SVM-RK --timeout 10800
done
