# Dashboard review and completion notes

## Recommended report

Use `reports/Netflix BI File.pbix` as the main report. Static inspection shows these pages:

1. **OVERVIEW** — headline cards, slicers, and catalog charts.
2. **INDIA FOCUS** — India-focused cards and breakdowns.
3. **Top Indian Titles (Sortable)** — a title-level table.
4. **DEEP DIVE** — deeper category, location, and rating views.
5. **TITLE DETAILS / DRILLTHROUGH** — currently has no visuals in the supplied file.

The archive folder keeps the older PBIX and Excel versions for reference. They are not the recommended report to present.

## Fix before presenting

1. In **Top Indian Titles (Sortable)**, the table currently uses **Sum of release_year**. Change the field to **Don't summarize** (or use a year column with no aggregation). A release year should never be added across titles.
2. Confirm the India filter on that page is `is_indian_title = Yes` and test that clicking a title opens the drill-through page. The supplied drill-through page has no visuals, so either build a compact detail view or remove the drill-through affordance.
3. Label date-added trend charts as trends for records with a known `date_added`. About 43% of rows have no date-added value.
4. Label location visuals as known-origin coverage. `content_origin` is `Unknown` for 7,460 rows, about 48.3% of the catalog.
5. Exclude the entirely blank fields `age_certification`, `runtime`, `seasons`, `imdb_score`, `imdb_votes`, `tmdb_score`, and `tmdb_popularity` from report visuals until populated data is available.
6. Add the normalized field to the Power BI model (or use the prepared CSV) so `TVSeries` is not split from `TV Show`:

   ```DAX
   type_normalized =
   SWITCH(Netflix[type], "TVSeries", "TV Show", Netflix[type])
   ```

## Measures to add or confirm in Power BI

```DAX
Total Titles = DISTINCTCOUNT(Netflix[show_id])

Total Movies =
CALCULATE(
    [Total Titles],
    Netflix[type] = "Movie"
)

Total TV Shows =
CALCULATE(
    [Total Titles],
    Netflix[type] IN {"TV Show", "TVSeries"}
)

Indian Titles =
CALCULATE(
    [Total Titles],
    Netflix[is_indian_title] = "Yes"
)

Titles With Added Date =
CALCULATE(
    [Total Titles],
    FILTER(Netflix, NOT ISBLANK(Netflix[date_added]))
)
```

The measure examples assume the report table is named `Netflix`. If the model uses a different table name, replace it consistently. Prefer distinct-ID counts over raw row counts if the dataset is later expanded.

## Review boundary

The PBIX files were inspected as packaged report structures. Interactive filtering, drill-through, and data refresh still need to be opened and verified in Power BI Desktop. The original PBIX is preserved byte-for-byte in this project package.

