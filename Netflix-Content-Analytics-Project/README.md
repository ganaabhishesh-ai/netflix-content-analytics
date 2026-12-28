# Netflix Content Catalog Analytics

A portfolio-ready Power BI project exploring the supplied Netflix catalog: what the catalog contains, how Indian titles compare, how content is distributed by category and origin, and where missing values limit conclusions.

## Project at a glance

- **Dataset:** 15,436 records, 25 source columns, approximately 5.1 MiB
- **Tools:** Power BI, Python 3, SQLite SQL
- **Main report:** `reports/Netflix BI File.pbix`
- **Data scale:** small enough for Power BI Desktop, Excel, or local Python/SQL analysis; this is not a big-data project
- **Scope:** descriptive catalog analysis, not a prediction model or official Netflix internal reporting

## Start here

1. Open `reports/Netflix BI File.pbix` in Power BI Desktop.
2. Review `docs/DASHBOARD_REVIEW.md` before presenting. It lists a year aggregation fix and the empty drill-through page.
3. Open `dashboard/index.html` in a browser for the self-contained interactive companion dashboard. It works offline and needs no install.
4. To regenerate the cleaned analysis file, data-quality outputs, and dashboard data, run:

   ```powershell
   python src/prepare_data.py
   ```

5. To run the SQL analysis against the generated file, run:

   ```powershell
   python src/run_sql.py
   ```

Both scripts use only the Python standard library. The raw CSV remains unchanged. The prepared CSV adds `type_normalized` (maps `TVSeries` and `TV Show` to `TV Show`) and `date_added_iso` (parses supported source dates to `YYYY-MM-DD`) for consistent comparisons.

The browser dashboard is a local companion to the Power BI report. It includes type, year, India-tag, and title filters, plus title counts, added-date trends, category bars, and a title listing ordered by release year. It does not upload catalog data anywhere.

![Preview of the offline Netflix catalog dashboard](assets/dashboard-preview.png)

## Report pages

| Page | Purpose |
|---|---|
| OVERVIEW | Headline counts and broad catalog trends |
| INDIA FOCUS | India-tagged title exploration |
| Top Indian Titles (Sortable) | Title-level table; change `Sum of release_year` to `Don't summarize` before presenting |
| DEEP DIVE | Category, location, and rating breakdowns |
| TITLE DETAILS / DRILLTHROUGH | Placeholder page with no visuals in the supplied PBIX |

The PBIX package contains the report layout and model. This folder preserves the supplied report file; it does not silently rewrite the original Power BI report.

## GitHub Pages dashboard

The repository includes a GitHub Actions workflow that publishes only the browser dashboard. After the first successful Pages deployment, its expected address is:

`https://ganaabhishesh-ai.github.io/netflix-content-analytics/`

The page is not live until the repository exists and the Pages workflow completes successfully.

## Repository map

```text
data/
  raw/                 Original CSV supplied with the project
  processed/           Generated clean CSV and profiling outputs
reports/               Main PBIX and Power BI theme
archive/               Older PBIX and Excel source versions
docs/                  Data dictionary, project story, and dashboard review
src/                   Python data preparation and SQL runner
sql/                   Reusable analysis queries
```

## What the data says

- `show_id` is unique and there are no exact duplicate records in the source CSV.
- The catalog contains 10,093 Movies and 5,343 TV records after combining the two TV label spellings.
- 1,046 rows are tagged as Indian titles.
- 6,639 rows have no `date_added`, so addition trends describe only the dated subset.
- 7,462 rows have `content_origin = Unknown`; location comparisons have nearly half the catalog unclassified.
- Seven fields are entirely blank in this file: `age_certification`, `runtime`, `seasons`, `imdb_score`, `imdb_votes`, `tmdb_score`, and `tmdb_popularity`.

See `docs/PROJECT_STORY.md` and `data/processed/quality_report.json` for the full profile.

## Data handling notes

- Use `show_id` for title counts. Titles can repeat in the source.
- Do not sum `release_year`.
- Do not interpret missing country, date, duration, or rating data as zero.
- `is_indian_title` is a label supplied in the dataset, not an independently verified origin claim.
- The source dataset's original download URL was not included. See `ATTRIBUTION.md` and add its source before publishing this project publicly.

## Resume bullet

**Netflix Content Catalog Analytics | Power BI, Python, SQL** — Analyzed a 15.4K-row catalog with a multi-page Power BI report, normalized inconsistent content-type labels, profiled missing data, and used Python and SQLite SQL to produce reproducible summaries. Documented data-coverage limits affecting date-added and location insights.

