# FLASH Venture Intelligence MCP Tool Reference

Endpoint: `https://api.flash.zone/mcp` (Streamable HTTP, JSON-RPC 2.0, read-only)

## Shared Enums

- `stage`: `"pre_seed"` | `"seed"` | `"series_a"` | `"series_b"`
- `sector`: `"ai_infra"` | `"b2b_saas"` | `"fintech"` | `"dev_tools"` | `"deep_tech"` | `"consumer"` | `"marketplace"`
- `corridor`: `"US"` | `"JP"` | `"HK"` | `"IN"`

## 1. `simulate_runway_survival`

Required fields: `stage`, `sector`, `corridor`, `cash_usd`, `monthly_burn_usd`, `monthly_revenue_usd`, `monthly_growth_pct`.  
Optional: `reference_date` (`YYYY-MM-DD`).

```sh
flash-mcp call simulate_runway_survival '{
  "stage": "seed",
  "sector": "b2b_saas",
  "corridor": "US",
  "cash_usd": 1800000,
  "monthly_burn_usd": 110000,
  "monthly_revenue_usd": 45000,
  "monthly_growth_pct": 12,
  "reference_date": "2026-12-01"
}'
```

## 2. `benchmark_burn_decile`

Required fields: `stage`, `sector`, `corridor`, `burn_multiple`, `gross_margin_pct`, `nrr_pct`.

```sh
flash-mcp call benchmark_burn_decile '{
  "stage": "seed",
  "sector": "b2b_saas",
  "corridor": "US",
  "burn_multiple": 1.6,
  "gross_margin_pct": 78,
  "nrr_pct": 118
}'
```

## 3. `score_company_readiness`

Required fields: `stage`, `sector`, `corridor`.  
Optional fields: `cash_usd`, `monthly_burn_usd`, `monthly_revenue_usd`, `monthly_growth_pct`, `gross_margin_pct`, `nrr_pct`, `burn_multiple`, `headcount_fte`, `release_mttr_hours`, `founder_domain_years`, `has_audited_financials`, `has_board_reporting`, `reference_date`, `provenance` (map of field name to `"measured"` | `"stated"` | `"estimate"` | `"open"`).

```sh
flash-mcp call score_company_readiness '{
  "stage": "seed",
  "sector": "b2b_saas",
  "corridor": "US",
  "cash_usd": 1800000,
  "monthly_burn_usd": 110000,
  "monthly_revenue_usd": 45000,
  "monthly_growth_pct": 12,
  "gross_margin_pct": 78,
  "nrr_pct": 118,
  "burn_multiple": 1.6,
  "headcount_fte": 12,
  "founder_domain_years": 7,
  "has_audited_financials": false,
  "has_board_reporting": true,
  "provenance": {
    "cash_usd": "measured",
    "monthly_revenue_usd": "measured",
    "nrr_pct": "stated"
  }
}'
```
