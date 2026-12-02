#!/bin/bash
# RF paper: Gaussian-kernel NDC test (reduced kernel, 500 anchors), 10k-1m, noise 0 and 20%, both protocols.
# Restartable: run_ndc.py skips models already recorded in results/ndc_kernel.
cd "$(dirname "$0")"
for n in NDC32-10k NDC32-100k NDC32-300k NDC32-500k NDC32-1m; do
  python3 run_ndc.py --kernel --datasets "$n" --noise 0 0.2 --timeout 10800
done
