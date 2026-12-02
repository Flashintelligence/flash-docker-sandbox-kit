---
name: flash-venture-intelligence
description: Query the public read-only FLASH Venture Intelligence Remote MCP server (https://api.flash.zone/mcp) for deterministic startup runway survival, peer burn-multiple deciles, and CAMP x RALT readiness scoring.
---

# FLASH Venture Intelligence

Use this skill whenever analyzing startup runway, burn efficiency, peer benchmarks,
or institutional capital readiness inside a Docker Sandbox.

## Connection details

- **Remote MCP URL:** `https://api.flash.zone/mcp` (Streamable HTTP, JSON-RPC 2.0)
- **Official MCP Registry ID:** `io.github.Flashintelligence/flash-venture-intelligence`
- **Authentication:** None required (public read-only deterministic tools)
- **Portable client config:** `/home/agent/.flash-intelligence/mcp.json`
- **Shell fallback CLI:** `/usr/local/bin/flash-mcp`

## Tools

See [references/tools.md](references/tools.md) for exact parameter enums and
request templates.

1. `simulate_runway_survival` — Deterministic 12/18/24-month survival
   probabilities, zero-cash date, burn multiple, 1,000-path fixed-seed Monte
   Carlo runway confidence bands, and failure-mode decomposition.
2. `benchmark_burn_decile` — Stage x sector x corridor peer calibration for
   `burn_multiple`, `gross_margin_pct`, and `nrr_pct`, returning continuous
   percentiles, `D1`–`D10` deciles, and efficiency tier.
3. `score_company_readiness` — Structured CAMP x RALT capital-readiness scoring
   with explicit input provenance (`measured`, `stated`, `estimate`, `open`) and
   diligence readiness bands.

## Operating discipline

1. **Preserve provenance honestly:** When calling `score_company_readiness`,
   label each input accurately in `provenance` (`measured` for verified records,
   `stated` for founder-reported metrics, `estimate` for projections, `open` for
   unknowns). Never upgrade `stated` metrics to `measured` without primary
   evidence.
2. **Use exact enum values:**
   - `stage`: `pre_seed`, `seed`, `series_a`, `series_b`
   - `sector`: `ai_infra`, `b2b_saas`, `fintech`, `dev_tools`, `deep_tech`, `consumer`, `marketplace`
   - `corridor`: `US`, `JP`, `HK`, `IN`
3. **Verify connectivity quickly:** Run `flash-mcp ping` if an MCP call fails
   to distinguish transport issues from input validation errors.
4. **Never transmit secrets:** The endpoint is public and read-only; pass only
   the numeric/categorical financial and operating inputs defined in the schema.
