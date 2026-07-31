# AffinityAnswers Internship Assignment

Submission for the AffinityAnswers Full Stack Development internship
application (Internshala). Two tasks, each in its own folder with its own
README, sample output, and dependencies.

## Task 1 — MDComputers Product Scraper
`task1-mdcomputers-scraper/`

A Python script that scrapes product name, price, availability, and product
URL from [mdcomputers.in](https://mdcomputers.in) for a given search term,
and exports the results as JSON.

- **Language / libraries:** Python, `requests`, `BeautifulSoup`
- **Features:** CLI search term via `argparse`, custom headers, timeout +
  error handling, optional multi-page scraping, JSON export
- Run it: see `task1-mdcomputers-scraper/README.md`

## Task 2 — Company Sort Shell Script
`task2-shell-script/`

A shell script that downloads the S&P 500 constituents CSV and prints
Company Name, Location, and Founded Year, sorted by founding year.

- **Tools:** `curl`, `awk`, `sort` — no Python
- **Notable detail:** the CSV quotes fields containing commas (e.g.
  `"Saint Paul, Minnesota"`); the script parses these correctly instead of
  naively splitting on every comma
- Run it: see `task2-shell-script/README.md`

## Author
Khizar Karge

## Repository structure

```
AffinityAnswers-Assignment/
│   README.md
│
├───task1-mdcomputers-scraper/
│       .gitignore
│       README.md
│       requirements.txt
│       sample_output.txt
│       sample_products.json
│       scraper.py
│
└───task2-shell-script/
        company_sort.sh
        README.md
        sample_output.txt
```