# FLASH Venture Intelligence — Docker Sandbox Kit (v3)

Official **Docker Sandbox Kit v3 (`schemaVersion: "3"`)** mixin connecting sandboxed AI coding agents (`claude`, `codex`, `gemini`, `cursor`, `opencode`, `copilot`, or `shell`) to the public, read-only **FLASH Venture Intelligence Remote MCP server** (`https://api.flash.zone/mcp`).

- **Remote MCP Endpoint:** `https://api.flash.zone/mcp` (Streamable HTTP, JSON-RPC 2.0)
- **Official MCP Registry ID:** `io.github.Flashintelligence/flash-venture-intelligence`
- **Authentication:** None required (public, read-only, deterministic analytics; zero secrets stored or transmitted)
- **Kit Format:** Docker Sandbox Kit Specification v3 (`# syntax=docker/sandbox-kit:3`, `kind: mixin`, `FROM scratch` multi-arch overlay)
- **Platform:** [https://flash.zone](https://flash.zone) | [Methodology](https://flash.zone/methodology) | [Trust Center](https://flash.zone/trust)

---

## Available Read-Only MCP Tools

| Tool | Purpose | Read-Only / Idempotent |
|---|---|---|
| `simulate_runway_survival` | Deterministic 12/18/24-month startup survival probabilities, exact zero-cash date, burn multiple, 1,000-path fixed-seed Monte Carlo runway confidence band, and failure-mode decomposition across `US`, `JP`, `HK`, and `IN` corridors. | Yes / Yes |
| `benchmark_burn_decile` | Calibrates `burn_multiple`, `gross_margin_pct`, and `nrr_pct` against stage x sector x corridor institutional peer distributions (`D1`–`D10` deciles, percentiles, efficiency tier). | Yes / Yes |
| `score_company_readiness` | Computes structured CAMP x RALT capital-readiness scores alongside explicit input provenance (`measured`, `stated`, `estimate`, `open`) and diligence readiness bands. | Yes / Yes |

---

## What This Mixin Adds to a Sandbox

1. **Least-Privilege Bounded Egress (`com.docker.sandbox/network-policy@2`):**
   - **Install phase:** Zero network access (nothing downloaded at sandbox create).
   - **Runtime phase:** Strictly bounded to `https://api.flash.zone/mcp` (`POST`, `GET`, `DELETE`, `OPTIONS` on `/mcp` only).
2. **Portable MCP Configuration & Best-Effort Agent Wiring (`com.docker.sandbox/lifecycle@1`):**
   - Writes `/home/agent/.flash-intelligence/mcp.json` (`0644`, `overwrite: false`) for any MCP-compatible client.
   - Runs an idempotent startup hook as uid `1000` to register `flash-venture-intelligence` with `claude`, `codex`, or `gemini` when installed.
3. **Bundled Agent Skill (`com.docker.sandbox/agent-skill@1`, optional):**
   - Ships `/usr/share/flash-intelligence/skills/flash-venture-intelligence/SKILL.md` and `references/tools.md` for agents declaring `agent-skills@1`.
4. **Configurable Agent Guidance (`com.docker.sandbox/agent-context@2`, optional):**
   - Supports `--kit-arg context_delivery=progressive` (default) or `--kit-arg context_delivery=inline`.
5. **Zero-Dependency POSIX CLI (`/usr/local/bin/flash-mcp`):**
   - Uses only `sh` and `curl` from the SPEC-v3 §12 platform floor (`flash-mcp ping`, `flash-mcp tools`, `flash-mcp call <tool> '<json>'`, `flash-mcp config`).

---

## Using the Kit with Docker Sandboxes (`sbx`)

### From a published Docker Hub image (after namespace publication)

```sh
sbx run claude --kit docker.io/<NAMESPACE>/flash-sandbox-kit:1.0.0 .
```

### Directly from this Git repository or a local clone

```sh
# Inspect resolved declarations without starting a sandbox
sbx kit inspect ./

# Compose onto any agent workload (e.g., claude, codex, gemini, shell)
sbx run claude --kit ./ .

# Optional: deliver agent-context@2 guidance inline instead of progressive
sbx run claude --kit ./ --kit-arg context_delivery=inline .
```

Inside the sandbox, agents can invoke `simulate_runway_survival`, `benchmark_burn_decile`, and `score_company_readiness` over MCP or test connectivity directly via:

```sh
flash-mcp ping
flash-mcp tools
```

---

## Building, Validating, and Publishing to Docker Hub

Docker Sandbox Kit v3 images are standard OCI images built directly with Docker Buildx using the `# syntax=docker/sandbox-kit:3` frontend. Use a `docker-container` builder so OCI manifest annotations (`vnd.docker.sandbox.kit.descriptor`, `vnd.docker.sandbox.kit.schema-version`, `vnd.docker.sandbox.kit.capabilities`) are preserved intact.

### 1. Local build & `kit-tck` conformance check (no registry required)

```sh
# Create a container builder once
docker buildx create --name kit-builder --driver docker-container --bootstrap

# Export multi-platform OCI layout locally
docker buildx build --builder kit-builder . \
  -f flash-intelligence.yaml \
  --platform linux/amd64,linux/arm64 \
  --provenance=mode=min \
  -t flash-sandbox-kit:1.0.0 \
  --output type=oci,dest=/tmp/flash-kit-layout,tar=false

# Validate against Docker's official v3 TCK
kit-tck validate --layout /tmp/flash-kit-layout 1.0.0 --verbose
```

### 2. One-command multi-arch publish to Docker Hub

After authenticating with `docker login` to your verified Docker Hub namespace (replace `<NAMESPACE>`, e.g. `flashintelligence`):

```sh
docker buildx build --builder kit-builder . \
  -f flash-intelligence.yaml \
  --platform linux/amd64,linux/arm64 \
  --provenance=mode=min \
  --push \
  -t docker.io/<NAMESPACE>/flash-sandbox-kit:1.0.0 \
  -t docker.io/<NAMESPACE>/flash-sandbox-kit:latest \
&& kit-tck validate docker.io/<NAMESPACE>/flash-sandbox-kit:1.0.0 --verbose
```

Automated validation and tag-triggered Docker Hub publishing are also configured in [`.github/workflows/validate-and-publish.yml`](.github/workflows/validate-and-publish.yml).

---

## Verification & Live Endpoint Smoke Test

```sh
# Validate v3 descriptor, Dockerfile hygiene, POSIX CLI syntax, and skill bundle
python3 scripts/validate_kit.py

# Run live HTTP 200 smoke test against https://api.flash.zone/mcp (all 3 tools)
python3 scripts/smoke_test_mcp.py
```

---

## Security & Architecture Notes

- **Thin Public Client Only:** This repository ships only the v3 Kit descriptor, a minimal `FROM scratch` overlay, public MCP tool documentation, and smoke tests targeting `https://api.flash.zone/mcp`.
- **Overlay Ownership Safety:** The `FROM scratch` overlay writes exclusively to `/usr/local/bin` and `/usr/share/flash-intelligence` with explicit `0:0` ownership and zero symlinks; it never writes to `/home` or `/home/agent`, avoiding base-image ownership conflicts across workloads.
- **Zero Secrets:** Because `https://api.flash.zone/mcp` is a public read-only deterministic endpoint, no `credential@1` grant or host API token is required.

---

## License

MIT — see [LICENSE](LICENSE).
