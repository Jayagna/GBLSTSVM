#!/bin/bash
# Builds the submission zip: report, codes, final presentation and poster.
# Run from anywhere after building the report (reports/compre_report/report), the poster
# (reports/compre_report/build_poster.js) and the deck (reports/endsem_deck/build_endsem_deck.js).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
OUT="${1:-$HERE/out}"
NAME=GBLSTSVM_Submission_Jayagna_Patel
STAGE="$(mktemp -d)"
D="$STAGE/$NAME"
mkdir -p "$D/1_Report" "$D/2_Codes/GBLSTSVM" "$D/3_Final_Presentation" "$D/4_Poster" "$OUT"

cp "$HERE/README.txt" "$D/"

# 1. Report: PDF + LaTeX source
R="$REPO/reports/compre_report/report"
cp "$R/main.pdf" "$D/1_Report/GBLSTSVM_Final_Report.pdf"
(cd "$R" && zip -q -r "$D/1_Report/GBLSTSVM_Final_Report_LaTeX.zip" main.tex refs.bib tables figures)

# 2. Codes: every tracked file except the report/poster/deck sources and the unused NDC .txt files
(cd "$REPO" && git ls-files | grep -v '^reports/' | grep -v '^Data/LSTSVM_benchmarks/NDC-' \
  | while IFS= read -r f; do mkdir -p "$D/2_Codes/GBLSTSVM/$(dirname "$f")"; cp "$f" "$D/2_Codes/GBLSTSVM/$f"; done)
cp "$HERE/CODE_GUIDE.md" "$HERE/requirements.txt" "$D/2_Codes/GBLSTSVM/"

# 3. Final presentation
cp "$REPO/reports/endsem_deck/GBLSTSVM_Endsem_Presentation.pptx" "$D/3_Final_Presentation/GBLSTSVM_Final_Presentation.pptx"
cp "$REPO/reports/endsem_deck/GBLSTSVM_Endsem_Presentation.pdf" "$D/3_Final_Presentation/GBLSTSVM_Final_Presentation.pdf"

# 4. Poster
cp "$REPO/reports/compre_report/out/GBLSTSVM_Endsem_Poster.pptx" "$D/4_Poster/GBLSTSVM_Poster.pptx"
cp "$REPO/reports/compre_report/out/GBLSTSVM_Endsem_Poster.pdf" "$D/4_Poster/GBLSTSVM_Poster.pdf"

rm -f "$OUT/$NAME.zip"
(cd "$STAGE" && zip -q -r -9 "$OUT/$NAME.zip" "$NAME")
rm -rf "$STAGE"
echo "wrote $OUT/$NAME.zip"
