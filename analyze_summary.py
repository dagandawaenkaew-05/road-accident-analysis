"""Analyse the cleaned summary workbook and print the key findings used in the README.

Usage:
    python analyze_summary.py --input data/accident_province_summary.xlsx
"""
import argparse
import unicodedata

import pandas as pd


def nfkc(s):
    return unicodedata.normalize("NFKC", s)


def load(path):
    sheets = pd.read_excel(path, sheet_name=None)
    out = []
    for df in sheets.values():
        df.columns = [nfkc(c).strip() for c in df.columns]
        out.append(df)
    return out  # province, cause, vehicle


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="data/accident_province_summary.xlsx")
    ap.add_argument("--min-accidents", type=int, default=100,
                    help="ignore provinces with fewer accidents when ranking fatality rate")
    args = ap.parse_args()

    prov, cause, veh = load(args.input)
    inc = nfkc("จำนวนครั้งเกิดเหตุ")
    dead, inj = "ผู้เสียชีวิตรวม", "บาดเจ็บรวม"
    c_inj = "รวมบาดเจ็บ"
    pc, cc = "จังหวัด", "มูลเหตุสันนิษฐาน"

    total_inc, total_dead, total_inj = prov[inc].sum(), prov[dead].sum(), prov[inj].sum()
    print(f"Totals: accidents={total_inc:,} deaths={total_dead:,} injured={total_inj:,}")
    print(f"Deaths per 100 accidents: {total_dead / total_inc * 100:.1f}\n")

    prov = prov.assign(deaths_per_100=(prov[dead] / prov[inc] * 100).round(2))
    print("Top 5 provinces by accidents")
    print(prov.nlargest(5, inc)[[pc, inc, dead, inj]].to_string(index=False), "\n")
    print("Top 5 provinces by deaths")
    print(prov.nlargest(5, dead)[[pc, inc, dead]].to_string(index=False), "\n")
    print(f"Top 5 deaths per 100 accidents (provinces with >= {args.min_accidents} accidents)")
    big = prov[prov[inc] >= args.min_accidents]
    print(big.nlargest(5, "deaths_per_100")[[pc, inc, dead, "deaths_per_100"]].to_string(index=False), "\n")

    by_cause = cause.groupby(cc)[[inc, dead, c_inj]].sum().sort_values(inc, ascending=False)
    by_cause["share_of_accidents_%"] = (by_cause[inc] / total_inc * 100).round(1)
    by_cause["share_of_deaths_%"] = (by_cause[dead] / total_dead * 100).round(1)
    print("Top 5 presumed causes")
    print(by_cause.head(5).to_string(), "\n")

    vt = veh.drop(columns=pc).sum().sort_values(ascending=False)
    print("Vehicles involved by type")
    print(vt.to_string())
    print(f"Total {vt.sum():,} ({vt.sum() / total_inc:.2f} per accident)")
    zero = vt[vt == 0].index.tolist()
    if zero:
        print(f"WARNING: all-zero columns, check source data: {zero}")


if __name__ == "__main__":
    main()
