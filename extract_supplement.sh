#!/usr/bin/env bash
# Regenerate the contents of extracted/ from supplementary file 1.docx.
# Requires libreoffice on PATH.
set -euo pipefail
cd "$(dirname "$0")"

mkdir -p extracted
cd extracted
ln -sf "../supplementary file 1.docx" "supplementary file 1.docx"

libreoffice --headless --convert-to txt  "supplementary file 1.docx"
libreoffice --headless --convert-to html "supplementary file 1.docx"
rm "supplementary file 1.docx"

# Coarse text-with-table-markers extraction from the html, used for grepping
# the R code block out of the Word document.
python3 - <<'PY'
import re
with open("supplementary file 1.html") as f:
    html = f.read()
text = re.sub(r"<table[^>]*>", "\n===TABLE_START===\n", html)
text = re.sub(r"</table>", "\n===TABLE_END===\n", text)
text = re.sub(r"<tr[^>]*>", "\n", text)
text = re.sub(r"</td>", " | ", text)
text = re.sub(r"<[^>]+>", "", text)
text = re.sub(r"&nbsp;", " ", text)
text = re.sub(r"&#?\w+;", "", text)
text = re.sub(r"[ \t]+", " ", text)
text = re.sub(r"\n\s*\n", "\n", text)
with open("supp_extracted.txt", "w") as f:
    f.write(text)
PY

echo "Done. Generated $(ls -1 | wc -l) files under extracted/."
