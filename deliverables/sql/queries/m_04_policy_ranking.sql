-- SIMULATED model results for the FICTIONAL importer (inputs ASSUMED). Not savings.
-- Policies ranked by mean simulated cost within each case (base set: correlated delays, no refusal),
-- with tail cost (CVaR95), fill rate and the paired difference vs the planner rule P2.
SELECT r.case_id, rank() OVER (PARTITION BY r.case_id ORDER BY r.mean_aed) AS rank_by_mean,
       rank() OVER (PARTITION BY r.case_id ORDER BY r.cvar95_aed) AS rank_by_cvar95,
       r.policy_id, p.label, p.family, p.diverted, p.air_drill_units, p.air_led_units,
       r.mean_aed, r.cvar95_aed, round(r.fill, 4) AS fill,
       pp.diff_mean AS diff_vs_p2_aed, pp.ci95_half AS diff_vs_p2_ci95_half,
       'SIMULATED' AS provenance
FROM fact_results r
JOIN dim_policy p USING (case_id, policy_id)
LEFT JOIN fact_paired pp ON pp.case_id = r.case_id AND pp.policy_id = r.policy_id AND pp.comparator = 'P2'
ORDER BY r.case_id, rank_by_mean
