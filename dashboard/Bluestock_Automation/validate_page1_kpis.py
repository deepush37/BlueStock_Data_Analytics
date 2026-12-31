
from pathlib import Path
import csv

DATA = Path(r"D:\BlueStock_Data_Analytics\data\processed")

def read_csv(filename):
    with open(DATA / filename, encoding="cp1252", newline="") as f:
        return list(csv.DictReader(f))

# AUM
aum = read_csv("aum_by_fund_house.csv")
latest_aum_date = max(r["date"] for r in aum)
latest_aum = [r for r in aum if r["date"] == latest_aum_date]

total_aum = sum(float(r["aum_lakh_crore"]) for r in latest_aum)
total_schemes = sum(int(r["num_schemes"]) for r in latest_aum)

# SIP
sip = read_csv("monthly_sip_inflows.csv")
latest_sip_month = max(r["month"] for r in sip)
sip_value = sum(
    float(r["sip_inflow_crore"])
    for r in sip if r["month"] == latest_sip_month
)

# Folios
folios = read_csv("industry_folio_count.csv")
latest_folio_month = max(r["month"] for r in folios)
folio_value = sum(
    float(r["total_folios_crore"])
    for r in folios if r["month"] == latest_folio_month
)

print("\n========== PAGE 1 KPI VALIDATION ==========")
print(f"AUM reporting date : {latest_aum_date}")
print(f"Total AUM          : {total_aum:,.2f} Lakh Crore")
print(f"Total AUM          : {total_aum * 100:,.2f} Crore")
print(f"Total schemes      : {total_schemes:,}")
print(f"SIP latest month   : {latest_sip_month}")
print(f"SIP inflows        : {sip_value:,.2f} Crore")
print(f"Folios latest month: {latest_folio_month}")
print(f"Total folios       : {folio_value:,.2f} Crore")

print("\n========== TOP 10 AMC BY AUM ==========")
for row in sorted(
    latest_aum,
    key=lambda x: float(x["aum_lakh_crore"]),
    reverse=True
):
    print(
        f'{row["fund_house"]:<30} '
        f'{float(row["aum_lakh_crore"]):>10,.2f} Lakh Cr'
    )
