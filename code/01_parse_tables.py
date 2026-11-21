"""
Step 1: parse the province-by-year tables of the national education yearbook.

Input : raw_html/*.html  (one table per variable, Windows-1256 encoded HTML;
        not included in this repository, see README)
Output: panel_long_raw.csv  (long format: province x academic year x variable)

Each table reports one variable by province ("taghsimat-e keshvari") and
academic year. Year labels come in two styles, e.g. "48-47" and "48-1347";
both are mapped to (start_year, end_year) in the Iranian calendar.
"""
import re

import pandas as pd
from bs4 import BeautifulSoup


def parse_year_pair(label):
    """'48-47' or '48-1347' -> (start_year, end_year), both as 13xx integers."""
    label = label.strip()
    parts = re.split(r'[-–]', label)
    if len(parts) != 2:
        return None
    nums = []
    for p in parts:
        p = p.strip()
        if not p.isdigit():
            return None
        n = int(p)
        if n < 100:
            n += 1300
        nums.append(n)
    end_y, start_y = nums[0], nums[1]  # the first token is the end year
    if end_y - start_y != 1:
        start_y, end_y = min(nums), max(nums)
    return start_y, end_y


def clean_province(name):
    """Strip trailing dot leaders, extra spaces and footnote markers like (1)."""
    name = name.strip()
    name = re.sub(r'\.+$', '', name)
    name = re.sub(r'\s+', ' ', name)
    name = re.sub(r'\(\d+\)$', '', name).strip()
    return name.strip('.').strip()


def parse_province_year_table(path, varname):
    with open(path, 'rb') as f:
        text = f.read().decode('windows-1256', errors='replace')
    table = BeautifulSoup(text, 'html.parser').find('table')
    rows = table.find_all('tr')

    # first header cell is the row label; the rest are academic-year labels
    header_cells = [c.get_text(strip=True) for c in rows[0].find_all(['td', 'th'])]
    years = [parse_year_pair(y) for y in header_cells[1:]]

    records = []
    for r in rows[1:]:
        cells = [c.get_text(strip=True) for c in r.find_all(['td', 'th'])]
        if len(cells) < 2:
            continue
        province_raw = cells[0]
        province = clean_province(province_raw)
        if not province:
            continue
        for yr, val in zip(years, cells[1:]):
            if yr is None:
                continue
            v = val.replace(',', '').strip()
            # '-', empty cells and '000' (unit not yet established) are missing
            if v in ('', '-', '000', '0000'):
                num = None
            else:
                try:
                    num = int(v)
                except ValueError:
                    num = None
            records.append({'province_raw': province_raw, 'province': province,
                            'year_start': yr[0], 'year_end': yr[1],
                            'variable': varname, 'value': num})
    return pd.DataFrame(records)


if __name__ == '__main__':
    files = {
        'schools_primary_regular': 'raw_html/schools_primary_regular.html',
        'students_primary_regular': 'raw_html/students_primary_regular.html',
        'schools_primary_regular_and_danesh': 'raw_html/schools_primary_regular_and_danesh.html',
        'students_primary_regular_and_danesh': 'raw_html/students_primary_regular_and_danesh.html',
        'schools_primary_danesh_only': 'raw_html/schools_primary_danesh_only.html',
        'students_primary_danesh_only': 'raw_html/students_primary_danesh_only.html',
        'teachers_sepahian_danesh': 'raw_html/teachers_sepahian_danesh.html',
        'schools_highschool_public': 'raw_html/schools_highschool_public.html',
        'students_highschool_public': 'raw_html/students_highschool_public.html',
    }
    dfs = []
    for varname, path in files.items():
        df = parse_province_year_table(path, varname)
        print(varname, '->', df.shape, 'provinces:', df['province'].nunique(),
              'years:', sorted(df['year_start'].unique()))
        dfs.append(df)
    allrows = pd.concat(dfs, ignore_index=True)
    allrows.to_csv('panel_long_raw.csv', index=False, encoding='utf-8-sig')
    print('Total rows:', len(allrows))
