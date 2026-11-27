-- Source: International Monetary Fund, PortWatch, https://portwatch.imf.org (AIS data via the UN Global Platform)
-- Material transformation: weekly means and 2019–2022 same-ISO-week baselines computed by the author; raw daily values are unaltered.
-- DERIVED from International Monetary Fund, PortWatch daily chokepoint transits (REAL).
-- Weekly transits per chokepoint (complete ISO weeks only: 7 observed days), change vs the same ISO week one year
-- earlier, and ratio to the 2019-2022 same-ISO-week baseline (mean of the complete weeks available in those years).
-- No gaps are filled: a week missing any day is dropped, not interpolated.
WITH wk AS (
    SELECT portid, portname,
           isoyear(obs_date) AS iso_year, weekofyear(obs_date) AS iso_week,
           min(obs_date) AS week_start, count(*) AS n_days,
           sum(n_total) AS transits, sum(n_container) AS container_transits
    FROM pw_chokepoints
    GROUP BY ALL
    HAVING count(*) = 7
),
base AS (
    SELECT portid, iso_week, avg(transits) AS baseline, count(*) AS baseline_years
    FROM wk WHERE iso_year BETWEEN 2019 AND 2022
    GROUP BY ALL
)
SELECT w.portid, w.portname, w.iso_year, w.iso_week, w.week_start, w.transits, w.container_transits,
       p.transits AS transits_prior_year,
       round(w.transits / NULLIF(p.transits, 0) - 1, 4) AS yoy_change,
       round(b.baseline, 2) AS baseline_2019_2022, b.baseline_years,
       round(w.transits / NULLIF(b.baseline, 0), 4) AS ratio_to_baseline,
       'DERIVED' AS provenance
FROM wk w
LEFT JOIN wk p ON p.portid = w.portid AND p.iso_year = w.iso_year - 1 AND p.iso_week = w.iso_week
LEFT JOIN base b ON b.portid = w.portid AND b.iso_week = w.iso_week
ORDER BY w.portid, w.iso_year, w.iso_week
