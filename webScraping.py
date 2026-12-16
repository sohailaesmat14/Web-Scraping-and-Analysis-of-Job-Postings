
import re
import time
from urllib.parse import quote_plus
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options


SEARCH_QUERIES = [
    "data analyst",
    "data analysis",
    "power BI",
    "BI",
    "business intelligence",
]

KEYWORDS = [
    "data analysis",
    "data analyst",
    "data analytics",
    "data analyst intern",
    "power bi",
    "bi developer",
    "business intelligence",
    "business intelligence analyst",
    "business intelligence developer",
]

MAX_PAGES_PER_QUERY = 10


def normalize_text(text):
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def matches_job(title: str, skills_text: str) -> bool:
    combined = normalize_text(f"{title} {skills_text}")

    for keyword in KEYWORDS:
        if keyword == "bi":
            if re.search(r"\bbi\b", combined):
                return True
        elif keyword in combined:
            return True

    return False


options = Options()
options.add_argument("--disable-blink-features=AutomationControlled")

driver = webdriver.Chrome(options=options)

# Store all discovered jobs, including their search queries
jobs = {}

try:
    for query in SEARCH_QUERIES:

        encoded_q = quote_plus(query)
        page = 0

        print(f"\n=== Searching for: {query} ===")

        while page < MAX_PAGES_PER_QUERY:

            url = f"https://wuzzuf.net/search/jobs/?q={encoded_q}&start={page}"

            print(f"Fetching page {page + 1}: {url}")

            driver.get(url)
            time.sleep(6)

            soup = BeautifulSoup(driver.page_source, "html.parser")

            if "just a moment" in driver.title.lower():
                time.sleep(6)
                soup = BeautifulSoup(driver.page_source, "html.parser")

            job_links = [
                a for a in soup.find_all("a", href=True)
                if "/jobs/p/" in a["href"]
            ]

            if not job_links:
                print(f"No more job links for '{query}'.")
                break

            new_unique_on_page = 0
            matched_on_page = 0

            for link in job_links:

                href = link["href"]

                # Normalize URL
                if href.startswith("/"):
                    href = "https://wuzzuf.net" + href

                # Extract job card
                card = link.find_parent("div")
                best_card = None

                for _ in range(8):

                    if not card:
                        break

                    inner_job_links = [
                        a["href"]
                        for a in card.find_all("a", href=True)
                        if "/jobs/p/" in a["href"]
                    ]

                    unique_links = set(inner_job_links)
                    card_text = card.get_text("\n", strip=True)

                    if (
                        len(unique_links) == 1
                        and "ago" in card_text.lower()
                        and "-" in card_text
                    ):
                        best_card = card

                    elif len(unique_links) > 1:
                        break

                    card = card.parent

                if not best_card:
                    continue

                new_unique_on_page += 1

                lines = [
                    line.strip()
                    for line in best_card.get_text("\n", strip=True).splitlines()
                    if line.strip()
                ]

                raw_title = link.get_text(strip=True) or (
                    lines[0] if lines else ""
                )

                job_title = re.sub(r"\s+", " ", raw_title).strip()

                company = ""
                location = ""
                posted_date = ""
                raw_bullets = []

                for idx, line in enumerate(lines):

                    if line.endswith("-") and not company:
                        company = line.rstrip("-").strip()

                        if idx + 1 < len(lines):
                            location = lines[idx + 1]

                    elif (
                        re.search(
                            r"\b(minute|minutes|hour|hours|day|days)\s+ago\b",
                            line,
                            re.IGNORECASE
                        )
                        and not posted_date
                    ):
                        posted_date = line

                    elif line.startswith("·"):
                        raw_bullets.append(
                            line.lstrip("·").strip()
                        )

                filtered_skills = []

                for item in raw_bullets:

                    lower_item = item.lower()

                    if (
                        "yrs of exp" in lower_item
                        or lower_item in {
                            "males_only",
                            "females_only",
                            "males_preferred",
                            "females_preferred",
                        }
                    ):
                        continue

                    cleaned_skill = re.sub(
                        r"\s+", " ", lower_item
                    ).strip(" ,")

                    if cleaned_skill:
                        filtered_skills.append(cleaned_skill)

                skills_str = ", ".join(
                    dict.fromkeys(filtered_skills)
                )

                # Check against ALL target keywords,
                # NOT only the current search query.
                if not matches_job(job_title, skills_str):
                    continue

                matched_on_page += 1

                # Save or update the job
                if href not in jobs:

                    jobs[href] = {
                        "job_title": job_title,
                        "company": company if company else "Confidential",
                        "location": location.strip(),
                        "posted_date": posted_date.strip(),
                        "skills": skills_str,
                        "search_queries": [query],
                    }

                else:
                    # Track all searches that discovered this job
                    if query not in jobs[href]["search_queries"]:
                        jobs[href]["search_queries"].append(query)

            print(
                f"Page {page + 1}: "
                f"{new_unique_on_page} links, "
                f"{matched_on_page} matched"
            )

            if new_unique_on_page == 0:
                print(f"No new links for '{query}'.")
                break

            page += 1
            time.sleep(2)

finally:
    driver.quit()


# Convert results to DataFrame
if not jobs:

    print("\nNo matching jobs found.")

    df = pd.DataFrame(
        columns=[
            "search_query",
            "job_title",
            "company",
            "location",
            "city",
            "posted_date",
            "skills",
        ]
    )

else:

    records = []

    for href, job in jobs.items():

        records.append({
            "job_url": href,
            "search_query": ", ".join(job["search_queries"]),
            "job_title": job["job_title"],
            "company": job["company"],
            "location": job["location"],
            "posted_date": job["posted_date"],
            "skills": job["skills"],
        })

    df = pd.DataFrame(records)

    df["city"] = df["location"].apply(
        lambda x: x.split(",")[0].strip() if x else ""
    )

    print("\nTotal unique matching jobs:", len(df))

    print(
        df[
            [
                "job_title",
                "company",
                "city",
                "posted_date",
                "search_query",
                "skills",
            ]
        ].to_string(index=False)
    )

    print("\nTop Job Titles:")
    print(df["job_title"].value_counts().head(10))

    all_skills = (
        df["skills"]
        .dropna()
        .str.split(",")
        .explode()
        .str.strip()
    )

    all_skills = all_skills[all_skills != ""]

    print("\nTop Skills:")
    print(all_skills.value_counts().head(10))


df.to_csv(
    "targeted_bi_data_jobs.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nCSV file saved successfully!")
