#!/usr/bin/env bash
set -euo pipefail
# Extract ONLY changed files for a bug (robust: compares file lists + checksums)
PROJ="${1:-}"
BUG="${2:-}"
DATA_ROOT="/home/meriem/defects4j_llm_context"

if [ -z "$PROJ" ] || [ -z "$BUG" ]; then
  echo "Usage: $0 <Project> <BugId>"
  exit 1
fi

OUTDIR="$DATA_ROOT/${PROJ}_${BUG}"
[ -d "$OUTDIR" ] && rm -rf "$OUTDIR"
mkdir -p "$OUTDIR/buggy_code" "$OUTDIR/fixed_code"

TMP="/tmp/extract_${PROJ}_${BUG}_$$"
mkdir -p "$TMP"
trap 'rm -rf "$TMP"' EXIT

BUG_DIR="$TMP/${PROJ}_${BUG}_b"
FIX_DIR="$TMP/${PROJ}_${BUG}_f"

echo "Checking out buggy..."
defects4j checkout -p "$PROJ" -v "${BUG}b" -w "$BUG_DIR" >/dev/null 2>&1
echo "Checking out fixed..."
defects4j checkout -p "$PROJ" -v "${BUG}f" -w "$FIX_DIR" >/dev/null 2>&1

# Build file lists
( cd "$BUG_DIR/source" 2>/dev/null && find . -type f -name '*.java' -printf '%P\n' 2>/dev/null ) | sort > "$TMP/bug_files.txt" || true
( cd "$FIX_DIR/source" 2>/dev/null && find . -type f -name '*.java' -printf '%P\n' 2>/dev/null ) | sort > "$TMP/fix_files.txt" || true

# union of files
cat "$TMP/bug_files.txt" "$TMP/fix_files.txt" | sort -u > "$TMP/all_files.txt"

# Replace CHANGED_FILES handling with a bash array to avoid word-splitting
CHANGED_FILES=()
while IFS= read -r rel; do
  bfile="$BUG_DIR/source/$rel"
  ffile="$FIX_DIR/source/$rel"
  if [ -f "$bfile" ] && [ -f "$ffile" ]; then
    # compare checksums
    bsum=$(md5sum "$bfile" | cut -d' ' -f1)
    fsum=$(md5sum "$ffile" | cut -d' ' -f1)
    if [ "$bsum" != "$fsum" ]; then
      CHANGED_FILES+=("$rel")
    fi
  else
    # file exists only in one side -> changed
    CHANGED_FILES+=("$rel")
  fi
done < "$TMP/all_files.txt"

# sort & uniquify array
if [ "${#CHANGED_FILES[@]}" -gt 0 ]; then
  IFS=$'\n' CHANGED_FILES=($(printf '%s\n' "${CHANGED_FILES[@]}" | sort -u))
fi

echo "Changed files:"
printf '%s\n' "${CHANGED_FILES[@]:-}"

# Copy changed files (buggy + fixed)
for f in "${CHANGED_FILES[@]:-}"; do
  src="$BUG_DIR/source/$f"
  if [ -f "$src" ]; then
    dst="$OUTDIR/buggy_code/$f"
    mkdir -p "$(dirname "$dst")"
    cp -L "$src" "$dst"
    echo "  Copied buggy: $f"
  fi
  srcf="$FIX_DIR/source/$f"
  if [ -f "$srcf" ]; then
    dstf="$OUTDIR/fixed_code/$f"
    mkdir -p "$(dirname "$dstf")"
    cp -L "$srcf" "$dstf"
    echo "  Copied fixed: $f"
  fi
done

# If none found, fallback: copy imports referenced by failing test + top largest files
if [ -z "$CHANGED_FILES" ]; then
  echo "No changed .java files detected — using fallback (imports + largest files)."
  # find failing test (if any) by running tests once (if not run)
  pushd "$BUG_DIR" >/dev/null
  defects4j test 2>&1 | tee "$OUTDIR/test_output.txt" >/dev/null || true
  popd >/dev/null

  # copy imports from failing test
  TESTFILE=$(grep -oP '([A-Za-z0-9_.]+::[A-Za-z0-9_]+)' "$OUTDIR/test_output.txt" 2>/dev/null | head -n1 || true)
  # fallback: copy 10 largest java files
  find "$BUG_DIR/source" -name '*.java' -type f -printf '%s\t%p\n' | sort -rn | head -n 10 | cut -f2- | sed "s|$BUG_DIR/source/||" | while read -r p; do
    mkdir -p "$OUTDIR/buggy_code/$(dirname "$p")"
    cp -L "$BUG_DIR/source/$p" "$OUTDIR/buggy_code/$p" || true
    echo "  Fallback copied: $p"
  done
else
  # run tests and capture output (if not already done)
  pushd "$BUG_DIR" >/dev/null
  defects4j test 2>&1 | tee "$OUTDIR/test_output.txt" >/dev/null || true
  popd >/dev/null
fi

# Build context.txt (include line-numbered buggy files)
(
  echo "PROJECT: ${PROJ}_${BUG}"
  echo ""
  echo "--- FAILING TESTS ---"
  grep -oP '([A-Za-z0-9_.]+::[A-Za-z0-9_]+)' "$OUTDIR/test_output.txt" 2>/dev/null | sort -u || echo ""
  echo ""
  echo "--- TEST OUTPUT (STACKTRACE) ---"
  cat "$OUTDIR/test_output.txt" 2>/dev/null || true
  echo ""
  echo "--- BUGGY CODE (CHANGED FILES ONLY) ---"
  for f in $CHANGED_FILES; do
    buggy="$OUTDIR/buggy_code/$f"
    fixed="$OUTDIR/fixed_code/$f"
    if [ -f "$buggy" ]; then
      echo ""
      echo "==== FILE: $f ===="
      echo ""
      echo "--- BUGGY VERSION ---"
      nl -ba "$buggy"
      echo ""
      if [ -f "$fixed" ]; then
        echo "--- FIXED VERSION ---"
        nl -ba "$fixed"
      fi
    fi
  done
) > "$OUTDIR/context.txt"

echo "Done: $OUTDIR"