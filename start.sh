#!/bin/bash
# 🌑 LIFE OS — One-command launcher
# Usage: ./start.sh  (or double-click in Finder)
echo ""
echo "🌑  LIFE OS — Starting..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "💰  Cost: \$0 — 100% free"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
cd "$(dirname "$0")"
python3 server.py
