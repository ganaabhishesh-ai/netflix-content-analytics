# Project story

## Business question

How is the supplied Netflix catalog distributed across content types, categories, years, and India-focused titles, and where does incomplete data limit those comparisons?

## Analysis approach

1. Profile the source for row count, unique IDs, duplicates, missing fields, and category distributions.
2. Preserve the source file and add a normalized content-type field for consistent Movie vs TV Show reporting.
3. Build Power BI views for catalog overview, India-focused exploration, title-level comparison, and a deeper breakdown.
4. Use SQL to answer repeatable questions and Python to regenerate the quality profile.
5. State coverage limits beside charts so missing information is not read as zero activity.

## Findings from the supplied file

- The file has 15,436 records and 25 source columns, about 5.1 MiB. This is a small analytics dataset for Power BI or a laptop-based Python/SQL workflow, not a big-data workload.
- There are no exact duplicate rows and `show_id` is unique across the supplied records.
- Movie records are the largest type group. `TV Show` and `TVSeries` are separate source labels and should be combined for type comparisons.
- 1,046 records are tagged as Indian titles (about 6.8%). This is a dataset flag, not an independent verification of origin.
- 6,639 `date_added` values are missing (about 43.0%), limiting catalog-addition trends.
- 7,462 rows have unknown content origin (about 48.3%). Location views need a visible unknown-data caveat.
- Seven source fields are completely blank: `age_certification`, `runtime`, `seasons`, `imdb_score`, `imdb_votes`, `tmdb_score`, and `tmdb_popularity`.

## Portfolio summary

**Netflix Content Catalog Analytics | Power BI, Python, SQL** — Built a multi-page catalog analysis around 15.4K records, profiling missing data, normalizing inconsistent TV type labels, comparing title mix and India-focused content, and documenting limits in date and country coverage. Added a reproducible Python profile and SQLite-backed SQL analysis.

