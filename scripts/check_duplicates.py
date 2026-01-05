from __future__ import annotations

from pathlib import Path

import pandas as pd


BRONZE_DIR = Path("data") / "bronze"
FILES = {
    "plans": BRONZE_DIR / "plans.csv",
    "customers": BRONZE_DIR / "customers.csv",
    "subscriptions": BRONZE_DIR / "subscriptions.csv",
    "usage_logs": BRONZE_DIR / "usage_logs.csv",
}

# "Key" columns you typically expect to be unique.
# Note: For usage logs, (subscription_id, usage_date) is only unique if you intend
# to generate at most one usage record per subscription per day.
KEY_CHECKS: dict[str, list[str]] = {
    "plans": ["plan_id"],
    "customers": ["customer_id"],
    "subscriptions": ["subscription_id"],
    "usage_logs": ["subscription_id", "usage_date"],
}


def _read_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(
            f"Missing file: {path.as_posix()}\n"
            f"Run the generator first: python scripts/data_generator.py"
        )
    return pd.read_csv(path)


def _print_sample_duplicate_keys(df: pd.DataFrame, keys: list[str], max_rows: int = 10) -> None:
    dup_df = df[df.duplicated(subset=keys, keep=False)].sort_values(keys)
    if dup_df.empty:
        return
    print(f"  Example duplicated keys (first {max_rows} rows):")
    print(dup_df[keys].head(max_rows).to_string(index=False))


def main() -> None:
    print(f"Checking duplicates in: {BRONZE_DIR.as_posix()}/")

    for name, path in FILES.items():
        df = _read_csv(path)

        exact_dups = int(df.duplicated().sum())
        key_cols = KEY_CHECKS[name]
        key_dups = int(df.duplicated(subset=key_cols).sum())

        print(f"\n{name} ({path.as_posix()}):")
        print(f"  Rows: {len(df):,}")
        print(f"  Exact duplicate rows: {exact_dups:,}")
        print(f"  Duplicate by key {key_cols}: {key_dups:,}")

        if key_dups > 0:
            _print_sample_duplicate_keys(df, key_cols)

    print("\nDone.")


if __name__ == "__main__":
    main()
