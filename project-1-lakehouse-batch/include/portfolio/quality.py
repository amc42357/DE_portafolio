from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd
from great_expectations.dataset import PandasDataset

logger = logging.getLogger(__name__)


def _load_first_parquet(dir_path: Path) -> pd.DataFrame:
    files = sorted(dir_path.glob("*.parquet"))
    if not files:
        raise FileNotFoundError(f"No parquet under {dir_path}")
    return pd.read_parquet(files[0])


def validate_silver_mirror(base: Path, ds: str) -> None:
    """
    Runtime validations on curated Parquet (Great Expectations PandasDataset API).
    """
    root = base / f"dt={ds}"
    breweries = root / "breweries"
    countries = root / "dim_country"
    weather = root / "weather_obs"

    df_b = _load_first_parquet(breweries)
    ds_b = PandasDataset(df_b)
    ds_b.expect_column_values_to_not_be_null("brewery_id")
    ds_b.expect_column_values_to_be_unique("brewery_id")
    res_b = ds_b.validate()
    if not res_b.success:
        raise ValueError(f"Breweries expectations failed: {res_b.statistics}")

    df_c = _load_first_parquet(countries)
    ds_c = PandasDataset(df_c)
    ds_c.expect_column_values_to_not_be_null("cca2")
    ds_c.expect_column_values_to_be_unique("cca2")
    res_c = ds_c.validate()
    if not res_c.success:
        raise ValueError(f"Countries expectations failed: {res_c.statistics}")

    df_w = _load_first_parquet(weather)
    ds_w = PandasDataset(df_w)
    ds_w.expect_column_values_to_not_be_null("city")
    res_w = ds_w.validate()
    if not res_w.success:
        raise ValueError(f"Weather expectations failed: {res_w.statistics}")

    logger.info(
        "Great Expectations checks passed: breweries=%s countries=%s weather=%s",
        len(df_b),
        len(df_c),
        len(df_w),
    )
