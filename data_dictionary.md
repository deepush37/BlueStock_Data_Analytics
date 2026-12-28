# BlueStock Mutual Fund Data Dictionary

## Project: Data Analytics Internship

## Dataset: aum_by_fund_house.csv

| Column | Data Type | Business Definition |
|---|---|---|
| date | str | Date associated with the record. |
| fund_house | str | Asset management company managing the fund. |
| aum_lakh_crore | float64 | Source dataset field; business definition to be confirmed. |
| aum_crore | int64 | Source dataset field; business definition to be confirmed. |
| num_schemes | int64 | Source dataset field; business definition to be confirmed. |

## Dataset: benchmark_indices.csv

| Column | Data Type | Business Definition |
|---|---|---|
| date | str | Date associated with the record. |
| index_name | str | Source dataset field; business definition to be confirmed. |
| close_value | float64 | Source dataset field; business definition to be confirmed. |

## Dataset: category_inflows.csv

| Column | Data Type | Business Definition |
|---|---|---|
| month | str | Source dataset field; business definition to be confirmed. |
| category | str | Main category of the mutual fund. |
| net_inflow_crore | float64 | Source dataset field; business definition to be confirmed. |

## Dataset: fund_master.csv

| Column | Data Type | Business Definition |
|---|---|---|
| amfi_code | int64 | Unique identifier for a mutual fund scheme. |
| fund_house | str | Asset management company managing the fund. |
| scheme_name | str | Name of the mutual fund scheme. |
| category | str | Main category of the mutual fund. |
| sub_category | str | Specific classification of the fund. |
| plan | str | Mutual fund plan type. |
| launch_date | str | Source dataset field; business definition to be confirmed. |
| benchmark | str | Source dataset field; business definition to be confirmed. |
| expense_ratio_pct | float64 | Fund expense ratio expressed as a percentage. |
| exit_load_pct | float64 | Source dataset field; business definition to be confirmed. |
| min_sip_amount | int64 | Source dataset field; business definition to be confirmed. |
| min_lumpsum_amount | int64 | Source dataset field; business definition to be confirmed. |
| fund_manager | str | Source dataset field; business definition to be confirmed. |
| risk_category | str | Risk classification of the mutual fund. |
| sebi_category_code | str | Source dataset field; business definition to be confirmed. |

## Dataset: industry_folio_count.csv

| Column | Data Type | Business Definition |
|---|---|---|
| month | str | Source dataset field; business definition to be confirmed. |
| total_folios_crore | float64 | Source dataset field; business definition to be confirmed. |
| equity_folios_crore | float64 | Source dataset field; business definition to be confirmed. |
| debt_folios_crore | float64 | Source dataset field; business definition to be confirmed. |
| hybrid_folios_crore | float64 | Source dataset field; business definition to be confirmed. |
| others_folios_crore | float64 | Source dataset field; business definition to be confirmed. |

## Dataset: investor_transactions.csv

| Column | Data Type | Business Definition |
|---|---|---|
| investor_id | str | Source dataset field; business definition to be confirmed. |
| transaction_date | str | Source dataset field; business definition to be confirmed. |
| amfi_code | int64 | Unique identifier for a mutual fund scheme. |
| transaction_type | str | Type of investor transaction. |
| amount_inr | int64 | Source dataset field; business definition to be confirmed. |
| state | str | State associated with the investor record. |
| city | str | Source dataset field; business definition to be confirmed. |
| city_tier | str | Source dataset field; business definition to be confirmed. |
| age_group | str | Source dataset field; business definition to be confirmed. |
| gender | str | Source dataset field; business definition to be confirmed. |
| annual_income_lakh | float64 | Source dataset field; business definition to be confirmed. |
| payment_mode | str | Source dataset field; business definition to be confirmed. |
| kyc_status | str | Investor KYC verification status. |
| invalid_transaction_type | bool | Source dataset field; business definition to be confirmed. |
| invalid_kyc | bool | Source dataset field; business definition to be confirmed. |

## Dataset: monthly_sip_inflows.csv

| Column | Data Type | Business Definition |
|---|---|---|
| month | str | Source dataset field; business definition to be confirmed. |
| sip_inflow_crore | int64 | Source dataset field; business definition to be confirmed. |
| active_sip_accounts_crore | float64 | Source dataset field; business definition to be confirmed. |
| new_sip_accounts_lakh | float64 | Source dataset field; business definition to be confirmed. |
| sip_aum_lakh_crore | float64 | Source dataset field; business definition to be confirmed. |
| yoy_growth_pct | float64 | Source dataset field; business definition to be confirmed. |

## Dataset: nav_history.csv

| Column | Data Type | Business Definition |
|---|---|---|
| amfi_code | int64 | Unique identifier for a mutual fund scheme. |
| date | str | Date associated with the record. |
| nav | float64 | Net Asset Value per mutual fund unit. |
| invalid_nav | bool | Source dataset field; business definition to be confirmed. |

## Dataset: portfolio_holdings.csv

| Column | Data Type | Business Definition |
|---|---|---|
| amfi_code | int64 | Unique identifier for a mutual fund scheme. |
| stock_symbol | str | Source dataset field; business definition to be confirmed. |
| stock_name | str | Source dataset field; business definition to be confirmed. |
| sector | str | Source dataset field; business definition to be confirmed. |
| weight_pct | float64 | Source dataset field; business definition to be confirmed. |
| market_value_cr | float64 | Source dataset field; business definition to be confirmed. |
| current_price_inr | float64 | Source dataset field; business definition to be confirmed. |
| portfolio_date | str | Source dataset field; business definition to be confirmed. |

## Dataset: scheme_performance.csv

| Column | Data Type | Business Definition |
|---|---|---|
| amfi_code | int64 | Unique identifier for a mutual fund scheme. |
| scheme_name | str | Name of the mutual fund scheme. |
| fund_house | str | Asset management company managing the fund. |
| category | str | Main category of the mutual fund. |
| plan | str | Mutual fund plan type. |
| return_1yr_pct | float64 | Source dataset field; business definition to be confirmed. |
| return_3yr_pct | float64 | Source dataset field; business definition to be confirmed. |
| return_5yr_pct | float64 | Source dataset field; business definition to be confirmed. |
| benchmark_3yr_pct | float64 | Source dataset field; business definition to be confirmed. |
| alpha | float64 | Source dataset field; business definition to be confirmed. |
| beta | float64 | Source dataset field; business definition to be confirmed. |
| sharpe_ratio | float64 | Source dataset field; business definition to be confirmed. |
| sortino_ratio | float64 | Source dataset field; business definition to be confirmed. |
| std_dev_ann_pct | float64 | Source dataset field; business definition to be confirmed. |
| max_drawdown_pct | float64 | Source dataset field; business definition to be confirmed. |
| aum_crore | int64 | Source dataset field; business definition to be confirmed. |
| expense_ratio_pct | float64 | Fund expense ratio expressed as a percentage. |
| morningstar_rating | int64 | Source dataset field; business definition to be confirmed. |
| risk_grade | str | Source dataset field; business definition to be confirmed. |
| return_1yr_pct_invalid | bool | Source dataset field; business definition to be confirmed. |
| return_3yr_pct_invalid | bool | Source dataset field; business definition to be confirmed. |
| return_5yr_pct_invalid | bool | Source dataset field; business definition to be confirmed. |
| expense_ratio_anomaly | bool | Source dataset field; business definition to be confirmed. |

