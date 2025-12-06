#!/usr/bin/env python3
"""
Simple validator: extract line numbers from LLM responses and compare with actual diffs.
"""
import json
import re
from pathlib import Path
import subprocess

def get_actual_changed_lines(bug_id: str) -> list:
    """Get ALL changed line numbers from the diff."""
    bug_dir = Path(f"/home/meriem/defects4j_llm_context/{bug_id}")
    buggy = bug_dir / "buggy_code"
    fixed = bug_dir / "fixed_code"
    
    buggy_files = list(buggy.rglob("*.java"))
    fixed_files = list(fixed.rglob("*.java"))
    
    if not buggy_files or not fixed_files:
        print(f"  WARNING: {bug_id} - missing files (buggy:{len(buggy_files)}, fixed:{len(fixed_files)})")
        return []
    
    result = subprocess.run(
        ["diff", "-u", str(buggy_files[0]), str(fixed_files[0])],
        capture_output=True, text=True
    )
    
    if not result.stdout:
        print(f"  WARNING: {bug_id} - diff returned no output")
        return []
    
    changed_lines = []
    current_buggy_line = 0
    in_hunk = False
    
    for line in result.stdout.split('\n'):
        if line.startswith('@@'):
            # Extract starting line: @@ -1792,7 +1792,7 @@
            match = re.search(r'@@ -(\d+)', line)
            if match:
                current_buggy_line = int(match.group(1))
                in_hunk = True
        elif in_hunk:
            if line.startswith('-') and not line.startswith('---'):
                # Removed/changed line
                changed_lines.append(current_buggy_line)
                current_buggy_line += 1
            elif line.startswith('+') and not line.startswith('+++'):
                # Added line (don't increment buggy line counter)
                # But mark the line before it as changed
                if current_buggy_line > 0 and current_buggy_line not in changed_lines:
                    changed_lines.append(current_buggy_line)
            elif line.startswith(' '):
                # Context line
                current_buggy_line += 1
            elif not line.strip():
                # Empty line ends hunk
                in_hunk = False
    
    if not changed_lines:
        print(f"  WARNING: {bug_id} - no changed lines detected in diff")
    
    return changed_lines

def extract_llm_line(response: str) -> int:
    """Extract line number from LLM response - handle multiple formats."""
    # Try format: "filename:line" (e.g., "StandardToolTipTagFragmentGenerator.java:65")
    match = re.search(r'\.java:(\d+)', response)
    if match:
        return int(match.group(1))
    
    # Try format: "line **number**" or "line number"
    match = re.search(r'line\s+\*?\*?(\d{2,4})\*?\*?', response, re.IGNORECASE)
    if match:
        return int(match.group(1))
    
    # Try format: "**number**" anywhere
    matches = re.findall(r'\*\*(\d{3,4})\*\*', response)
    if matches:
        return int(matches[0])
    
    # Try any 3-4 digit number
    matches = re.findall(r'\b(\d{3,4})\b', response)
    if matches:
        return int(matches[0])
    
    return -1

def main():
    results_dir = Path("results/one_bug")
    
    print("Bug ID       | LLM Line | Actual Lines      | Distance | Within ±5 | Within ±10")
    print("-" * 85)
    
    correct_5 = 0
    correct_10 = 0
    total = 0
    skipped = []
    
    for result_file in sorted(results_dir.glob("Chart_*_llama3_L3_full.json")):
        data = json.loads(result_file.read_text())
        bug_id = data["bug"]
        
        llm_line = extract_llm_line(data["response"])
        actual_lines = get_actual_changed_lines(bug_id)
        
        if llm_line > 0 and actual_lines:
            # Find closest actual line
            min_diff = min(abs(llm_line - actual) for actual in actual_lines)
            closest = min(actual_lines, key=lambda x: abs(llm_line - x))
            
            within_5 = "✓" if min_diff <= 5 else "✗"
            within_10 = "✓" if min_diff <= 10 else "✗"
            
            if min_diff <= 5:
                correct_5 += 1
            if min_diff <= 10:
                correct_10 += 1
            
            total += 1
            
            actual_str = f"{closest}" if len(actual_lines) == 1 else f"{min(actual_lines)}-{max(actual_lines)}"
            print(f"{bug_id:12} | {llm_line:8} | {actual_str:17} | {min_diff:8} | {within_5:9} | {within_10}")
        else:
            skipped.append(bug_id)
            if llm_line <= 0:
                print(f"{bug_id:12} | SKIPPED (no LLM line extracted)")
            else:
                print(f"{bug_id:12} | SKIPPED (no actual lines found)")
    
    print("-" * 85)
    if total > 0:
        print(f"Accuracy (±5 lines):  {correct_5}/{total} = {100*correct_5/total:.1f}%")
        print(f"Accuracy (±10 lines): {correct_10}/{total} = {100*correct_10/total:.1f}%")
    if skipped:
        print(f"\nSkipped bugs: {', '.join(skipped)}")

if __name__ == "__main__":
    main()