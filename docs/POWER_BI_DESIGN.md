# Power BI dashboard design — PeoplePulse

## Page 1: HR Overview
Canvas: 16:9. Background #F5F7FB. Navy #17233C, teal #16A6A1, coral #F07867.
Top: title "PeoplePulse | Employee Attrition Overview" and subtitle "Workforce retention snapshot".
Left filter rail: Department, Gender, TenureBand slicers.
Top KPI cards: Total Employees, Employees Left, Attrition Rate, Average Tenure.
Middle row: Attrition Rate by Department (bar chart), Attrition Rate by Tenure Band (column chart).
Bottom row: Attrition Rate by Salary Band (column chart), Attrition by Gender (bar chart).
Add a small footnote: "Fictional static practice dataset; not a live company workforce feed."

## Page 2: Department Deep Dive
Slicers: Department, Gender.
Visuals: employee count and leavers by JobRole; attrition rate by JobRole; salary band x attrition rate matrix.
Enable drill-through from department chart to this page using Department.

## Data model
Use a simple star-style model:
- Employees: one row per employee; fact-like central table with employee-level attributes and measures.
- Department: unique department lookup, one-to-many to Employees.
For this small dataset, a single Employees table is also acceptable. If using Department lookup, create a 1:* relationship Department[Department] -> Employees[Department].

## Build steps
1. Get Data > Text/CSV > select data/processed/employees_clean.csv.
2. In Power Query, confirm data types; Attrition/Gender/Department as Text, income and tenure as Whole Number/Decimal.
3. Create the measures in measures.dax (Modeling > New measure).
4. Add the visuals listed above.
5. Add Department and Gender slicers; add TenureBand slicer if desired.
6. Format percentage visuals to 1 decimal place.
7. Save as power_bi/PeoplePulse_Attrition.pbix.

## Verification
Overall rate must equal Employees Left / Total Employees. Compare the card to the SQL overall KPI query. For the standard 1,470-row dataset the known benchmark is 237 leavers / 1,470 employees = about 16.1%. If your downloaded file differs, use its actual counts rather than forcing this benchmark.
