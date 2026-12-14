"""Tests for data loading, cleaning, filters, and dashboard calculations."""

from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from data_prep import (
    COUNTRY_CSV,
    REGION_CSV,
    COORDINATES_CSV,
    TECHNOLOGY_COLUMNS,
    WORLD_REGIONS,
    complete_share_cohort,
    country_year_coverage,
    filter_observations,
    format_percentage,
    gdp_share_complete_cases,
    load_country_coordinates,
    load_datasets,
    rank_countries,
    spherical_coordinates,
    technology_fingerprint,
    _read_csv,
)


class RenewableDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.bundle = load_datasets(COUNTRY_CSV, REGION_CSV)
        cls.country = cls.bundle.country

    def test_supplied_csv_files_load_with_expected_size_and_columns(self) -> None:
        self.assertTrue(Path(COUNTRY_CSV).is_file())
        self.assertTrue(Path(REGION_CSV).is_file())
        self.assertEqual(len(self.country), 17265)
        self.assertEqual(len(self.bundle.region), 6112)
        self.assertIn("renewables_share_elec", self.country.columns)
        self.assertNotIn("renewables_share_elec.1", self.country.columns)
        self.assertEqual(set(self.country.columns), set(self.bundle.region.columns))
        self.assertTrue(pd.api.types.is_integer_dtype(self.country["year"]))
        self.assertTrue(pd.api.types.is_numeric_dtype(self.country["gdp"]))
        self.assertEqual(
            sum(
                self.bundle.diagnostics["country"][
                    "invalid_numeric_conversions"
                ].values()
            ),
            0,
        )

    def test_invalid_numeric_value_is_missing_and_counted(self) -> None:
        with COUNTRY_CSV.open("r", encoding="utf-8-sig", newline="") as source:
            reader = csv.reader(source)
            headers = next(reader)
            first_row = next(reader)
        first_row[headers.index("population")] = "not-a-number"

        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_csv = Path(temporary_directory) / "invalid_value.csv"
            with temporary_csv.open("w", encoding="utf-8", newline="") as output:
                writer = csv.writer(output)
                writer.writerow(headers)
                writer.writerow(first_row)
            converted, diagnostics = _read_csv(temporary_csv)

        self.assertTrue(pd.isna(converted.loc[0, "population"]))
        self.assertEqual(
            diagnostics["invalid_numeric_conversions"]["population"], 1
        )

    def test_repeated_source_columns_were_identical_and_checked(self) -> None:
        for dataset in ("country", "region"):
            checks = self.bundle.diagnostics[dataset]["duplicate_column_checks"]
            self.assertEqual(
                checks,
                {
                    "renewables_share_energy": True,
                    "renewables_share_elec": True,
                    "renewables_electricity": True,
                },
            )
            self.assertEqual(
                self.bundle.diagnostics[dataset]["exact_duplicate_rows"], 0
            )
            self.assertEqual(
                self.bundle.diagnostics[dataset]["duplicate_country_year_rows"], 0
            )

    def test_year_and_country_filters_are_inclusive_and_do_not_fill_missing(self) -> None:
        filtered = filter_observations(
            self.country,
            countries=["United States"],
            year_range=(2000, 2002),
        )
        self.assertEqual(filtered["year"].astype(int).tolist(), [2000, 2001, 2002])
        original_missing = int(
            self.country.loc[
                self.country["country"] == "Afghanistan", "renewables_share_elec"
            ].isna().sum()
        )
        self.assertEqual(original_missing, 100)

    def test_value_filter_retains_only_observed_values(self) -> None:
        observed = filter_observations(
            self.country,
            year_range=(2022, 2022),
            value_column="renewables_share_elec",
        )
        self.assertTrue(observed["renewables_share_elec"].notna().all())
        self.assertEqual(observed["country"].nunique(), 212)

    def test_invalid_year_range_is_reported(self) -> None:
        with self.assertRaises(ValueError):
            filter_observations(self.country, year_range=(2023, 2022))

    def test_ranking_is_numeric_descending_and_ties_share_rank(self) -> None:
        sample = pd.DataFrame(
            {
                "country": ["Zulu", "Alpha", "Beta", "Missing"],
                "year": [2020] * 4,
                "renewables_share_elec": [80.0, 80.0, 15.0, pd.NA],
            }
        )
        ranked = rank_countries(sample, 2020, limit=5)
        self.assertEqual(ranked["country"].tolist(), ["Alpha", "Zulu", "Beta"])
        self.assertEqual(ranked["rank"].tolist(), [1, 1, 3])
        self.assertFalse(ranked["renewables_share_elec"].isna().any())

    def test_real_country_ranking_order_and_count(self) -> None:
        ranked = rank_countries(self.country, 2022, limit=5)
        expected = (
            self.country.loc[
                (self.country["year"] == 2022)
                & self.country["renewables_share_elec"].notna(),
                ["country", "renewables_share_elec"],
            ]
            .sort_values(
                ["renewables_share_elec", "country"],
                ascending=[False, True],
                kind="stable",
            )
            .head(5)
        )
        self.assertEqual(ranked["country"].tolist(), expected["country"].tolist())
        self.assertEqual(
            ranked["renewables_share_elec"].tolist(),
            expected["renewables_share_elec"].tolist(),
        )
        self.assertEqual(
            self.country.loc[
                (self.country["year"] == 2022)
                & self.country["renewables_share_elec"].notna(),
                "country",
            ].nunique(),
            212,
        )

    def test_gdp_scatter_uses_complete_cases_only(self) -> None:
        cases = gdp_share_complete_cases(self.country, 2022)
        self.assertTrue(cases["gdp"].notna().all())
        self.assertTrue(cases["renewables_share_elec"].notna().all())
        self.assertEqual(cases["country"].nunique(), len(cases))
        self.assertEqual(len(cases), 165)

    def test_missing_year_boundary_returns_empty(self) -> None:
        result = filter_observations(
            self.country,
            countries=["Afghanistan"],
            year_range=(1900, 1900),
            value_column="renewables_share_elec",
        )
        self.assertTrue(result.empty)
        self.assertTrue(filter_observations(self.country, countries=[]).empty)

    def test_percentage_display_does_not_rescale_value(self) -> None:
        self.assertEqual(format_percentage(19.334), "19.3%")
        self.assertEqual(format_percentage(None), "Not available")

    def test_country_and_region_rows_are_not_combined(self) -> None:
        self.assertEqual(len(self.country), 17265)
        self.assertEqual(len(self.bundle.region), 6112)
        self.assertEqual(self.bundle.diagnostics["region"]["entity_count"], 94)
        self.assertTrue(self.bundle.region["iso_code"].isna().all())

    def test_natural_earth_reference_matches_country_iso_codes(self) -> None:
        self.assertTrue(Path(COORDINATES_CSV).is_file())
        coordinates = load_country_coordinates()
        matched = set(self.country["iso_code"].dropna()) & set(coordinates["iso_code"])

        self.assertEqual(len(matched), 209)
        self.assertTrue(coordinates["region"].isin(WORLD_REGIONS).all())
        self.assertEqual(
            coordinates.loc[coordinates["iso_code"].isin(matched), "latitude"].between(
                -90, 90
            ).sum(),
            209,
        )

    def test_spherical_coordinates_follow_latitude_and_longitude(self) -> None:
        self.assertEqual(spherical_coordinates(0, 0), (1.0, 0.0, 0.0))
        north_pole = spherical_coordinates(90, 0)
        self.assertAlmostEqual(north_pole[0], 0.0)
        self.assertAlmostEqual(north_pole[1], 0.0)
        self.assertAlmostEqual(north_pole[2], 1.0)

    def test_complete_share_cohort_excludes_missing_country_years(self) -> None:
        sample = pd.DataFrame(
            {
                "country": ["A", "A", "A", "B", "B", "B"],
                "year": [2000, 2001, 2002, 2000, 2001, 2002],
                "renewables_share_elec": [1.0, 2.0, 3.0, 4.0, pd.NA, 6.0],
            }
        )

        result = complete_share_cohort(sample, 2000, 2002)

        self.assertEqual(result["country"].unique().tolist(), ["A"])
        self.assertEqual(result["year"].tolist(), [2000, 2001, 2002])
        with self.assertRaises(ValueError):
            complete_share_cohort(sample, 2002, 2000)

    def test_technology_fingerprint_uses_total_generation_denominator(self) -> None:
        columns = list(TECHNOLOGY_COLUMNS.values())
        sample = pd.DataFrame(
            [
                ["A", 2020, 10.0, 4.0, 2.0, pd.NA, 1.0],
                ["B", 2020, 0.0, 0.0, 0.0, 0.0, 0.0],
                ["C", 2020, pd.NA, 1.0, 1.0, 1.0, 1.0],
            ],
            columns=["country", "year", "renewables_electricity", *columns],
        )

        result = technology_fingerprint(sample, 2020, as_percentage=True)

        self.assertAlmostEqual(result.loc[0, "hydro_electricity"], 40.0)
        self.assertAlmostEqual(result.loc[0, "wind_electricity"], 20.0)
        self.assertTrue(pd.isna(result.loc[0, "solar_electricity"]))
        self.assertTrue(result.loc[result["country"] == "B", columns].isna().all().all())
        self.assertTrue(result.loc[result["country"] == "C", columns].isna().all().all())

    def test_technology_fingerprint_preserves_geographic_filters(self) -> None:
        sample = pd.DataFrame(
            {
                "country": ["A"],
                "year": [2020],
                "renewables_electricity": [10.0],
                **{column: [1.0] for column in TECHNOLOGY_COLUMNS.values()},
                "iso_code": ["AAA"],
                "region": ["Europe"],
            }
        )

        result = technology_fingerprint(sample, 2020)

        self.assertEqual(result.loc[0, "iso_code"], "AAA")
        self.assertEqual(result.loc[0, "region"], "Europe")

    def test_country_year_coverage_distinguishes_zero_from_missing(self) -> None:
        sample = pd.DataFrame(
            {
                "country": ["A", "A", "B", "B"],
                "year": [2020, 2021, 2020, 2021],
                "renewables_share_elec": [0.0, pd.NA, 25.0, 30.0],
            }
        )

        matrix = country_year_coverage(sample, ["A", "B"], 2020, 2021)

        self.assertEqual(matrix.to_numpy().tolist(), [[1, 0], [1, 1]])

    def test_expected_ember_region_series_exist_separately(self) -> None:
        expected = {
            "Africa (Ember)",
            "Asia (Ember)",
            "Europe (Ember)",
            "North America (Ember)",
            "Latin America and Caribbean (Ember)",
            "Oceania (Ember)",
        }
        available = set(self.bundle.region["country"].dropna())
        self.assertTrue(expected.issubset(available))


if __name__ == "__main__":
    unittest.main()
