#!/bin/zsh
# Exports the report DOCX to PDF with Microsoft Word (Word is sandboxed, so it works inside its container folder).
set -e
SRC="$(cd "$(dirname "$0")/../deliverables/01_Mandatory_Submission" && pwd)/26_MultiAgentEnterprisePlatform_TechnicalReport"
W=~/Library/Containers/com.microsoft.Word/Data/Documents; mkdir -p $W
T=$(date +%s); cp "$SRC.docx" $W/r$T.docx
osascript -e "tell application \"Microsoft Word\"
  set d to open file name (POSIX file \"$W/r$T.docx\" as text)
  delay 3
  save as d file name (POSIX file \"$W/r$T.pdf\" as text) file format format PDF
  close d saving no
end tell" || true
cp $W/r$T.pdf "$SRC.pdf"; echo "PDF -> $SRC.pdf"
