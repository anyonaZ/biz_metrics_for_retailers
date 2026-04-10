# src/forecasting/splitters.py


from __future__ import annotations

from typing import Tuple
import pandas as pd


def time_train_test_split(
    df: pd.DataFrame,
    date_col: str,
    test_size: float = 0.2,
    sort: bool = True,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Split a DataFrame into train and test sets by time order.

    No random split. No nonsense.
    """
    if date_col not in df.columns:
        raise KeyError(f"'{date_col}' not found in DataFrame")

    work_df = df.copy()

    work_df[date_col] = pd.to_datetime(work_df[date_col], errors="coerce")

    if sort:
        work_df = work_df.sort_values(date_col).reset_index(drop=True)

    n = len(work_df)
    if n == 0:
        return work_df.copy(), work_df.copy()

    split_idx = max(1, int(n * (1 - test_size)))

    train_df = work_df.iloc[:split_idx].copy()
    test_df = work_df.iloc[split_idx:].copy()

    return train_df, test_df


def time_split_by_date(
    df: pd.DataFrame,
    date_col: str,
    split_date: str,
    sort: bool = True,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Split using an explicit cutoff date.
    """
    if date_col not in df.columns:
        raise KeyError(f"'{date_col}' not found in DataFrame")

    work_df = df.copy()
    work_df[date_col] = pd.to_datetime(work_df[date_col], errors="coerce")
    split_dt = pd.to_datetime(split_date)

    if sort:
        work_df = work_df.sort_values(date_col).reset_index(drop=True)

    train_df = work_df[work_df[date_col] < split_dt].copy()
    test_df = work_df[work_df[date_col] >= split_dt].copy()

    return train_df, test_df