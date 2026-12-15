from pathlib import Path
import json
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

# Put the downloaded IBM HR CSV in data/raw and keep its original filename.
candidates = list(RAW.glob("*.csv"))
if not candidates:
    raise FileNotFoundError(
        "No CSV found. Download the IBM HR Attrition CSV and place it in data/raw/."
    )
df = pd.read_csv(candidates[0])
df.columns = [c.strip() for c in df.columns]

required = ["EmployeeNumber", "Attrition", "Department", "Gender",
            "YearsAtCompany", "MonthlyIncome"]
missing_cols = [c for c in required if c not in df.columns]
if missing_cols:
    raise ValueError(f"Dataset is missing required columns: {missing_cols}")

# Standardise text without inventing values.
for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].astype("string").str.strip()

# Convert numeric-looking columns safely.
for col in df.columns:
    if col not in ["Attrition", "Department", "Gender", "JobRole", "BusinessTravel",
                   "EducationField", "MaritalStatus", "OverTime", "WorkLifeBalance"]:
        converted = pd.to_numeric(df[col], errors="coerce")
        if converted.notna().sum() > 0:
            df[col] = converted

# Keep missing tenure missing; do NOT replace it with zero.
numeric_cols = df.select_dtypes(include=np.number).columns.tolist()
missing_report = df.isna().sum().rename("missing_count").to_frame()
missing_report["missing_percent"] = (missing_report["missing_count"] / len(df) * 100).round(2)

# Flag salary outliers using the IQR rule; retain them for analysis.
q1 = df["MonthlyIncome"].quantile(0.25)
q3 = df["MonthlyIncome"].quantile(0.75)
iqr = q3 - q1
low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
df["SalaryOutlierFlag"] = ((df["MonthlyIncome"] < low) | (df["MonthlyIncome"] > high)).fillna(False)

# Derived analytical bands. Missing tenure stays explicitly labelled.
def tenure_band(value):
    if pd.isna(value): return "Unknown"
    if value <= 1: return "0-1 years"
    if value <= 5: return "2-5 years"
    if value <= 10: return "6-10 years"
    return "11+ years"

df["TenureBand"] = df["YearsAtCompany"].apply(tenure_band)
df["SalaryBand"] = pd.cut(
    df["MonthlyIncome"],
    bins=[-np.inf, 3000, 5000, 8000, 12000, np.inf],
    labels=["Below 3k", "3k-5k", "5k-8k", "8k-12k", "12k+"]
).astype("string").fillna("Unknown")

# Data quality checks / warnings.
checks = {
    "source_file": candidates[0].name,
    "row_count": int(len(df)),
    "column_count": int(len(df.columns)),
    "duplicate_employee_numbers": int(df["EmployeeNumber"].duplicated().sum()),
    "missing_values_by_column": {k: int(v) for k, v in df.isna().sum().items()},
    "missing_tenure_rows": int(df["YearsAtCompany"].isna().sum()),
    "negative_tenure_rows": int((df["YearsAtCompany"] < 0).sum()),
    "salary_outlier_rows_iqr": int(df["SalaryOutlierFlag"].sum()),
    "invalid_attrition_values": sorted(
        [str(x) for x in df["Attrition"].dropna().unique() if x not in ["Yes", "No"]]
    ),
    "note": "Salary outliers are flagged, not deleted. Missing tenure is not imputed."
}
df.to_csv(OUT / "employees_clean.csv", index=False)
missing_report.to_csv(OUT / "missing_values_report.csv")
(OUT / "data_quality_report.json").write_text(json.dumps(checks, indent=2))
print("Cleaning complete.")
print(json.dumps(checks, indent=2))
print(f"Cleaned file: {OUT / 'employees_clean.csv'}")
