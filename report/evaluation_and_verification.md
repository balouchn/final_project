# Evaluation and verification

## Test design

`tests.py` uses Python's `unittest` and the supplied local CSVs. It checks source file
loading and row counts, repeated-header verification, duplicate-record diagnostics,
inclusive filtering, preservation of missing values, numeric conversion, GDP/share
complete cases, ranking order and ties, percentage formatting, separate regional
data, coordinate coverage and spherical conversion, balanced race cohorts, fingerprint
denominators, and observed/missing country-year coverage.

## Numerical example

The test `test_real_country_ranking_order_and_count` independently filters the raw
prepared country table to year 2022 and nonmissing `renewables_share_elec`, counts
distinct countries, and sorts values descending with country name as a stable
secondary sort. The expected valid-country count is **212**. The `rank_countries`
helper is then compared to the independently sorted first five country/value pairs.
This is a reproducible numerical check against the actual CSV, not a manually entered
ranking.

The GDP scatter test checks that the selected year's output includes only complete
records. The expected number is **165** country observations in 2022 based on the
supplied CSV.

## Boundary case

The missing-share boundary test requests Afghanistan in 1900 with a nonmissing
renewable electricity share. That measure begins in 1985 in this file, so the
expected output is an empty DataFrame. The test confirms that an unavailable value is
not replaced with zero.

Another boundary check rejects a reversed start/end year range rather than quietly
returning confusing results.

## Test execution

Run from the project root:

```powershell
python -m unittest -v
```

The test run completed **19 tests successfully**:

```text
Ran 19 tests
OK
```

The Streamlit `AppTest` smoke check rendered all ten view headings, the data-notes
section and 13 Plotly charts without exceptions. This verifies app execution, not
every browser-side animation or visual detail; inspect the running dashboard before
submission.

## Data and visualization safeguards

- Duplicate column copies are retained only after exact equality verification.
- No observations are imputed, interpolated or automatically deleted.
- Country and regional records remain separate.
- The original map uses source three-character codes; the added 3D globe uses Natural
  Earth label points and omits the 11 entities without matched coordinates.
- Country rankings exclude missing values and report the valid count.
- GDP uses complete cases for the selected year and makes no causal claim.
- Generation technologies are separate TWh lines, not a stacked total.
- Coverage cells indicate whether a source value is present; zero remains observed.
- The animated race uses a balanced cohort observed in every selected year and ranks
  renewable share, not generation.
- Fingerprint percentages use total renewable generation as the denominator; missing
  component values remain missing.
- Transition-gap boxplots and coverage use country observations; regional trends use
  the separate pre-aggregated regional file.
- Share percentages and generation TWh are separate views with separate units.
- The 2025 share count is sparse relative to earlier recent years and is explicitly
  called out in the app.

## Limitations and unsupported comparisons

- The original Kaggle CSV snapshot's exact version is unknown. Codebook alignment is
  supported by variable names and units, but the exact processing snapshot is not
  independently established.
- ISO-3 codes may not resolve for every country in Plotly's built-in map.
- The 3D globe uses Natural Earth representative label points rather than country
  polygons or centroids; 11 dataset entities have no matched coordinate record.
- Country boundaries, historical names and political changes complicate long-term
  comparisons.
- Regional labels include overlapping or source-specific aggregates; the dashboard
  does not attempt to aggregate them.
- Technology component data has uneven coverage. No totals are inferred from missing
  components.
- GDP and energy data are not available on matching coverage for every entity-year.
- Streamlit interactivity and numerical behavior are testable here; visual rendering
  should also be manually checked in the student's local browser before submission.
