# Data model diagram

```mermaid
erDiagram
    DEPARTMENTS ||--o{ EMPLOYEES : contains
    DEPARTMENTS {
        number department_id PK
        string department_name
    }
    EMPLOYEES {
        number employee_number PK
        number department_id FK
        string attrition
        string gender
        number monthly_income
        number years_at_company
        string salary_band
        string tenure_band
    }
```

Employees is the central employee-level table. Departments is a lookup dimension.
