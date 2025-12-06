#!/usr/bin/env bash
set -euo pipefail
# Usage: ./scripts/reextract_project.sh Chart 1 2 3
PROJ="$1"; shift
if [ -z "$PROJ" ]; then echo "Usage: $0 <Project> [all|bug1 bug2 ...]"; exit 1; fi
DATA_ROOT="${DATA_ROOT:-/home/meriem/defects4j_llm_context}"
TMP_BASE=$(mktemp -d /tmp/df4j_reext.XXXX)
if ! command -v defects4j >/dev/null 2>&1; then echo "defects4j not found"; exit 1; fi

if [ "$#" -eq 0 ] || [ "$1" = "all" ]; then BIDS=$(defects4j bids -p "$PROJ"); else BIDS="$*"; fi

for BUG in $BIDS; do
  echo "=== Re-extracting $PROJ $BUG ==="
  OUTDIR="$DATA_ROOT/${PROJ}_${BUG}"
  BACKUP="${OUTDIR}.bak_$(date +%s)"
  rm -rf "$BACKUP" || true
  [ -d "$OUTDIR" ] && mv "$OUTDIR" "$BACKUP" || true
  mkdir -p "$OUTDIR/buggy_code"
  BUG_DIR="$TMP_BASE/${PROJ}_${BUG}_b"
  FIX_DIR="$TMP_BASE/${PROJ}_${BUG}_f"

  defects4j checkout -p "$PROJ" -v "${BUG}b" -w "$BUG_DIR"
  defects4j checkout -p "$PROJ" -v "${BUG}f" -w "$FIX_DIR"

  DIFFF="$TMP_BASE/diff_${PROJ}_${BUG}.txt"
  diff -r "$BUG_DIR" "$FIX_DIR" > "$DIFFF" || true

  awk '/^Files .* and .* differ$/ { print $2 }' "$DIFFF" | sed "s|$BUG_DIR/||" | while read -r f; do
    src="$BUG_DIR/$f"; [ -f "$src" ] && mkdir -p "$OUTDIR/buggy_code/$(dirname "$f")" && cp -L "$src" "$OUTDIR/buggy_code/$(dirname "$f")/" || true
  done

  awk -F': ' '/^Only in/ { print $2 "/" $3 }' "$DIFFF" 2>/dev/null | sed "s|$BUG_DIR/||" | while read -r f; do
    src="$BUG_DIR/$f"; [ -f "$src" ] && mkdir -p "$OUTDIR/buggy_code/$(dirname "$f")" && cp -L "$src" "$OUTDIR/buggy_code/$(dirname "$f")/" || true
  done

  if [ -z "$(find "$OUTDIR/buggy_code" -name '*.java' -print -quit 2>/dev/null)" ]; then
    find "$BUG_DIR" -name '*.java' -type f -printf '%s\t%p\n' | sort -nr | head -n 3 | cut -f2- | while read -r lf; do
      rel="${lf#$BUG_DIR/}"; mkdir -p "$OUTDIR/buggy_code/$(dirname "$rel")"; cp -L "$lf" "$OUTDIR/buggy_code/$(dirname "$rel")/" || true
    done
  fi

  pushd "$BUG_DIR" >/dev/null
  defects4j test 2>&1 | tee "$OUTDIR/test_output.txt" || true
  popd >/dev/null

  printf "PROJECT: %s_%s\n\n" "$PROJ" "$BUG" > "$OUTDIR/context.txt"
  printf "%s\n" "--- FAILING TESTS ---" >> "$OUTDIR/context.txt"
  grep -oP '([A-Za-z0-9_.]+::[A-Za-z0-9_]+)' "$OUTDIR/test_output.txt" | sort -u >> "$OUTDIR/context.txt" || true
  printf "\n%s\n" "--- TEST OUTPUT (STACKTRACE) ---" >> "$OUTDIR/context.txt"
  cat "$OUTDIR/test_output.txt" >> "$OUTDIR/context.txt"
  printf "\n%s\n" "--- BUGGY CODE ---" >> "$OUTDIR/context.txt"
  find "$OUTDIR/buggy_code" -name '*.java' -print0 | while IFS= read -r -d '' jf; do
    echo -e "\n==== FILE: ${jf#$OUTDIR/buggy_code/} ====" >> "$OUTDIR/context.txt"
    head -c 200000 "$jf" >> "$OUTDIR/context.txt" || true
  done

  echo "Saved: $OUTDIR (backup: $BACKUP)"
done

rm -rf "$TMP_BASE"
echo "Done."