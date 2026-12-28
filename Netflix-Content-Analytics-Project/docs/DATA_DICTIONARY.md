# Data dictionary

The source file contains 25 columns. Empty strings represent missing values; no nulls are imputed in this project. `type_normalized` is added by the preparation script and leaves the source `type` intact.

| Field | Meaning | Notes |
|---|---|---|
| `show_id` | Catalog record identifier | Used as the distinct title key. |
| `title` | Movie or series name | Titles can repeat; use `show_id` for counts. |
| `type` | Source content type | Includes both `TV Show` and `TVSeries` spellings. |
| `description` | Short catalog description | Text field; not used for sentiment or NLP claims. |
| `director` | Director names | Often blank or multi-valued. |
| `cast` | Cast names | Often blank or multi-valued. |
| `country` | Source country text | Missing on many records. |
| `production_countries` | Production-country detail | Missing on many records. |
| `date_added` | Source date-added text | Missing for a large share of rows. |
| `release_year` | Release year | A year value; do not aggregate it with `SUM`. |
| `rating` | Content rating label | Labels can be missing or use different rating systems. |
| `age_certification` | Age certification field | Entirely blank in the supplied dataset. |
| `duration` | Source duration text | Mixed movie and series-style values; use `duration_minutes` only where populated. |
| `runtime` | Runtime field from the merged dataset | Entirely blank in the supplied dataset. |
| `seasons` | Season count field | Entirely blank in the supplied dataset. |
| `genres` | Genre values | Often blank; values may be multi-valued. |
| `listed_in` | Listing categories from source | Multi-valued text. |
| `imdb_score` | IMDb score | Entirely blank in the supplied dataset. |
| `imdb_votes` | IMDb vote count | Entirely blank in the supplied dataset. |
| `tmdb_score` | TMDB score | Entirely blank in the supplied dataset. |
| `tmdb_popularity` | TMDB popularity | Entirely blank in the supplied dataset. |
| `is_indian_title` | India-focused flag | Values include Yes/No. Treat as the dataset's label, not an independently verified origin. |
| `content_origin` | Derived or supplied origin label | 7,462 rows are `Unknown`; this differs slightly from the blank `country` count. |
| `duration_minutes` | Numeric duration where available | About 60% missing; compare only records with a value. |
| `content_category` | Broad analysis category | Includes `Mixed Genre`; not a one-to-one genre taxonomy. |
| `type_normalized` | Harmonized content type | Added during preparation: `TVSeries` and `TV Show` become `TV Show`; source is preserved. |
| `date_added_iso` | Parsed date-added date | Added during preparation as `YYYY-MM-DD`; blank source values or unparseable dates remain blank. |

