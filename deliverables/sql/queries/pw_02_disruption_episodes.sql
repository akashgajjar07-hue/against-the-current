-- Source: International Monetary Fund, PortWatch, https://portwatch.imf.org (AIS data via the UN Global Platform)
-- Material transformation: weekly means and 2019–2022 same-ISO-week baselines computed by the author; raw daily values are unaltered.
-- DERIVED from International Monetary Fund, PortWatch daily chokepoint transits (REAL).
-- Baseline = mean weekly transits in the same ISO week across 2019-2022 (complete weeks only).
-- A week is "disrupted" when transits < 50% of that baseline; an episode is >= 2 consecutive disrupted weeks.
-- This is a simple descriptive SQL indicator (threshold fixed in this file). It is NOT the pre-registered
-- robust-z / PELT detection in pipeline/detection.py, which the site uses.
WITH wk AS (
    SELECT portid, portname, isoyear(obs_date) AS iso_year, weekofyear(obs_date) AS iso_week,
           min(obs_date) AS week_start, sum(n_total) AS transits
    FROM pw_chokepoints
    GROUP BY ALL
    HAVING count(*) = 7
),
base AS (
    SELECT portid, iso_week, avg(transits) AS baseline, count(*) AS baseline_years
    FROM wk WHERE iso_year BETWEEN 2019 AND 2022
    GROUP BY ALL
),
scored AS (
    SELECT w.*, b.baseline, b.baseline_years,
           w.transits / NULLIF(b.baseline, 0) AS ratio,
           date_diff('day', DATE '2018-12-31', w.week_start) // 7 AS week_idx
    FROM wk w JOIN base b USING (portid, iso_week)
),
flagged AS (
    SELECT *, week_idx - row_number() OVER (PARTITION BY portid ORDER BY week_idx) AS island
    FROM scored WHERE ratio < 0.5
)
SELECT portid, portname,
       min(week_start) AS first_week_start,
       CAST(max(week_start) + INTERVAL 6 DAY AS DATE) AS last_week_end,
       count(*) AS n_weeks,
       sum(transits) AS transits,
       round(sum(baseline), 1) AS baseline_transits,
       round(min(ratio), 4) AS min_ratio_to_baseline,
       round(sum(transits) / sum(baseline), 4) AS episode_ratio_to_baseline,
       'DERIVED' AS provenance
FROM flagged
GROUP BY portid, portname, island
HAVING count(*) >= 2
ORDER BY portid, first_week_start
