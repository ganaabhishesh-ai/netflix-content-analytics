-- All queries run against the processed `netflix_catalog` table.

-- 1. Catalog composition after normalizing the two TV label spellings.
SELECT type_normalized, COUNT(DISTINCT show_id) AS title_count
FROM netflix_catalog
GROUP BY type_normalized
ORDER BY title_count DESC;

-- 2. Titles explicitly tagged as Indian, by catalog type.
SELECT type_normalized, COUNT(DISTINCT show_id) AS indian_title_count
FROM netflix_catalog
WHERE LOWER(is_indian_title) = 'yes'
GROUP BY type_normalized
ORDER BY indian_title_count DESC;

-- 3. Largest content categories.
SELECT content_category, COUNT(DISTINCT show_id) AS title_count
FROM netflix_catalog
WHERE NULLIF(TRIM(content_category), '') IS NOT NULL
GROUP BY content_category
ORDER BY title_count DESC
LIMIT 10;

-- 4. Catalog additions by year. This uses only rows with an available date_added.
SELECT SUBSTR(date_added_iso, 1, 4) AS added_year,
       COUNT(DISTINCT show_id) AS titles_added
FROM netflix_catalog
WHERE NULLIF(TRIM(date_added_iso), '') IS NOT NULL
GROUP BY SUBSTR(date_added_iso, 1, 4)
ORDER BY added_year;

-- 5. Country coverage and the most common known origins.
SELECT COALESCE(NULLIF(TRIM(content_origin), ''), 'Unknown') AS content_origin,
       COUNT(DISTINCT show_id) AS title_count
FROM netflix_catalog
GROUP BY COALESCE(NULLIF(TRIM(content_origin), ''), 'Unknown')
ORDER BY title_count DESC
LIMIT 12;

-- 6. Duration coverage by type. The source has substantial missing duration data.
SELECT type_normalized,
       COUNT(*) AS total_rows,
       SUM(CASE WHEN NULLIF(TRIM(duration_minutes), '') IS NOT NULL THEN 1 ELSE 0 END) AS rows_with_duration,
       ROUND(AVG(CAST(NULLIF(TRIM(duration_minutes), '') AS REAL)), 1) AS average_duration_minutes
FROM netflix_catalog
GROUP BY type_normalized
ORDER BY type_normalized;
