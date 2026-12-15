# PeoplePulse — Employee Attrition Analysis

A beginner-friendly end-to-end HR analytics project using Python, Oracle SQL and Power BI, with a local Streamlit preview dashboard.

## What it answers
Which departments, tenure groups and salary bands have higher employee attrition, and how do patterns differ by gender?

## Dataset
Use the IBM HR Analytics Employee Attrition & Performance practice dataset (1,470 employee records, 35 original columns). The records are fictional/synthetic; do not describe the results as IBM's actual workforce. Dataset source page: https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset

Download the CSV from the source and put it in `data/raw/`. Do not rename any columns. Do not upload the raw dataset to GitHub unless you have checked the dataset's current licence/terms.

## KPI definitions
- Total Employees = number of employee records in the selected group.
- Employees Left = records where Attrition = Yes.
- Attrition Rate = Employees Left / Total Employees × 100.
- Average Tenure = average YearsAtCompany, excluding missing values.
- Department/Tenure/Salary Attrition Rate = leavers in that group / employees in that group × 100.

This is a static, undated snapshot. Do not claim monthly trends, annualised attrition, or causes. Salary is a numeric unit; the source does not specify currency.

## Project structure
- `python/clean_data.py`: cleaning, derived bands, outlier flags and quality report.
- `app.py`: interactive Streamlit dashboard preview.
- `sql/`: Oracle DDL, views and analysis queries.
- `power_bi/`: DAX measures.
- `docs/`: Power BI layout and ER diagram.

## Quick start (Windows)
See `SETUP.md` for exact install/run instructions.

## Expected benchmark
For the standard public version: 1,470 rows, 237 leavers, overall attrition about 16.1%. Always verify against the CSV you actually downloaded.

## Data quality policy
Missing tenure stays missing and is shown as Unknown; it is never silently converted to zero. Salary outliers are flagged using the IQR rule and retained for review, not automatically deleted. Duplicate employee numbers and invalid attrition values are reported.

## Limitations
This is a fictional practice dataset with no hire/exit dates. It cannot support time-series trends or claims about actual employers. Group differences are descriptive associations, not proof of causation.
