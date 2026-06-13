from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import pandas as pd
import requests


DEFAULT_SCHEMES = {
    "hdfc_top_100": "125497",
    "sbi_bluechip": "119551",
    "icici_bluechip": "120503",
    "nippon_large_cap": "118632",
    "axis_bluechip": "119092",
    "kotak_bluechip": "120841",
}


def fetch_scheme_payload(code: str) -> dict[str, Any]:
    response = requests.get(f"https://api.mfapi.in/mf/{code}", timeout=30)
    response.raise_for_status()
    return response.json()


def payload_to_frame(code: str, payload: dict[str, Any]) -> pd.DataFrame:
    frame = pd.DataFrame(payload.get("data", []))
    if frame.empty:
        return frame

    frame["amfi_code"] = code
    frame["scheme_name"] = payload.get("meta", {}).get("scheme_name")
    frame["date"] = pd.to_datetime(frame["date"], format="%d-%m-%Y", errors="coerce")
    frame["nav"] = pd.to_numeric(frame["nav"], errors="coerce")
    return frame.sort_values("date")


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch historical NAV JSON from mfapi.in.")
    parser.add_argument("--out-dir", default="data/raw/mfapi", help="Output directory.")
    parser.add_argument("--scheme", action="append", help="Optional AMFI code to fetch. Can be repeated.")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    schemes = {f"scheme_{code}": code for code in args.scheme} if args.scheme else DEFAULT_SCHEMES
    combined: list[pd.DataFrame] = []

    for slug, code in schemes.items():
        payload = fetch_scheme_payload(code)
        (out_dir / f"{slug}_{code}.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

        frame = payload_to_frame(code, payload)
        if not frame.empty:
            frame.to_csv(out_dir / f"{slug}_{code}.csv", index=False)
            combined.append(frame)
        print(f"Fetched {slug} ({code}): {len(frame):,} NAV rows")

    if combined:
        pd.concat(combined, ignore_index=True).to_csv(out_dir / "baseline_nav_history.csv", index=False)


if __name__ == "__main__":
    main()
