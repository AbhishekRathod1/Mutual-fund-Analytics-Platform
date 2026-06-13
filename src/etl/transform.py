from __future__ import annotations

import re
from datetime import datetime

import pandas as pd


def normalize_columns(frame: pd.DataFrame) -> pd.DataFrame:
    renamed = {
        column: re.sub(r"_+", "_", re.sub(r"[^0-9a-zA-Z]+", "_", column).strip("_").lower())
        for column in frame.columns
    }
    return frame.rename(columns=renamed)


def normalize_all(datasets: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    return {
        name: normalize_columns(frame.copy()) if not frame.empty else frame.copy()
        for name, frame in datasets.items()
    }


def add_nav_returns(nav_history: pd.DataFrame) -> pd.DataFrame:
    if nav_history.empty:
        return nav_history

    frame = nav_history.copy()
    date_col = "date" if "date" in frame.columns else "nav_date"
    if date_col not in frame.columns or "nav" not in frame.columns:
        return frame

    frame[date_col] = pd.to_datetime(frame[date_col], errors="coerce")
    frame = frame.sort_values(["amfi_code", date_col])
    frame["nav"] = pd.to_numeric(frame["nav"], errors="coerce")
    frame["nav"] = frame.groupby("amfi_code")["nav"].ffill()
    frame["daily_return"] = frame.groupby("amfi_code")["nav"].pct_change()
    return frame


def add_benchmark_returns(benchmark_indices: pd.DataFrame) -> pd.DataFrame:
    if benchmark_indices.empty:
        return benchmark_indices

    frame = benchmark_indices.copy()
    date_col = "date" if "date" in frame.columns else "index_date"
    index_col = "index_name" if "index_name" in frame.columns else "benchmark_name"
    close_col = "close" if "close" in frame.columns else "close_value"

    if date_col not in frame.columns or index_col not in frame.columns or close_col not in frame.columns:
        return frame

    frame[date_col] = pd.to_datetime(frame[date_col], errors="coerce")
    frame[close_col] = pd.to_numeric(frame[close_col], errors="coerce")
    frame = frame.sort_values([index_col, date_col])
    frame["benchmark_return"] = frame.groupby(index_col)[close_col].pct_change()
    return frame


def validate_amfi_codes(datasets: dict[str, pd.DataFrame]) -> dict[str, list[str]]:
    fund_master = datasets.get("fund_master", pd.DataFrame())
    if fund_master.empty or "amfi_code" not in fund_master.columns:
        return {}

    valid_codes = set(fund_master["amfi_code"].astype(str))
    invalid: dict[str, list[str]] = {}

    for name, frame in datasets.items():
        if name == "fund_master" or frame.empty or "amfi_code" not in frame.columns:
            continue
        observed = set(frame["amfi_code"].dropna().astype(str))
        unknown = sorted(observed - valid_codes)
        if unknown:
            invalid[name] = unknown

    return invalid


def build_date_dimension(*frames: pd.DataFrame) -> pd.DataFrame:
    dates: list[pd.Series] = []
    for frame in frames:
        if frame.empty:
            continue
        for column in ("date", "nav_date", "transaction_date", "month_end_date", "quarter_end_date"):
            if column in frame.columns:
                dates.append(pd.to_datetime(frame[column], errors="coerce"))

    if not dates:
        return pd.DataFrame()

    all_dates = pd.concat(dates).dropna().drop_duplicates().sort_values()
    dim = pd.DataFrame({"date": all_dates})
    dim["date_id"] = dim["date"].dt.strftime("%Y%m%d").astype(int)
    dim["year"] = dim["date"].dt.year
    dim["month"] = dim["date"].dt.month
    dim["quarter"] = dim["date"].dt.quarter
    dim["is_weekday"] = dim["date"].dt.weekday.lt(5).astype(int)
    return dim.drop_duplicates("date_id").sort_values("date_id")


def calculate_cagr(start_value: float, end_value: float, start_date: datetime, end_date: datetime) -> float | None:
    if start_value <= 0 or end_value <= 0:
        return None

    years = (end_date - start_date).days / 365.25
    if years <= 0:
        return None

    return (end_value / start_value) ** (1 / years) - 1


def transform_datasets(datasets: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    transformed = normalize_all(datasets)
    transformed["nav_history"] = add_nav_returns(transformed.get("nav_history", pd.DataFrame()))
    transformed["benchmark_indices"] = add_benchmark_returns(
        transformed.get("benchmark_indices", pd.DataFrame())
    )
    transformed["dim_date"] = build_date_dimension(*transformed.values())
    return transformed
