-- SIMULATED model results for the FICTIONAL importer (inputs ASSUMED). Not savings.
-- Refusal frontier: where does the re-optimised P5r(q) stop being materially better than the best fixed rule?
-- One row per label change along q (including the first point), plus the engine's q* columns.
WITH f AS (
    SELECT *, lag(label) OVER (PARTITION BY case_id, refusal_model ORDER BY q) AS prev_label
    FROM fact_frontier_point
)
SELECT case_id, refusal_model, q, prev_label, label, best_heuristic,
       round(rel_advantage, 4) AS rel_advantage, p5r_minus_best_aed, ci95_half,
       q_star_grid, q_star_interp,
       (SELECT count(*) FROM fact_frontier_point g
         WHERE g.case_id = f.case_id AND g.refusal_model = f.refusal_model
           AND g.label <> 'optimiser_material') AS n_points_not_material,
       'SIMULATED' AS provenance
FROM f
WHERE prev_label IS NULL OR prev_label <> label
ORDER BY case_id, refusal_model, q
