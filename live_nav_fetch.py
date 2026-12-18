
import requests
import pandas as pd
import os
import time

schemes = {
    "HDFC_Top100": "125497",
    "SBI_Bluechip": "119551",
    "ICICI_Bluechip": "120503",
    "Nippon_LargeCap": "118632",
    "Axis_Bluechip": "119092",
    "Kotak_Bluechip": "120841"
}

os.makedirs("data/raw", exist_ok=True)

for fund_name, scheme_code in schemes.items():

    print(f"\nFetching {fund_name}...")

    url = f"https://api.mfapi.in/mf/{scheme_code}"

    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        data = response.json()

        nav_df = pd.DataFrame(data["data"])

        # Add scheme details
        nav_df["scheme_code"] = scheme_code
        nav_df["fund_name"] = fund_name

        # Save as CSV
        filename = f"data/raw/{fund_name}_nav.csv"

        nav_df.to_csv(filename, index=False)

        print("Saved:", filename)
        print("Records:", len(nav_df))

    except Exception as e:
        print(f"Error fetching {fund_name}: {e}")

    time.sleep(0.5)

print("\nAll NAV fetching tasks completed!")
