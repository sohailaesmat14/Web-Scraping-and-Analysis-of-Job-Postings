
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd


# ==========================================
# 1. LOAD DATA
# ==========================================

CANDIDATE_FILES = [
    "targeted_bi_data_jobs.csv",
]


def load_jobs_data() -> pd.DataFrame:

    for file_name in CANDIDATE_FILES:

        path = Path(file_name)

        if path.exists():

            print("Loaded:", file_name)
            return pd.read_csv(file_name)

    excel_files = list(Path(".").glob("*.xlsx"))

    if excel_files:

        print("Loaded:", excel_files[0].name)
        return pd.read_excel(excel_files[0])

    raise FileNotFoundError(
        "No CSV or Excel file found in current folder."
    )


df = load_jobs_data()


# ==========================================
# 2. IDENTIFY COLUMNS
# ==========================================

city_col = "City"
skills_col = "Skills"

if city_col not in df.columns:
    raise ValueError("City column not found.")

if skills_col not in df.columns:
    raise ValueError("Skills column not found.")


# ==========================================
# 3. CLEAN CITY DATA
# ==========================================

df["clean_city"] = (
    df[city_col]
    .fillna("")
    .astype(str)
    .str.split(",")
    .str[0]
    .str.strip()
)

df = df[
    ~df["clean_city"].str.lower().isin(
        ["", "nan", "none"]
    )
]


# ==========================================
# 4. CLEAN AND EXPLODE SKILLS
# ==========================================

exploded = (
    df.assign(
        skill=df[skills_col]
        .fillna("")
        .astype(str)
        .str.split(",")
    )
    .explode("skill")
    .reset_index(drop=True)
)

exploded["skill"] = (
    exploded["skill"]
    .astype(str)
    .str.strip()
    .str.lower()
)

exploded = exploded[
    ~exploded["skill"].isin(["", "nan", "none"])
]


# ==========================================
# 5. ANALYZE TOP CITIES AND SKILLS
# ==========================================

if exploded.empty:

    print("No valid skills or cities found to plot.")

else:

    top_cities = (
        exploded["clean_city"]
        .value_counts()
        .head(5)
        .index
    )

    top_skills = (
        exploded["skill"]
        .value_counts()
        .head(8)
        .index
    )

    filtered = exploded[
        exploded["clean_city"].isin(top_cities)
        & exploded["skill"].isin(top_skills)
    ]


    # ======================================
    # 6. CREATE PIVOT TABLE
    # ======================================

    if filtered.empty:

        print("No matching rows after filtering.")

    else:

        pivot_df = (
            filtered
            .groupby(["skill", "clean_city"])
            .size()
            .unstack(fill_value=0)
        )


        # ==================================
        # 7. VISUALIZATION
        # ==================================

        ax = pivot_df.plot(
            kind="bar",
            figsize=(12, 6)
        )

        ax.set_title(
            "Most Frequent Skills by City",
            fontsize=14,
            fontweight="bold"
        )

        ax.set_xlabel("Skill")
        ax.set_ylabel("Job Count")

        plt.xticks(
            rotation=30,
            ha="right"
        )

        plt.legend(title="City")

        plt.tight_layout()


        # ==================================
        # 8. SAVE AND SHOW
        # ==================================

        plt.savefig(
            "skills_by_city.png",
            dpi=200,
            bbox_inches="tight"
        )

        plt.show()

        print("\nVisualization saved successfully!")
        print("File: skills_by_city.png")
