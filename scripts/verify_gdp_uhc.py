"""Independent standard-library checks of the report's exported results.

Run after rendering: python scripts/verify_gdp_uhc.py
"""
import csv
import math
import statistics as stats
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'output/gdp_uhc'


def read(name):
    with (OUT / f'{name}.csv').open() as stream:
        return list(csv.DictReader(stream))


def close(a, b):
    assert math.isclose(float(a), float(b), rel_tol=1e-9, abs_tol=1e-9), (a, b)


def ranks(values):
    ordered = sorted(values)
    return [stats.mean(i + 1 for i, item in enumerate(ordered) if item == value)
            for value in values]


def main():
    panel = read('country_year_data')
    assert len(panel) == 120
    for row in read('correlations_by_year'):
        subset = [r for r in panel if r['year'] == row['year'] and r['gdp_current_usd'] and r['uhc']]
        gdp = [float(r['gdp_current_usd']) for r in subset]
        x = [math.log10(value) for value in gdp]
        y = [float(r['uhc']) for r in subset]
        assert len(subset) == int(row['n']) == 12
        close(row['pearson_gdp'], stats.correlation(gdp, y))
        close(row['pearson_log10_gdp'], stats.correlation(x, y))
        close(row['spearman'], stats.correlation(ranks(gdp), ranks(y)))
        slope, intercept = stats.linear_regression(x, y)
        close(row['slope_log10_gdp'], slope)
        close(row['intercept'], intercept)
        residuals = [b - (intercept + slope * a) for a, b in zip(x, y)]
        close(row['r_squared'], 1 - sum(r*r for r in residuals) /
              sum((v-stats.mean(y))**2 for v in y))
        close(sum(residuals), 0)
        exported = [r for r in read('residuals_by_year') if r['year'] == row['year']]
        for r in exported:
            predicted = intercept + slope * math.log10(float(r['gdp_current_usd']))
            close(r['fitted_uhc'], predicted)
            close(r['residual_points'], float(r['uhc']) - predicted)
            assert r['position'] == ('Above' if float(r['residual_points']) > 0 else 'Below')
    for row in read('income_group_statistics'):
        subset = [r for r in panel if r['year'] == row['year'] and
                  r['income_group'] == row['income_group']]
        assert len(subset) == int(row['n']) == 3
        for column, prefix in [('gdp_current_usd', 'gdp'), ('uhc', 'uhc')]:
            values = [float(r[column]) for r in subset]
            for suffix, function in [('mean', stats.mean), ('median', stats.median),
                                     ('sd', stats.stdev), ('min', min), ('max', max)]:
                close(row[f'{prefix}_{suffix}'], function(values))
    for filename, key in [('missing_by_year', 'year'), ('missing_by_country', 'country_code')]:
        for row in read(filename):
            subset = [r for r in panel if r[key] == row[key]]
            assert int(row['expected']) == len(subset)
            assert int(row['gdp_missing']) == sum(not r['gdp_current_usd'] for r in subset)
            assert int(row['uhc_missing']) == sum(not r['uhc'] for r in subset)
            assert int(row['paired']) == sum(bool(r['gdp_current_usd'] and r['uhc']) for r in subset)
    assert len(read('country_latest')) == 12
    assert {r['year'] for r in read('country_latest')} == {'2023'}
    print('Verified: 120 rows, 10 annual correlations/fits, 120 residuals, '
          '40 group summaries, and both missingness tables.')


if __name__ == '__main__':
    main()
