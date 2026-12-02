# syntax=docker/dockerfile:1
# Minimal multi-arch overlay for the FLASH Venture Intelligence v3 Sandbox Kit.
# Ships only /usr/local/bin/flash-mcp and the bundled agent-skill@1 tree under
# /usr/share/flash-intelligence (all owned by 0:0, zero symlinks, never touches
# /home or /home/agent) so it composes cleanly onto any Debian, Alpine, Wolfi,
# or UBI workload.
FROM scratch

COPY --chown=0:0 --chmod=0755 bin/flash-mcp /usr/local/bin/flash-mcp
COPY --chown=0:0 --chmod=0644 skills/flash-venture-intelligence/SKILL.md /usr/share/flash-intelligence/skills/flash-venture-intelligence/SKILL.md
COPY --chown=0:0 --chmod=0644 skills/flash-venture-intelligence/references/tools.md /usr/share/flash-intelligence/skills/flash-venture-intelligence/references/tools.md

ENV FLASH_MCP_URL=https://api.flash.zone/mcp
