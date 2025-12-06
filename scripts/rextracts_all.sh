#!/usr/bin/env bash
set -euo pipefail
DATA_ROOT="${1:-}"
if [ -z "$DATA_ROOT" ]; then echo "Usage: $0 /path/to/extracted_root"; exit 1; fi
if ! command -v defects4j >/dev/null 2>&1; then echo "defects4j not found"; exit 1; fi
TMP_BASE=$(mktemp -d /tmp/df4j_reextract.XXXX)
for d in "$DATA_ROOT"/*; do
  [ -d "$d" ] || continue
  base="$(basename "$d")"
  if [[ ! "$base" =~ ^([A-Za-z0-9_]+)_([0-9]+)$ ]]; then echo "Skipping $base"; continue; fi
  PROJ="${BASH_REMATCH[1]}"; BUG="${BASH_REMATCH[2]}"
  OUTDIR="$DATA_ROOT/${PROJ}_${BUG}"
  BACKUP="${OUTDIR}.bak_$(date +%s)"
  mv -f "$OUTDIR" "$BACKUP" || true
  mkdir -p "$OUTDIR/buggy_code"
  BUG_DIR="$TMP_BASE/${PROJ}_${BUG}_b"; FIX_DIR="$TMP_BASE/${PROJ}_${BUG}_f"
  defects4j checkout -p "$PROJ" -v "${BUG}b" -w "$BUG_DIR"
  defects4j checkout -p "$PROJ" -v "${BUG}f" -w "$FIX_DIR"
  DIFFF="$TMP_BASE/diff_${PROJ}_${BUG}.txt"
  diff -r "$BUG_DIR" "$FIX_DIR" > "$DIFFF" || true
  awk '/^Files .* and .* differ$/ { print $2 }' "$DIFFF" | sed "s|$BUG_DIR/||" | while read -r f; do
    src="$BUG_DIR/$f"; [ -f "$src" ] && mkdir -p "$OUTDIR/buggy_code/$(dirname "$f")" && cp -L "$src" "$OUTDIR/buggy_code/$(dirname "$f")/"
  done
  awk -F': ' '/^Only in/ { print $2 "/" $3 }' "$DIFFF" 2>/dev/null | sed "s|$BUG_DIR/||" | while read -r f; do
    src="$BUG_DIR/$f"; [ -f "$src" ] && mkdir -p "$OUTDIR/buggy_code/$(dirname "$f")" && cp -L "$src" "$OUTDIR/buggy_code/$(dirname "$f")/"
  done
  if [ -z "$(find "$OUTDIR/buggy_code" -name '*.java' -print -quit 2>/dev/null)" ]; then
    find "$BUG_DIR" -name '*.java' -type f -printf '%s\t%p\n' | sort -nr | head -n 3 | cut -f2- | while read -r lf; do
      rel="${lf#$BUG_DIR/}"; mkdir -p "$OUTDIR/buggy_code/$(dirname "$rel")"; cp -L "$lf" "$OUTDIR/buggy_code/$(dirname "$rel")/"
    done
  fi
  pushd "$BUG_DIR" >/dev/null
  defects4j test 2>&1 | tee "$OUTDIR/test_output.txt" || true
  popd >/dev/null
  printf "PROJECT: %s_%s\n\n--- FAILING TESTS ---\n" "$PROJ" "$BUG" > "$OUTDIR/context.txt"
  grep -oP '([A-Za-z0-9_.]+::[A-Za-z0-9_]+)' "$OUTDIR/test_output.txt" | sort -u >> "$OUTDIR/context.txt" || true
  printf "\n--- TEST OUTPUT (STACKTRACE) ---\n" >> "$OUTDIR/context.txt"
  cat "$OUTDIR/test_output.txt" >> "$OUTDIR/context.txt"
  printf "\n--- BUGGY CODE ---\n" >> "$OUTDIR/context.txt"
  find "$OUTDIR/buggy_code" -name '*.java' -print0 | while IFS= read -r -d '' jf; do
    echo -e "\n==== FILE: ${jf#$OUTDIR/buggy_code/} ====" >> "$OUTDIR/context.txt"
    head -c 200000 "$jf" >> "$OUTDIR/context.txt"
  done
done
rm -rf "$TMP_BASE"
echo "Done."