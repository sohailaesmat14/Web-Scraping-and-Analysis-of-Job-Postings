# BI & Data Jobs Market Analysis (Wuzzuf, Egypt)

A small end-to-end data project that **scrapes** Business Intelligence / Data Analyst job postings from [Wuzzuf](https://wuzzuf.net), stores them in a CSV file, and **visualizes** which skills are most in demand across the top hiring cities.

---

https://github.com/user-attachments/assets/920e7964-ada4-45ed-b7da-1f4b41a6d9bf



## Table of Contents

- [Project Overview](#project-overview)
- [Project Structure](#project-structure)
- [How It Works](#how-it-works)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [Data Description](#data-description)
- [Output](#output)
- [Customization](#customization)
- [Known Limitations](#known-limitations)
- [Disclaimer](#disclaimer)

---

## Project Overview

The goal of this project is to answer a simple question:

> **Which skills do employers ask for most in BI and Data Analyst roles, and how does that differ between cities in Egypt?**

The pipeline has two stages:

1. **Scraping** (`webScraping.py`): searches Wuzzuf for several BI/data-related queries, parses each job card, filters for relevant jobs, and saves them to a CSV.
2. **Visualization** (`visualize.py`): loads the CSV, cleans the city and skill fields, and produces a grouped bar chart of the most frequent skills in the top cities.

---

## Project Structure

```
.
├── webScraping.py              # Scrapes job postings from Wuzzuf
├── visualize.py                # Builds the skills-by-city chart
├── targeted_bi_data_jobs.csv   # Dataset (scraper output / visualizer input)
├── skills_by_city.png          # Generated chart (created after running visualize.py)
└── README.md
```

---

## How It Works

### 1. Scraping (`webScraping.py`)

- Uses **Selenium** (Chrome) to load Wuzzuf search result pages, since the site uses bot protection.
- Runs multiple search queries:
  `data analyst`, `data analysis`, `power BI`, `BI`, `business intelligence`.
- Crawls up to **10 pages per query** (`MAX_PAGES_PER_QUERY`).
- Parses the HTML with **BeautifulSoup** to extract, for each job card:
  - Job title
  - Company
  - Location
  - Posted date
  - Skills/tags
- Filters results with a keyword list (e.g. `data analyst`, `power bi`, `business intelligence`, `bi developer`), checked against the job title **and** skills. The standalone keyword `bi` is matched with a word boundary so it doesn't match unrelated words.
- **De-duplicates** jobs by URL and keeps track of every search query that found each job.
- Saves everything to `targeted_bi_data_jobs.csv` (UTF-8 with BOM, so it opens correctly in Excel).
- Prints a quick summary: total jobs, top job titles, and top skills.

### 2. Visualization (`visualize.py`)

1. Loads `targeted_bi_data_jobs.csv` (falls back to the first `.xlsx` file in the folder if the CSV is missing).
2. Cleans the `City` column (keeps only the first part before a comma, trims whitespace, drops empty values).
3. Splits the comma-separated `Skills` column into one row per skill (lower-cased and trimmed).
4. Finds the **top 5 cities** and **top 8 skills** by frequency.
5. Builds a pivot table (skill × city) and plots a grouped bar chart.
6. Saves the figure as `skills_by_city.png` and displays it.

---

## Requirements

- Python 3.9+
- Google Chrome installed
- ChromeDriver compatible with your Chrome version (Selenium 4.6+ can download it automatically via Selenium Manager)

Python packages:

| Package          | Used for                          |
| ---------------- | --------------------------------- |
| `pandas`         | Data loading, cleaning, analysis  |
| `matplotlib`     | Plotting                          |
| `selenium`       | Browser automation                |
| `beautifulsoup4` | HTML parsing                      |
| `openpyxl`       | Optional: reading `.xlsx` fallback |

---

## Installation

```bash
# 1. Clone or download the project
cd your-project-folder

# 2. (Optional) create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install pandas matplotlib selenium beautifulsoup4 openpyxl
```

---

## Usage

### Step 1: Scrape the jobs

```bash
python webScraping.py
```

A Chrome window will open and go through the search pages (this takes a few minutes because of the built-in delays). When it finishes, `targeted_bi_data_jobs.csv` is created.

### Step 2: Visualize the results

```bash
python visualize.py
```

This displays the chart and saves it as `skills_by_city.png`.

> **Important:** run both scripts from the same folder, because `visualize.py` looks for the CSV in the current directory.

---

## Data Description

The CSV used by `visualize.py` contains the following columns:

| Column      | Description                                              | Example                                   |
| ----------- | -------------------------------------------------------- | ----------------------------------------- |
| `Job Title` | Title of the job posting                                 | `Senior Data Analyst`                     |
| `Company`   | Hiring company (`Confidential` if hidden)                | `Almosafer`                               |
| `City`      | City of the job                                          | `Cairo`                                   |
| `Skills`    | Comma-separated skills/tags listed on the posting        | `analysis, sql, python, tableau, power bi` |

The scraper itself also collects extra fields (`job_url`, `search_query`, `location`, `posted_date`) that are not needed for the chart.

---

## Output

`skills_by_city.png` is a grouped bar chart titled **"Most Frequent Skills by City"**:

- **X-axis:** the 8 most frequent skills
- **Y-axis:** number of job postings mentioning each skill
- **Bars/legend:** the 5 cities with the most skill mentions

---

## Customization

| What you want to change            | Where                                         |
| ---------------------------------- | --------------------------------------------- |
| Search terms                       | `SEARCH_QUERIES` in `webScraping.py`          |
| Relevance filter keywords          | `KEYWORDS` in `webScraping.py`                |
| Number of pages per query          | `MAX_PAGES_PER_QUERY` in `webScraping.py`     |
| Delay between requests             | `time.sleep(...)` calls in `webScraping.py`   |
| Number of cities / skills plotted  | `.head(5)` and `.head(8)` in `visualize.py`   |
| Chart size and resolution          | `figsize` and `dpi` in `visualize.py`         |

---

## Known Limitations

- **Column name mismatch:** `webScraping.py` writes lower-case columns (`job_title`, `city`, `skills`, ...), while `visualize.py` expects `City` and `Skills`. The included CSV already uses `Job Title`, `Company`, `City`, `Skills`. If you re-scrape, either rename the columns in the CSV or change `city_col` / `skills_col` in `visualize.py` to `"city"` / `"skills"`.
- **Website changes:** the scraper depends on Wuzzuf's current HTML layout. If the site changes its structure, the parsing logic may need updates.
- **Bot protection:** Wuzzuf may show a verification page ("Just a moment..."). The script waits briefly, but you may need to increase the delays or solve the check manually.
- **Skill counts:** the chart counts how often a skill appears among the jobs in the dataset, so results depend on the size and recency of the scraped data. The included dataset is small (20 jobs).
- **Skill naming:** skills are used exactly as listed on Wuzzuf, so near-duplicates (e.g. `bi` vs `business intelligence`) are counted separately.

---

## Disclaimer

This project is for **educational and personal analysis purposes only**. Please respect Wuzzuf's Terms of Service and `robots.txt`, keep request rates low, and do not use the scraped data in ways that violate the website's policies.
