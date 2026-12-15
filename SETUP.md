# Install and run — Windows beginner guide

## Install these (in this order)
1. **Python 3.11 or 3.12** from https://www.python.org/downloads/ . During setup tick **Add Python to PATH**.
2. **Visual Studio Code** from https://code.visualstudio.com/ .
3. **Power BI Desktop** from Microsoft Store or https://powerbi.microsoft.com/desktop/ . (Windows desktop app.)
4. **Oracle SQL Developer** from https://www.oracle.com/database/sqldeveloper/ . You need access to an Oracle database/schema from your college or instructor. SQL Developer is the client; it is not the database server.
5. Optional later: **Git** from https://git-scm.com/downloads/ for GitHub publishing.

You do NOT need to install Anaconda, MySQL, XAMPP, Java separately for this starter project, or any machine-learning package.

## Step 1 — Open the project
Extract the ZIP. In VS Code choose File > Open Folder and select `employee_attrition_project`.

## Step 2 — Download the dataset
Open the Kaggle dataset page in README. Download the CSV after signing in if Kaggle asks. Put the CSV inside `data/raw/`. The folder should look like:
`data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv`

Do not open and resave it in Excel; keep the original CSV.

## Step 3 — Create Python environment
In VS Code: Terminal > New Terminal. Run these commands one at a time:

```powershell
py -3.11 -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run this once in that terminal:
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
Then activate again.

## Step 4 — Clean the data
Run:
`python python/clean_data.py`

You should see "Cleaning complete." and files should appear in `data/processed/`.

## Step 5 — Launch the working preview dashboard
Run:
`streamlit run app.py`

A browser tab opens. Use Department, Gender and Tenure filters on the left. To stop it, click the terminal and press Ctrl+C.

## Step 6 — Oracle SQL
Open Oracle SQL Developer and connect using the database username/password/service details supplied by your college or instructor.
1. Open `sql/01_schema.sql` and run it (F5).
2. Import `data/processed/employees_clean.csv` into `EMPLOYEES` using SQL Developer's table import wizard. Because the schema has a separate DEPARTMENTS table, insert department names first:
   `INSERT INTO departments (department_name) SELECT DISTINCT department FROM your_staging_table;`
   Easiest beginner route: create a staging table matching the cleaned CSV columns, import the CSV to staging, then insert into DEPARTMENTS and EMPLOYEES using the column mapping. Ask your instructor for Oracle credentials and permission to create tables.
3. Run `sql/02_queries.sql` and compare the overall rate with Python/Power BI.

If you do not have Oracle credentials yet, finish Python + Streamlit + Power BI first; do not install a local Oracle server just for this assignment.

## Step 7 — Power BI
1. Open Power BI Desktop > Get Data > Text/CSV.
2. Select `data/processed/employees_clean.csv`.
3. Load it. Create measures from `power_bi/measures.dax`.
4. Follow `docs/POWER_BI_DESIGN.md` to build Page 1 and Page 2.
5. Save the report as `power_bi/PeoplePulse_Attrition.pbix`.

## Step 8 — GitHub (after it works)
Create a GitHub account, install Git, then in VS Code Source Control initialise a repository. Check `.gitignore` before committing. Do not commit raw or processed employee-level CSV files. Commit scripts, SQL, docs, screenshots and README.

## What your final submission should contain
- Problem statement + KPI definitions: README
- ER/star schema: docs/ER_DIAGRAM.md + Power BI model
- Python cleaning script: python/clean_data.py
- Oracle DDL/load/queries/views: sql/
- Power BI dashboard: power_bi/PeoplePulse_Attrition.pbix (you create this in Power BI Desktop)
- Data quality report: generated in data/processed/
- Insights summary: add your actual chart-backed findings to README after running it
- GitHub repository + 2–3 minute demo video

Important: a `.pbix` is a Power BI Desktop file. This starter pack gives you the design and measures, but you must open Power BI Desktop and save the finished `.pbix` yourself.
