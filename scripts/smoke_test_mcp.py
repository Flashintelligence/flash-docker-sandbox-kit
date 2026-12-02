#!/usr/bin/env python3
"""Live smoke test for the public read-only FLASH Venture Intelligence MCP endpoint.

Verifies HTTP 200 responses for:
  1. initialize handshake (protocolVersion 2025-03-26)
  2. tools/list (exact 3 read-only tools)
  3. tools/call for simulate_runway_survival, benchmark_burn_decile, and score_company_readiness

Uses only the Python 3 standard library.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

MCP_URL = os.environ.get("FLASH_MCP_URL", "https://api.flash.zone/mcp")
EXPECTED_TOOLS = {
    "simulate_runway_survival",
    "benchmark_burn_decile",
    "score_company_readiness",
}


def rpc_call(method: str, params: dict, req_id: int) -> dict:
    payload = json.dumps({
        "jsonrpc": "2.0",
        "id": req_id,
        "method": method,
        "params": params,
    }).encode("utf-8")
    req = urllib.request.Request(
        MCP_URL,
        data=payload,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": "flash-docker-sandbox-kit-smoke/1.0.0",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        if resp.status != 200:
            raise AssertionError(f"{method} returned HTTP {resp.status}, expected 200")
        raw = resp.read().decode("utf-8")
    data = json.loads(raw)
    if "error" in data:
        raise AssertionError(f"{method} returned JSON-RPC error: {data['error']}")
    return data["result"]


def main() -> int:
    print(f"Testing live FLASH Remote MCP endpoint: {MCP_URL}")

    # 1. initialize
    init_res = rpc_call(
        "initialize",
        {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {"name": "flash-docker-sandbox-kit", "version": "1.0.0"},
        },
        req_id=1,
    )
    server_info = init_res.get("serverInfo", {})
    assert server_info.get("name") == "flash-venture-intelligence-mcp", f"Unexpected serverInfo: {server_info}"
    print(f"  [PASS] initialize -> {server_info.get('name')} v{server_info.get('version')} (protocol {init_res.get('protocolVersion')})")

    # 2. tools/list
    tools_res = rpc_call("tools/list", {}, req_id=2)
    tools = tools_res.get("tools", [])
    tool_names = {t["name"] for t in tools}
    assert tool_names == EXPECTED_TOOLS, f"Expected tools {sorted(EXPECTED_TOOLS)}, got {sorted(tool_names)}"
    for t in tools:
        ann = t.get("annotations", {})
        assert ann.get("readOnlyHint") is True, f"Tool {t['name']} missing readOnlyHint=true"
        assert ann.get("destructiveHint") is False, f"Tool {t['name']} destructiveHint != false"
    print(f"  [PASS] tools/list -> {len(tools)} verified read-only tools: {', '.join(sorted(tool_names))}")

    # 3. tools/call across all 3 read-only tools
    samples = [
        (
            "simulate_runway_survival",
            {
                "stage": "seed",
                "sector": "b2b_saas",
                "corridor": "US",
                "cash_usd": 1800000,
                "monthly_burn_usd": 110000,
                "monthly_revenue_usd": 45000,
                "monthly_growth_pct": 12,
                "reference_date": "2026-12-01",
            },
        ),
        (
            "benchmark_burn_decile",
            {
                "stage": "seed",
                "sector": "b2b_saas",
                "corridor": "US",
                "burn_multiple": 1.6,
                "gross_margin_pct": 78,
                "nrr_pct": 118,
            },
        ),
        (
            "score_company_readiness",
            {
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
                "has_audited_financials": False,
                "has_board_reporting": True,
                "provenance": {
                    "cash_usd": "measured",
                    "monthly_revenue_usd": "measured",
                    "nrr_pct": "stated",
                },
            },
        ),
    ]

    for idx, (tool_name, arguments) in enumerate(samples, start=3):
        res = rpc_call("tools/call", {"name": tool_name, "arguments": arguments}, req_id=idx)
        assert res.get("isError") is not True, f"{tool_name} returned isError=true: {res}"
        assert res.get("structuredContent") or res.get("content"), f"{tool_name} returned empty content"
        print(f"  [PASS] tools/call({tool_name}) -> HTTP 200, structuredContent keys={len(res.get('structuredContent', {}))}")

    print("SMOKE_TEST_PASS: All 5 live MCP checks succeeded.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AssertionError, urllib.error.URLError, KeyError, json.JSONDecodeError) as exc:
        print(f"SMOKE_TEST_FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
