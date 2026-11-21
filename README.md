# From Primary School to High School: The Literacy Corps in Iran, 1968–1976

Data and code for my paper on the Literacy Corps (*Sepah-e Danesh*), the program
that sent conscripts to teach in Iranian villages from 1963 onward. Using a panel
of 23 provinces built from the national education yearbooks (school years 1968/69
to 1975/76, or 1347/48 to 1354/55 in the Iranian calendar), I ask two questions:

1. **Quantity vs. quality.** Did provinces where the Corps grew faster end up with
   fewer teachers per student? *No relationship in the data; the ratio fell at a
   similar pace everywhere.*
2. **Capacity bottleneck.** Did high schools fall behind the growing primary
   cohorts? *No. Primary growth in year t−1 goes together with faster high school
   growth in year t (coefficient 1.7–2.4, p < 0.01), which I read as provinces
   investing in both levels at once.*

📄 **Paper:** [`paper/literacy_corps_iran.pdf`](paper/literacy_corps_iran.pdf)

## Repository layout

```
data/
  final_dataset.csv        province x school-year panel used in the paper (183 rows)
  province_names.csv       Persian province names -> English
code/
  01_parse_tables.py       parse the yearbook HTML tables (needs raw files, see below)
  02_build_panel.py        derived variables -> data/final_dataset.csv
  03_main_models.py        Models 1 and 2 (Tables 2 and 4)  -> results/main_models.txt
  04_figures_and_robustness.py  Figures 1–4 and Table 3     -> paper/figures/, results/robustness.txt
results/                   text output of steps 3 and 4
paper/                     LaTeX source, figures and PDF
```

## Reproducing the results

```bash
pip install -r requirements.txt
python code/03_main_models.py
python code/04_figures_and_robustness.py
```

Run both from the repository root. They only need `data/final_dataset.csv`.

Steps 1 and 2 document how the panel was built from the original yearbook tables
(HTML files in Windows-1256 encoding). Those raw files are not included here, so
the scripts are kept for transparency rather than as a one-click pipeline.

## Specification

| | Model 1 (quality) | Model 2 (bottleneck) |
|---|---|---|
| Outcome | Corps teachers per 1,000 Corps primary students | Growth of public high school enrollment, year t |
| Main regressor | Growth of Corps primary enrollment, year t | Growth of total primary enrollment, year t−1 |
| Controls | Linear year trend; with and without province FE | Linear year trend; with and without province FE |
| Sample | 153 province-years, 23 provinces | 91 province-years, 23 provinces |
| Estimator | OLS, SEs clustered by province | OLS, SEs clustered by province |

Robustness for Model 2: growth rates winsorized at the 5th/95th percentiles, and
dropping Markazi (which then included Tehran) and Gilan.

## Data notes

- Unit of observation: province × school year. Province names in the data are in
  Persian; `data/province_names.csv` gives English names. Provinces follow the
  23-province division of the time, not today's 31.
- **Student counts are in thousands**; school and teacher counts are raw counts.
  So `teachers_sepahian_danesh / students_primary_danesh_only` is already teachers
  per 1,000 students.
- `year` is the start year of the school year in the Iranian calendar
  (1347 = 1968/69). `year_trend` = `year` − 1347.
- Regular primary students in Gilan, 1347/48 (1,544 thousand), is almost certainly
  a typo in the source. That variable is not used in the models.

## Main variables in `final_dataset.csv`

| Column | Meaning |
|---|---|
| `schools_primary_regular`, `students_primary_regular` | regular primary schools / students |
| `schools_primary_danesh_only`, `students_primary_danesh_only` | Literacy Corps primary schools / students |
| `schools_primary_regular_and_danesh`, `students_primary_regular_and_danesh` | all primary schools / students |
| `teachers_sepahian_danesh` | Literacy Corps members sent to villages |
| `schools_highschool_public`, `students_highschool_public` | public high schools / students |
| `danesh_teacher_per_1000students` | Corps teachers per 1,000 Corps students |
| `danesh_students_growth`, `primary_growth`, `highschool_growth` | year-on-year growth within province |
| `primary_growth_lag1` | `primary_growth` lagged one year |

## Citation

Pourmasoomi, S. (2026). *From Primary School to High School: The Literacy Corps and
Provincial Investment in Education in Iran, 1968–1976.* Working paper, Sharif
University of Technology.
