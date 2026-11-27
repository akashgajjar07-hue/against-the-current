-- Against the Current - DuckDB schema.
-- Model tables: importer is FICTIONAL (Meridian Gulf Trading LLC, KEZAD). dim_* inputs ASSUMED, fact_* SIMULATED.
-- PortWatch views: REAL daily observations from the validated snapshot. Source: International Monetary Fund, PortWatch, https://portwatch.imf.org (AIS data via the UN Global Platform).
-- Anything computed from them in queries/pw_*.sql is DERIVED.
-- Placeholders {MODEL_DIR} and {SNAPSHOT_DIR} are substituted by run_queries.py.

-- ---------------------------------------------------------------- model (from export_model_tables.py)
-- @model
CREATE OR REPLACE TABLE dim_case             AS SELECT * FROM read_csv_auto('{MODEL_DIR}/dim_case.csv', header = true);
CREATE OR REPLACE TABLE dim_sku              AS SELECT * FROM read_csv_auto('{MODEL_DIR}/dim_sku.csv', header = true);
CREATE OR REPLACE TABLE dim_container        AS SELECT * FROM read_csv_auto('{MODEL_DIR}/dim_container.csv', header = true);
CREATE OR REPLACE TABLE bridge_container_sku AS SELECT * FROM read_csv_auto('{MODEL_DIR}/bridge_container_sku.csv', header = true);
CREATE OR REPLACE TABLE dim_policy           AS SELECT * FROM read_csv_auto('{MODEL_DIR}/dim_policy.csv', header = true);
CREATE OR REPLACE TABLE fact_policy_route    AS SELECT * FROM read_csv_auto('{MODEL_DIR}/fact_policy_route.csv', header = true);
CREATE OR REPLACE TABLE fact_results         AS SELECT * FROM read_csv_auto('{MODEL_DIR}/fact_results.csv', header = true);
CREATE OR REPLACE TABLE fact_fill_by_sku     AS SELECT * FROM read_csv_auto('{MODEL_DIR}/fact_fill_by_sku.csv', header = true);
CREATE OR REPLACE TABLE fact_paired          AS SELECT * FROM read_csv_auto('{MODEL_DIR}/fact_paired.csv', header = true);
CREATE OR REPLACE TABLE fact_trajectory      AS SELECT * FROM read_csv_auto('{MODEL_DIR}/fact_trajectory.csv', header = true);
CREATE OR REPLACE TABLE fact_frontier_point  AS SELECT * FROM read_csv_auto('{MODEL_DIR}/fact_frontier_point.csv', header = true);
CREATE OR REPLACE TABLE fact_frontier_eval   AS SELECT * FROM read_csv_auto('{MODEL_DIR}/fact_frontier_eval.csv', header = true);
CREATE OR REPLACE TABLE fact_stress          AS SELECT * FROM read_csv_auto('{MODEL_DIR}/fact_stress.csv', header = true);

-- ---------------------------------------------------------------- PortWatch (REAL), only if a validated snapshot exists
-- @portwatch
CREATE OR REPLACE VIEW pw_chokepoints AS
SELECT CAST(date AS DATE) AS obs_date, portid, portname,
       n_total, n_container, n_tanker, n_cargo, capacity
FROM read_csv('{SNAPSHOT_DIR}/chokepoints.csv', header = true, auto_detect = true);

CREATE OR REPLACE VIEW pw_ports AS
SELECT CAST(date AS DATE) AS obs_date, portid, portname, country,
       portcalls, portcalls_container, portcalls_tanker, import, export,
       -- port561 (Khor Fakkan) is the only PortWatch entry for that terminal (LOCODE AE KLF), but its counts are far
       -- below the terminal's throughput (73 calls in 2019): low AIS coverage, not a measure of terminal throughput.
       -- Its values are kept unaltered here, flagged, and excluded from east- vs Gulf-coast share calculations.
       CASE WHEN portid = 'port362' THEN 'UAE east coast (Gulf of Oman)'
            WHEN portid = 'port561' THEN 'UAE east coast - low AIS coverage (excluded from shares)'
            WHEN portid IN ('port744', 'port2025') THEN 'UAE Gulf coast (inside Hormuz)'
       END AS coast,
       portid = 'port561' AS low_ais_coverage
FROM read_csv('{SNAPSHOT_DIR}/ports.csv', header = true, auto_detect = true);
