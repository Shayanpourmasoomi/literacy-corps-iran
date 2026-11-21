"""
Step 3: estimate the two models reported in the paper (Tables 2 and 4).

Input : data/final_dataset.csv
Output: results/main_models.txt

Model 1 (quantity vs. quality)
    Ratio_rt = a_r + b1 * GrowthLC_rt + b2 * Trend_t + e_rt
Model 2 (capacity bottleneck)
    GrowthHS_rt = a_r + b1 * GrowthPrimary_r,t-1 + b2 * Trend_t + e_rt

Each model is run with and without province fixed effects (a_r).
Estimator: OLS. Standard errors clustered by province (23 clusters).
Run from the repository root:  python code/03_main_models.py
"""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

df = pd.read_csv('data/final_dataset.csv').sort_values(['province', 'year'])
df['ratio'] = df['danesh_teacher_per_1000students']


def run(name, formula, needed):
    d = df.replace([np.inf, -np.inf], np.nan).dropna(subset=needed)
    m = smf.ols(formula, data=d).fit(cov_type='cluster',
                                     cov_kwds={'groups': d['province']})
    out = f"\n=== {name} ===\n{formula}\nN={len(d)}, clusters={d['province'].nunique()}, R2={m.rsquared:.3f}\n"
    for v in m.params.index:
        if 'C(' in v or v == 'Intercept':
            continue
        out += f"  {v}: coef={m.params[v]:.4f}  se={m.bse[v]:.4f}  p={m.pvalues[v]:.4f}\n"
    return out


m1 = ['ratio', 'danesh_students_growth', 'year_trend']
m2 = ['highschool_growth', 'primary_growth_lag1', 'year_trend']
results = ''
results += run('Model 1, no province FE', 'ratio ~ danesh_students_growth + year_trend', m1)
results += run('Model 1, province FE', 'ratio ~ danesh_students_growth + year_trend + C(province)', m1)
results += run('Model 2, no province FE', 'highschool_growth ~ primary_growth_lag1 + year_trend', m2)
results += run('Model 2, province FE', 'highschool_growth ~ primary_growth_lag1 + year_trend + C(province)', m2)

print(results)
with open('results/main_models.txt', 'w', encoding='utf-8') as f:
    f.write(results)
