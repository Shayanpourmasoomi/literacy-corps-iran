"""
Step 2: build the province x year analysis panel and the derived variables.

Input : panel_wide_real.csv  (wide version of panel_long_raw.csv after
        harmonising province names; not included, see README)
Output: data/final_dataset.csv

Units. School and teacher counts are raw counts, but every student table in the
yearbook is reported in thousands. Dividing teachers by students therefore
already gives teachers per 1,000 students. (An earlier version multiplied by
1,000 again; that scale error was caught before the final results.)
"""
import pandas as pd

df = pd.read_csv('panel_wide_real.csv').sort_values(['province', 'year'])

# Literacy Corps teachers per 1,000 Literacy Corps primary students
df['danesh_teacher_per_1000students'] = (
    df['teachers_sepahian_danesh'] / df['students_primary_danesh_only'])

# year-on-year growth rates within province
g = df.groupby('province')
df['danesh_students_growth'] = g['students_primary_danesh_only'].pct_change()
df['primary_total_students'] = df['students_primary_regular_and_danesh']
df['primary_growth'] = df.groupby('province')['primary_total_students'].pct_change()
df['highschool_growth'] = g['students_highschool_public'].pct_change()
df['primary_growth_lag1'] = df.groupby('province')['primary_growth'].shift(1)

# linear year trend (0 = academic year 1347/48 = 1968/69)
df['year_trend'] = df['year'] - 1347

df.to_csv('../data/final_dataset.csv', index=False, encoding='utf-8-sig')
print('Saved data/final_dataset.csv:', df.shape)
