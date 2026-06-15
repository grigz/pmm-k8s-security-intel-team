#!/usr/bin/env bash
# Install skill + agent from this repo into ~/.cursor (run after clone on a new Mac).
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
SKILL_DEST="$HOME/.cursor/skills/k8s-security-market-intelligence"
AGENT_DEST="$HOME/.cursor/agents/community-listener.md"

mkdir -p "$SKILL_DEST" "$HOME/.cursor/agents"
cp -R "$REPO/cursor/skills/k8s-security-market-intelligence/." "$SKILL_DEST/"
cp "$REPO/cursor/agents/community-listener.md" "$AGENT_DEST"

echo "Installed skill → $SKILL_DEST"
echo "Installed agent → $AGENT_DEST"
