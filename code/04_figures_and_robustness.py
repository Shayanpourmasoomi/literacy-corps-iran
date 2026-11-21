"""
Step 4: figures for the paper and robustness checks for Model 2 (Table 3).

Input : data/final_dataset.csv
Output: paper/figures/fig1..fig4 (PDF), results/robustness.txt

Robustness for Model 2 (no province FE, linear trend, SEs clustered by province):
  (a) both growth rates winsorized at the 5th and 95th percentiles;
  (b) dropping Markazi (which then included Tehran) and Gilan.
Run from the repository root:  python code/04_figures_and_robustness.py
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy.stats.mstats import winsorize

FIG = 'paper/figures/'
df = pd.read_csv('data/final_dataset.csv').sort_values(['province', 'year'])
plt.rcParams.update({'font.size': 11, 'axes.grid': True, 'grid.alpha': 0.3})

years = sorted(df['year'].unique())
year_ticks = [f"{y}\n{y + 621}" for y in years]  # Iranian start year / Gregorian


def set_year_axis(ax):
    ax.set_xticks(years)
    ax.set_xticklabels(year_ticks, fontsize=9)
    ax.set_xlabel('Academic year (start year, Iranian / Gregorian)')


# ---------- Figure 1: national Literacy Corps share of primary schools ----------
nat = (df.groupby('year')['schools_primary_danesh_only'].sum()
       / df.groupby('year')['schools_primary_regular_and_danesh'].sum()).reset_index(name='share')

fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(nat['year'], nat['share'] * 100, marker='o', color='black')
set_year_axis(ax)
ax.set_ylabel('Literacy Corps share of primary schools (%)')
ax.set_title('National trend in the Literacy Corps school share')
fig.tight_layout()
fig.savefig(FIG + 'fig1_danesh_share_trend.pdf')
plt.close(fig)

# ---------- Figure 2: teacher-student ratio, mean across provinces +/- 1 SD ----------
df['ratio'] = df['teachers_sepahian_danesh'] / df['students_primary_danesh_only']  # per 1,000 (students in thousands)
r = df.replace([np.inf, -np.inf], np.nan).groupby('year')['ratio'].agg(['mean', 'std']).reset_index()

fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(r['year'], r['mean'], marker='o', color='black', label='Mean across provinces')
ax.fill_between(r['year'], r['mean'] - r['std'], r['mean'] + r['std'],
                alpha=0.15, color='gray', label='$\\pm$ 1 SD')
set_year_axis(ax)
ax.set_ylabel('Teachers per 1,000 Literacy Corps students')
ax.set_title('Teacher-student ratio in Literacy Corps schools')
ax.legend()
fig.tight_layout()
fig.savefig(FIG + 'fig2_ratio_trend.pdf')
plt.close(fig)

# ---------- Figure 3: Model 1 scatter ----------
df['danesh_students_growth'] = df.groupby('province')['students_primary_danesh_only'].pct_change()
d1 = df.replace([np.inf, -np.inf], np.nan).dropna(subset=['ratio', 'danesh_students_growth'])

fig, ax = plt.subplots(figsize=(6, 4.5))
ax.scatter(d1['danesh_students_growth'] * 100, d1['ratio'], alpha=0.6, color='black', s=25)
z = np.polyfit(d1['danesh_students_growth'], d1['ratio'], 1)
xs = np.linspace(d1['danesh_students_growth'].min(), d1['danesh_students_growth'].max(), 50)
ax.plot(xs * 100, np.polyval(z, xs), color='red', linewidth=1.5, label='Linear fit (all 153 obs.)')
# One province-year (Khuzestan 1349/50, +1,100%) squeezes everything else into a
# narrow band. It stays in the fit and in the regressions; only the axis is cut.
off = d1[d1['danesh_students_growth'] * 100 > 110]
ax.set_xlim(-50, 110)
for _, o in off.iterrows():
    ax.annotate(f"off scale: +{o['danesh_students_growth']*100:,.0f}%",
                xy=(108, o['ratio']), xytext=(55, o['ratio'] + 12), fontsize=8,
                arrowprops=dict(arrowstyle='->', color='gray'))
ax.set_xlabel('Growth of Literacy Corps enrollment (%)')
ax.set_ylabel('Teachers per 1,000 students')
ax.set_title('Model 1: enrollment growth and the teacher-student ratio')
ax.legend()
fig.tight_layout()
fig.savefig(FIG + 'fig3_model1_scatter.pdf')
plt.close(fig)

# ---------- Figure 4: Model 2 scatter ----------
df['primary_total_students'] = df['students_primary_regular_and_danesh']
df['primary_growth'] = df.groupby('province')['primary_total_students'].pct_change()
df['highschool_growth'] = df.groupby('province')['students_highschool_public'].pct_change()
df['primary_growth_lag1'] = df.groupby('province')['primary_growth'].shift(1)
d2 = df.replace([np.inf, -np.inf], np.nan).dropna(subset=['highschool_growth', 'primary_growth_lag1'])

fig, ax = plt.subplots(figsize=(6, 4.5))
ax.scatter(d2['primary_growth_lag1'] * 100, d2['highschool_growth'] * 100, alpha=0.6, color='black', s=25)
z2 = np.polyfit(d2['primary_growth_lag1'], d2['highschool_growth'], 1)
xs2 = np.linspace(d2['primary_growth_lag1'].min(), d2['primary_growth_lag1'].max(), 50)
ax.plot(xs2 * 100, np.polyval(z2, xs2) * 100, color='red', linewidth=1.5, label='Linear fit')
ax.set_xlabel('Primary enrollment growth, year t-1 (%)')
ax.set_ylabel('High school enrollment growth, year t (%)')
ax.set_title('Model 2: lagged primary growth and high school growth')
ax.legend()
fig.tight_layout()
fig.savefig(FIG + 'fig4_model2_scatter.pdf')
plt.close(fig)
print('Saved four figures to', FIG)

# ======================= Robustness for Model 2 =======================
d2 = d2.copy()
d2['year_trend'] = d2['year'] - 1347


def fit(data, y, x):
    m = smf.ols(f'{y} ~ {x} + year_trend', data=data).fit(
        cov_type='cluster', cov_kwds={'groups': data['province']})
    return m.params[x], m.bse[x], m.pvalues[x], len(data)


base = fit(d2, 'highschool_growth', 'primary_growth_lag1')

d2w = d2.copy()
d2w['primary_growth_lag1_w'] = winsorize(d2w['primary_growth_lag1'], limits=[0.05, 0.05])
d2w['highschool_growth_w'] = winsorize(d2w['highschool_growth'], limits=[0.05, 0.05])
wins = fit(d2w, 'highschool_growth_w', 'primary_growth_lag1_w')

excl = fit(d2[~d2['province'].isin(['مركزي', 'گيلان'])],  # Markazi, Gilan
           'highschool_growth', 'primary_growth_lag1')

lines = ['Robustness of Model 2 (high school enrollment growth)', '=' * 60]
for label, (c, s, p, n) in [('Baseline', base), ('Winsorized 5/95', wins),
                            ('Excluding Markazi and Gilan', excl)]:
    lines.append(f'{label:30s} coef={c:.4f}  se={s:.4f}  p={p:.4f}  N={n}')
print('\n'.join(lines))
with open('results/robustness.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines) + '\n')
