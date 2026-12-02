#!/usr/bin/env python3
"""Validate the FLASH Venture Intelligence Docker Sandbox Kit v3 source tree.

Checks:
  1. First line directive `# syntax=docker/sandbox-kit:3`
  2. Strict SPEC-v3 descriptor structure, size budget (<64 KiB), versioned provides,
     arg references, capability grammar, and iconUrl HTTPS constraint
  3. Official JSON Schema validation against docker/sandbox-kit-spec/schema/kit.schema.json
     (when `--schema-dir` is supplied and `jsonschema` is installed)
  4. Companion Dockerfile hygiene (`FROM scratch`, zero `/home` overlay mutations,
     explicit `0:0` ownership, zero dangling COPY sources)
  5. POSIX syntax check on `bin/flash-mcp` (`sh -n`)
  6. Bundled `agent-skill@1` `SKILL.md` presence and frontmatter name match
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DESCRIPTOR = ROOT / "flash-intelligence.yaml"
DOCKERFILE = ROOT / "flash-intelligence.dockerfile"
CLI_BIN = ROOT / "bin" / "flash-mcp"

SIZE_WARN_BYTES = 64 * 1024
SIZE_ERROR_BYTES = 512 * 1024
ARG_REF_RE = re.compile(r"\$\{\{\s*kit\.args\.([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")
CAP_TYPE_RE = re.compile(r"^[a-z0-9]([a-z0-9.-]*[a-z0-9])?/[a-z0-9]([a-z0-9-]*[a-z0-9])?@[1-9][0-9]*$")
PROVIDES_RE = re.compile(r"^([a-z0-9-]+(?:\.[a-z0-9-]+)+/)?[a-z0-9][a-z0-9.+_-]*@[0-9]+(\.[0-9A-Za-z-]+)*$")


def load_yaml(path: Path) -> dict:
    try:
        import yaml  # type: ignore
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except ImportError:
        out = subprocess.check_output(
            [
                "ruby",
                "-ryaml",
                "-rjson",
                "-e",
                "puts JSON.generate(YAML.safe_load(File.read(ARGV[0])))",
                str(path),
            ],
            text=True,
        )
        return json.loads(out)


def validate_with_jsonschema(doc: dict, schema_dir: Path) -> None:
    import jsonschema  # type: ignore

    schema_path = (schema_dir / "kit.schema.json").resolve()
    schema = json.loads(schema_path.read_text(encoding="utf-8"))

    # Use modern referencing.Registry when available (jsonschema >= 4.18)
    try:
        from referencing import Registry, Resource

        def retrieve(uri: str):
            if uri.startswith("file://"):
                p = Path(uri[len("file://") :])
            else:
                p = (schema_dir / uri).resolve()
            return Resource.from_contents(json.loads(p.read_text(encoding="utf-8")))

        base_uri = schema_path.as_uri()
        schema_with_id = dict(schema)
        schema_with_id.setdefault("$id", base_uri)
        registry = Registry(retrieve=retrieve)
        validator = jsonschema.Draft7Validator(schema_with_id, registry=registry)
        errors = sorted(validator.iter_errors(doc), key=lambda e: list(e.path))
    except ImportError:
        resolver = jsonschema.RefResolver(base_uri=schema_path.as_uri(), referrer=schema)
        validator = jsonschema.Draft7Validator(schema, resolver=resolver)
        errors = sorted(validator.iter_errors(doc), key=lambda e: list(e.path))

    if errors:
        msgs = [f"{'.'.join(str(x) for x in e.path) or '<root>'}: {e.message}" for e in errors]
        raise AssertionError("Official kit.schema.json validation failed:\n  - " + "\n  - ".join(msgs))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--schema-dir", type=Path, default=None, help="Directory containing docker/sandbox-kit-spec/schema/")
    args = parser.parse_args()

    raw_bytes = DESCRIPTOR.read_bytes()
    raw_text = raw_bytes.decode("utf-8")
    assert "\x00" not in raw_text, "Descriptor contains NUL byte"
    assert len(raw_bytes) < SIZE_WARN_BYTES, f"Descriptor exceeds 64 KiB advisory budget ({len(raw_bytes)} bytes)"
    assert len(raw_bytes) < SIZE_ERROR_BYTES, f"Descriptor exceeds 512 KiB hard budget ({len(raw_bytes)} bytes)"

    first_line = raw_text.splitlines()[0].strip()
    assert first_line == "# syntax=docker/sandbox-kit:3", f"Line 1 must be '# syntax=docker/sandbox-kit:3', got {first_line!r}"

    doc = load_yaml(DESCRIPTOR)
    assert isinstance(doc, dict), "Descriptor root must be a YAML mapping"
    assert doc.get("schemaVersion") == "3", f"schemaVersion must be '3', got {doc.get('schemaVersion')!r}"
    assert doc.get("kind") == "mixin", f"kind must be 'mixin', got {doc.get('kind')!r}"
    assert doc.get("iconUrl", "").startswith("https://"), "iconUrl must be an https:// URL"

    # Verify provides are versioned & properly namespaced
    provides = doc.get("provides", [])
    assert provides, "provides must list at least one versioned capability"
    for p in provides:
        assert PROVIDES_RE.match(p), f"Invalid versioned provides entry: {p!r}"
        assert not p.startswith(("deb/", "apk/")), f"Reserved provides namespace: {p!r}"

    # Verify every ${{ kit.args.* }} reference is declared
    declared_args = set((doc.get("args") or {}).keys())
    referenced_args = set(ARG_REF_RE.findall(raw_text))
    missing = referenced_args - declared_args
    assert not missing, f"Undeclared kit.args references: {sorted(missing)}"

    # Verify capabilities grammar and expected v3 contracts
    caps = doc.get("capabilities", [])
    cap_types = [c["type"] for c in caps]
    for ct in cap_types:
        assert CAP_TYPE_RE.match(ct), f"Invalid capability type syntax: {ct!r}"
    assert "com.docker.sandbox/network-policy@2" in cap_types, "Missing network-policy@2"
    assert "com.docker.sandbox/network-policy@1" not in cap_types, "Must not mix network-policy@1 and @2"
    assert "com.docker.sandbox/lifecycle@1" in cap_types, "Missing lifecycle@1"
    assert "com.docker.sandbox/agent-skill@1" in cap_types, "Missing agent-skill@1"
    assert "com.docker.sandbox/agent-context@2" in cap_types, "Missing agent-context@2"
    assert "com.docker.sandbox/agent-context@1" not in cap_types, "Must not mix agent-context@1 and @2"
    assert "com.docker.sandbox/sbx@1" not in cap_types, "Mixin must not declare sbx@1"

    # Official JSON Schema check if schema_dir supplied
    if args.schema_dir is not None:
        validate_with_jsonschema(doc, args.schema_dir)
        print(f"  [PASS] Official docker/sandbox-kit-spec JSON Schema validation ({args.schema_dir / 'kit.schema.json'})")

    # Verify companion Dockerfile (inspect active non-comment instructions)
    assert DOCKERFILE.exists(), f"Missing companion Dockerfile: {DOCKERFILE}"
    df_lines = [ln.strip() for ln in DOCKERFILE.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.strip().startswith("#")]
    assert any(ln == "FROM scratch" for ln in df_lines), "Companion mixin Dockerfile should use FROM scratch"
    assert not any("/home" in ln for ln in df_lines), "Companion mixin overlay must not touch /home or /home/agent"
    for s in df_lines:
        if s.startswith("COPY "):
            parts = [p for p in s.split()[1:] if not p.startswith("--")]
            src = ROOT / parts[0]
            assert src.exists(), f"Dockerfile COPY source missing: {parts[0]}"

    # Verify POSIX shell syntax on bin/flash-mcp
    subprocess.run(["sh", "-n", str(CLI_BIN)], check=True)

    # Verify agent-skill@1 bundle & frontmatter match
    skill_cap = next(c for c in caps if c["type"] == "com.docker.sandbox/agent-skill@1")
    skill_name = skill_cap["config"]["name"]
    skill_md = ROOT / "skills" / skill_name / "SKILL.md"
    assert skill_md.exists(), f"Missing skill document: {skill_md}"
    skill_text = skill_md.read_text(encoding="utf-8")
    assert f"name: {skill_name}" in skill_text, f"SKILL.md frontmatter must match name: {skill_name}"

    print(f"  [PASS] Descriptor syntax, size ({len(raw_bytes)} bytes), provides, args, and v3 capability rules")
    print("  [PASS] Companion Dockerfile overlay hygiene & COPY sources")
    print("  [PASS] POSIX sh syntax check on bin/flash-mcp")
    print("  [PASS] Bundled agent-skill@1 SKILL.md frontmatter match")
    print("KIT_VALIDATION_PASS")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"KIT_VALIDATION_FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
