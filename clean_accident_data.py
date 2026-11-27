"""Clean raw road-accident records and build the three summary tables used by Power BI.

Usage:
    python clean_accident_data.py --input "accident 2024.xlsx" --sheet Sheet1 \
        --output accident_province_summary.xlsx

Reconstructed from the project slides (the original script was lost).
"""
import argparse
import unicodedata
from pathlib import Path

import pandas as pd

def nfkc(text):
    """Thai 'sara am' can be stored as one character or as two (\u0e4d + \u0e32).
    NFKC makes every spelling identical, so column names always match."""
    return unicodedata.normalize("NFKC", text) if isinstance(text, str) else text


# Column names expected in the raw file (normalised with nfkc to match any spelling)
COL_YEAR = nfkc("ปีที่เกิดเหตุ")
COL_PROVINCE = nfkc("จังหวัด")
COL_CAUSE = nfkc("มูลเหตุสันนิษฐาน")
COL_DEATHS = nfkc("จำนวนผู้เสียชีวิต")
COL_SEVERE = nfkc("จำนวนผู้บาดเจ็บสาหัส")
COL_MINOR = nfkc("จำนวนผู้บาดเจ็บเล็ก")
COL_INJURED = nfkc("รวมจำนวนผู้บาดเจ็บ")

VEHICLE_COLS = [nfkc(c) for c in [
    "รถจักรยานยนต์", "รถสามล้อเครื่อง", "รถยนต์นั่งส่วนบุคคล", "รถตู้",
    "รถปิคอัพโดยสาร", "รถโดยสารมากกว่า4ล้อ", "รถปิคอัพบรรทุก4ล้อ",
    "รถบรรทุก6ล้อ", "รถบรรทุกไม่เกิน10ล้อ", "รถบรรทุกมากกว่า10ล้อ",
    "รถอีแต๋น", "อื่นๆ", "คนเดินเท้า",
]]
INCIDENTS = "จำนวนครั้งเกิดเหตุ"  # output column name
NUM_COLS = [COL_DEATHS, COL_SEVERE, COL_MINOR, COL_INJURED] + VEHICLE_COLS


def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [nfkc(c).strip() for c in df.columns]

    missing = [c for c in [COL_YEAR, COL_PROVINCE, COL_CAUSE] + NUM_COLS if c not in df.columns]
    if missing:
        raise KeyError(f"Columns not found in input file: {missing}")

    # Numeric columns: coerce non-numeric text to NaN, then fill with 0
    df[NUM_COLS] = df[NUM_COLS].apply(pd.to_numeric, errors="coerce").fillna(0)

    # Text columns: fill missing with "unknown" and normalise spelling
    df[COL_PROVINCE] = df[COL_PROVINCE].fillna("ไม่ทราบจังหวัด").map(nfkc).str.strip()
    df[COL_CAUSE] = df[COL_CAUSE].fillna("ไม่ทราบ").map(nfkc).str.strip()
    return df


def summarise(df: pd.DataFrame):
    # Output names are passed as dict keys (not keyword names) because Python
    # NFKC-normalises identifiers, which would silently change the Thai spelling.
    by_province = df.groupby(COL_PROVINCE).agg(**{
        INCIDENTS: (COL_YEAR, "count"),
        "ผู้เสียชีวิตรวม": (COL_DEATHS, "sum"),
        "บาดเจ็บสาหัสรวม": (COL_SEVERE, "sum"),
        "บาดเจ็บเล็กรวม": (COL_MINOR, "sum"),
        "บาดเจ็บรวม": (COL_INJURED, "sum"),
    }).reset_index()

    by_cause = df.groupby([COL_PROVINCE, COL_CAUSE]).agg(**{
        INCIDENTS: (COL_YEAR, "count"),
        "ผู้เสียชีวิตรวม": (COL_DEATHS, "sum"),
        "รวมบาดเจ็บ": (COL_INJURED, "sum"),
    }).reset_index()

    by_vehicle = df.groupby(COL_PROVINCE)[VEHICLE_COLS].sum().reset_index()
    return by_province, by_cause, by_vehicle


def sanity_check(by_province, by_cause, by_vehicle):
    """Cheap consistency checks so a silent grouping mistake is caught early."""
    a = by_province[INCIDENTS].sum()
    b = by_cause[INCIDENTS].sum()
    assert a == b, f"Incident totals differ: province={a}, cause={b}"
    assert by_province["ผู้เสียชีวิตรวม"].sum() == by_cause["ผู้เสียชีวิตรวม"].sum()
    assert set(by_province[COL_PROVINCE]) == set(by_vehicle[COL_PROVINCE])
    zero_cols = [c for c in VEHICLE_COLS if by_vehicle[c].sum() == 0]
    if zero_cols:
        print(f"WARNING: vehicle columns that are all zero (check raw data): {zero_cols}")
    print(f"Incidents: {a:,} | Deaths: {by_province['ผู้เสียชีวิตรวม'].sum():,} "
          f"| Injured: {by_province['บาดเจ็บรวม'].sum():,}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", default="accident 2024.xlsx")
    ap.add_argument("--sheet", default="Sheet1")
    ap.add_argument("--output", default="accident_province_summary.xlsx")
    args = ap.parse_args()

    df = clean(pd.read_excel(args.input, sheet_name=args.sheet))
    by_province, by_cause, by_vehicle = summarise(df)
    sanity_check(by_province, by_cause, by_vehicle)

    with pd.ExcelWriter(args.output) as writer:
        by_province.to_excel(writer, sheet_name="สรุปจังหวัด", index=False)
        by_cause.to_excel(writer, sheet_name="สรุปจังหวัด+สาเหตุ", index=False)
        by_vehicle.to_excel(writer, sheet_name="สรุปจังหวัด+ประเภทรถ", index=False)
    print(f"Saved {Path(args.output).resolve()}")


if __name__ == "__main__":
    main()
