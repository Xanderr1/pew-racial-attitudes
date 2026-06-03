-- Key analytical queries against the cleaned ATP Wave 126 `responses` table.
-- All percentages are survey-weighted (SUM(weight ...) / SUM(weight)).

-- 1. Weighted BLM support overall (reproduces Pew's 51%)
SELECT ROUND(SUM(CASE WHEN blm_support = 'Support' THEN weight ELSE 0 END)
             / SUM(weight) * 100, 1) AS pct_support_overall
FROM responses;

-- 2. Weighted BLM support by race
SELECT race,
       ROUND(SUM(CASE WHEN blm_support='Support' THEN weight ELSE 0 END)
             / SUM(weight) * 100, 1) AS pct_support,
       COUNT(*) AS n_unweighted
FROM responses
WHERE race IS NOT NULL
GROUP BY race
ORDER BY pct_support DESC;

-- 3. Weighted BLM support by party
SELECT party_3way,
       ROUND(SUM(CASE WHEN blm_support='Support' THEN weight ELSE 0 END)
             / SUM(weight) * 100, 1) AS pct_support
FROM responses
WHERE party_3way IS NOT NULL
GROUP BY party_3way
ORDER BY pct_support DESC;

-- 4. Race x Party interaction: weighted support rate in each cell
SELECT race, party_3way,
       ROUND(SUM(CASE WHEN blm_support='Support' THEN weight ELSE 0 END)
             / SUM(weight) * 100, 1) AS pct_support,
       COUNT(*) AS n
FROM responses
WHERE race IS NOT NULL AND party_3way IS NOT NULL
GROUP BY race, party_3way
ORDER BY race, party_3way;

-- 5. "Black treated less fairly" by domain (police) by party
SELECT party_3way,
       ROUND(SUM(CASE WHEN RACESURV28_d = 1 THEN weight ELSE 0 END)
             / SUM(CASE WHEN RACESURV28_d IS NOT NULL THEN weight ELSE 0 END) * 100, 1)
         AS pct_police_unfair
FROM responses
WHERE party_3way IS NOT NULL
GROUP BY party_3way
ORDER BY pct_police_unfair DESC;

-- 6. Mean racial fairness index (0-6) by race, weighted
SELECT race,
       ROUND(SUM(racial_fairness_index * weight)
             / SUM(CASE WHEN racial_fairness_index IS NOT NULL THEN weight ELSE 0 END), 2)
         AS mean_fairness_index
FROM responses
WHERE race IS NOT NULL AND racial_fairness_index IS NOT NULL
GROUP BY race
ORDER BY mean_fairness_index DESC;

-- 7. BLM support by age group, weighted
SELECT age_group,
       ROUND(SUM(CASE WHEN blm_support='Support' THEN weight ELSE 0 END)
             / SUM(weight) * 100, 1) AS pct_support
FROM responses
WHERE age_group IS NOT NULL
GROUP BY age_group
ORDER BY age_group;
