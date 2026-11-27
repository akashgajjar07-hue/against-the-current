-- Source: International Monetary Fund, PortWatch, https://portwatch.imf.org (AIS data via the UN Global Platform)
-- Material transformation: weekly means and 2019–2022 same-ISO-week baselines computed by the author; raw daily values are unaltered.
-- DERIVED from International Monetary Fund, PortWatch daily port calls (REAL).
-- Weekly share of port calls at the east-coast port Fujairah (outside Hormuz) vs the Gulf-coast ports
-- (Jebel Ali, Khalifa; inside Hormuz), all vessel types and container vessels, with the 2019-2022
-- same-ISO-week baseline share. Complete weeks only (all 3 ports x 7 days observed).
-- Khor Fakkan (port561) is EXCLUDED: PortWatch's counts there reflect low AIS coverage (73 calls in 2019), not
-- terminal throughput. Its values are not altered; it is simply left out of the share.
-- Caution: Fujairah calls are dominated by tankers/bunkering; the container share is the closer read on boxes.
WITH wk AS (
    SELECT isoyear(obs_date) AS iso_year, weekofyear(obs_date) AS iso_week, min(obs_date) AS week_start,
           count(*) AS n_rows,
           sum(portcalls) FILTER (WHERE coast LIKE 'UAE east%') AS east_calls,
           sum(portcalls) AS all_calls,
           sum(portcalls_container) FILTER (WHERE coast LIKE 'UAE east%') AS east_container_calls,
           sum(portcalls_container) AS all_container_calls
    FROM pw_ports
    WHERE coast IS NOT NULL AND NOT low_ais_coverage
    GROUP BY ALL
    HAVING count(*) = 21
),
s AS (
    SELECT *, east_calls / NULLIF(all_calls, 0) AS east_share,
           east_container_calls / NULLIF(all_container_calls, 0) AS east_container_share
    FROM wk
),
base AS (
    SELECT iso_week, avg(east_share) AS base_east_share, avg(east_container_share) AS base_east_container_share,
           count(*) AS baseline_years
    FROM s WHERE iso_year BETWEEN 2019 AND 2022 GROUP BY iso_week
)
SELECT s.iso_year, s.iso_week, s.week_start, s.all_calls, s.east_calls,
       round(s.east_share, 4) AS east_share,
       round(b.base_east_share, 4) AS baseline_east_share,
       s.all_container_calls, s.east_container_calls,
       round(s.east_container_share, 4) AS east_container_share,
       round(b.base_east_container_share, 4) AS baseline_east_container_share,
       b.baseline_years,
       'DERIVED' AS provenance
FROM s LEFT JOIN base b USING (iso_week)
ORDER BY s.iso_year, s.iso_week
