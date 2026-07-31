# Company Sort — Shell Script

Downloads a CSV of companies and prints **Company Name**, **Location**, and
**Founded Year**, sorted by founding year (oldest first).

Built and tested against the real dataset:
https://raw.githubusercontent.com/datasets/s-and-p-500-companies/refs/heads/main/data/constituents.csv

## Usage

```bash
chmod +x company_sort.sh
./company_sort.sh
```

Or against a different CSV with the same column layout:

```bash
./company_sort.sh https://example.com/some-other.csv
```

## Requirements

- `curl` (falls back to `wget` if `curl` isn't installed)
- `awk` (works with mawk, gawk, or BusyBox awk — see note below)
- `sort`

No Python involved — pure shell + standard Linux tools, as requested.

## How it works

1. **Download** — `curl -fsSL` (or `wget`) pulls the CSV into a temp file,
   with an explicit check that the download actually succeeded and isn't
   empty.
2. **Parse** — an `awk` pass extracts the *Security* (company name),
   *Headquarters Location*, and *Founded* columns.
3. **Sort** — piped through `sort -t'|' -k1,1n`, sorting numerically by
   founding year.
4. **Format** — a final `awk` pass pretty-prints the three columns.

## Why not just `cut -d','`?

The real CSV quotes any field that itself contains a comma — for example
`"Saint Paul, Minnesota"` or `"Block, Inc."`. A naive `cut -d','` or
`awk -F','` would split those fields apart incorrectly and shift every
column after them. This script handles that correctly: it walks each line
character by character, and while inside a `"..."` quoted section it swaps
commas for a placeholder byte before splitting, then restores real commas
afterward, before printing. Both of the above real examples parse correctly
end-to-end (verified locally).

**On `gawk`'s `FPAT`:** gawk has a built-in feature (`FPAT`) that solves
exactly this problem in one line. I avoided it here because the default
`awk` on many systems (including Ubuntu, where this was tested) is `mawk`,
which doesn't support `FPAT` — so this script would silently fail to
install-and-run on a machine without `gawk` explicitly installed. The
character-by-character approach is a bit more code, but it runs anywhere
`awk` exists.

## Handling messy "Founded" values

Some rows carry extra notes in the Founded column, e.g. `2013 (1888)`,
`1975/1977 (1997)`, or `2020 (1915, United Technologies spinoff)`. The
script sorts by the **first 4-digit year** found in that field, but still
prints the field's full original text — so no information is lost, and the
sort order is still meaningful (a company is sorted by the year that
appears first/primary in its Founded note).

## Sample output

See `sample_output.txt` for real output from an actual run (503 companies
total; the file shows the oldest 15 and newest 10 as a representative
sample). The oldest company in the dataset is BNY Mellon (1784); the
newest are 2025 additions like Qnity Electronics and Paramount Skydance
Corporation.

## Project structure

```
task2-shell-script/
├── company_sort.sh
├── README.md
└── sample_output.txt
```