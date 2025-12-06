#!/bin/bash
# Debug runner: logs output, prints diagnostics, doesn't exit window on error.

LOG="results/pilot_debug.log"
mkdir -p "$(dirname "$LOG")"
echo "=== Pilot debug run $(date) ===" | tee "$LOG"

# Print shell diagnostics
echo "Shell: $SHELL" | tee -a "$LOG"
echo "PWD: $(pwd)" | tee -a "$LOG"
echo "User: $(whoami)" | tee -a "$LOG"
echo "Python: $(command -v python3 || true)" | tee -a "$LOG"
echo "pip: $(command -v pip3 || true)" | tee -a "$LOG"
echo "venv present: [ -f venv/bin/activate ] =>" >> "$LOG"
if [ -f "venv/bin/activate" ]; then
  echo "Activating venv..." | tee -a "$LOG"
  # shellcheck disable=SC1091
  source venv/bin/activate || { echo "Failed to activate venv" | tee -a "$LOG"; }
  echo "venv active: $(which python3)" | tee -a "$LOG"
else
  echo "venv not found; continuing without venv" | tee -a "$LOG"
fi

# Diagnostic: python package versions
echo "Python version:" | tee -a "$LOG"
python3 --version 2>&1 | tee -a "$LOG"
echo "pip list (top):" | tee -a "$LOG"
pip3 list --format=columns | head -n 30 2>&1 | tee -a "$LOG"

# Run pilot with verbose output and capture exit code
echo "Running pilot_run.py --limit 1 --models llama3 --contexts L3_full" | tee -a "$LOG"
python3 -u scripts/pilot_run.py --limit 1 --models llama3 --contexts L3_full 2>&1 | tee -a "$LOG"
RC=${PIPESTATUS[0]:-0}

echo "Pilot exit code: $RC" | tee -a "$LOG"

# Keep terminal open for inspection
echo
echo "=== Debug log saved to $LOG ==="
echo "Tail of log:"
tail -n 40 "$LOG"
echo
read -p "Press ENTER to finish (keeps window open so you can inspect)" dummy