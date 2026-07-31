#!/bin/bash
#
# company_sort.sh
#
# Downloads an S&P 500 constituents CSV and prints Company Name, Location,
# and Founded Year, sorted by founding year (oldest first).
#
# Usage:
#   ./company_sort.sh                 # uses the default CSV_URL below
#   ./company_sort.sh <CSV_URL>       # use a different CSV source
#
# Requires: curl (or wget), awk, sort
#
# Design notes:
#   The CSV's Security and Headquarters Location columns quote their values
#   whenever they contain a comma (e.g. "Saint Paul, Minnesota", "Block, Inc.").
#   A plain `cut -d','` or `awk -F','` would split those apart incorrectly.
#   Many systems' default `awk` is mawk, which has no FPAT (a gawk-only CSV
#   helper), so this script does its own quote-aware parsing: it walks each
#   line character by character, and while inside double quotes it swaps
#   commas for a placeholder (\001) before splitting on ",", then restores
#   real commas afterwards. This keeps the script portable across mawk,
#   gawk, and BusyBox awk.
#
#   The "Founded" column sometimes carries extra notes, e.g. "2013 (1888)"
#   or "2020 (1915, United Technologies spinoff)". Sorting uses the first
#   4-digit year found in that field, but the full original text is still
#   printed so no information is lost.

set -euo pipefail

CSV_URL="${1:-https://raw.githubusercontent.com/datasets/s-and-p-500-companies/refs/heads/main/data/constituents.csv}"
TMP_CSV="$(mktemp)"
trap 'rm -f "$TMP_CSV"' EXIT

echo "Downloading CSV from: $CSV_URL" >&2

# --- Download -----------------------------------------------------------
if command -v curl >/dev/null 2>&1; then
    curl -fsSL "$CSV_URL" -o "$TMP_CSV"
elif command -v wget >/dev/null 2>&1; then
    wget -q "$CSV_URL" -O "$TMP_CSV"
else
    echo "Error: neither curl nor wget is available." >&2
    exit 1
fi

if [ ! -s "$TMP_CSV" ]; then
    echo "Error: downloaded file is empty or the download failed." >&2
    exit 1
fi

# --- Parse + sort ---------------------------------------------------------
# Expected columns: Symbol, Security, GICS Sector, GICS Sub-Industry,
#                    Headquarters Location, Date added, CIK, Founded
# We need: Security (name), Headquarters Location (location), Founded (year)

awk '
    NR == 1 { next }  # skip header row
    {
        line = $0
        protected_line = ""
        inquotes = 0
        n = length(line)

        # Swap commas inside double quotes for \001, and drop the quotes.
        for (i = 1; i <= n; i++) {
            c = substr(line, i, 1)
            if (c == "\"") { inquotes = !inquotes; continue }
            if (c == "," && inquotes) { protected_line = protected_line "\001" }
            else { protected_line = protected_line c }
        }

        count = split(protected_line, f, ",")
        name = f[2]
        location = f[5]
        founded = f[count]

        gsub(/\001/, ",", name)
        gsub(/\001/, ",", location)
        gsub(/\001/, ",", founded)

        year = founded
        if (match(founded, /[0-9]{4}/)) {
            year = substr(founded, RSTART, RLENGTH)
        }

        # Use "|" as a safe delimiter for the sort step below, since names
        # and locations legitimately contain commas.
        print year "|" name "|" location "|" founded
    }
' "$TMP_CSV" \
  | sort -t'|' -k1,1n \
  | awk -F'|' '{ printf "%-40s %-35s %s\n", $2, $3, $4 }'