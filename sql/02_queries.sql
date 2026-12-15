-- Overall KPI: use this to manually verify the Power BI card.
SELECT COUNT(*) AS total_employees,
       SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END) AS leavers,
       ROUND(100 * SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END) / NULLIF(COUNT(*),0), 2) AS attrition_rate_pct
FROM employees;

-- Attrition by department.
SELECT * FROM vw_attrition_by_department ORDER BY attrition_rate_pct DESC;

-- Attrition by tenure.
SELECT * FROM vw_attrition_by_tenure ORDER BY tenure_band;

-- Attrition by salary band.
SELECT salary_band, COUNT(*) AS employee_count,
       SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END) AS leavers,
       ROUND(100 * SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END) / NULLIF(COUNT(*),0),2) AS attrition_rate_pct
FROM employees
GROUP BY salary_band
ORDER BY salary_band;

-- Check duplicate employee IDs (should return no rows).
SELECT employee_number, COUNT(*)
FROM employees
GROUP BY employee_number
HAVING COUNT(*) > 1;

-- Check missing or negative tenure.
SELECT
  SUM(CASE WHEN years_at_company IS NULL THEN 1 ELSE 0 END) AS missing_tenure,
  SUM(CASE WHEN years_at_company < 0 THEN 1 ELSE 0 END) AS negative_tenure
FROM employees;

-- Salary outlier review (do not delete without investigation).
SELECT employee_number, monthly_income, salary_band
FROM employees
WHERE monthly_income IS NULL OR salary_outlier_flag=1
ORDER BY monthly_income DESC;
