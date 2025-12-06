#!/usr/bin/env python3
"""Compare accuracy across models."""
import json
import re
from pathlib import Path
import subprocess

def get_actual_changed_lines(bug_id: str) -> list:
    """Get changed line numbers from diff."""
    bug_dir = Path(f"/home/meriem/defects4j_llm_context/{bug_id}")
    buggy_files = list((bug_dir / "buggy_code").rglob("*.java"))
    fixed_files = list((bug_dir / "fixed_code").rglob("*.java"))
    
    if not buggy_files or not fixed_files:
        return []
    
    result = subprocess.run(
        ["diff", "-u", str(buggy_files[0]), str(fixed_files[0])],
        capture_output=True, text=True
    )
    
    changed_lines = []
    current_buggy_line = 0
    
    for line in result.stdout.split('\n'):
        if line.startswith('@@'):
            match = re.search(r'@@ -(\d+)', line)
            if match:
                current_buggy_line = int(match.group(1))
        elif line.startswith('-') and not line.startswith('---'):
            changed_lines.append(current_buggy_line)
            current_buggy_line += 1
        elif line.startswith('+') and not line.startswith('+++'):
            pass
        elif line.startswith(' '):
            current_buggy_line += 1
    
    return changed_lines

def extract_llm_line(response: str) -> int:
    """Extract line number from response - handle multiple formats."""
    
    # Try format: "LINE: 1797"
    match = re.search(r'LINE:\s*(\d+)', response, re.IGNORECASE)
    if match:
        return int(match.group(1))
    
    # Try format: "filename:line"
    match = re.search(r'\.java:(\d+)', response)
    if match:
        return int(match.group(1))
    
    # Try format: "line 1797" or "line **1797**"
    match = re.search(r'line\s+\*?\*?(\d{2,4})\*?\*?', response, re.IGNORECASE)
    if match:
        return int(match.group(1))
    
    # Try format: "**1797**"
    matches = re.findall(r'\*\*(\d{3,4})\*\*', response)
    if matches:
        return int(matches[0])
    
    # Last resort: any 3-4 digit number
    matches = re.findall(r'\b(\d{3,4})\b', response)
    if matches:
        return int(matches[0])
    
    return -1

def main():
    results_dir = Path("results/one_bug")
    
    # Group by model
    by_model = {}
    
    # Use wildcard to match all Chart files (including colons)
    for result_file in sorted(results_dir.glob("Chart_*.json")):
        if "L3_full" not in result_file.name:
            continue
        
        stem = result_file.stem
        
        # Determine model and bug number
        model = None
        bug_num = None
        
        if "_llama3_" in result_file.name:
            model = "llama3"
            bug_num = stem.split("_")[1]
        elif "_mistral:7b-instruct_" in result_file.name:
            model = "mistral:7b-instruct"
            bug_num = stem.split("_")[1]
        elif "_mistral7b_" in result_file.name:
            model = "mistral7b"
            bug_num = stem.split("_")[1]
        else:
            continue
        
        bug_id = f"Chart_{bug_num}"
        
        if model not in by_model:
            by_model[model] = []
        
        try:
            data = json.loads(result_file.read_text())
            llm_line = extract_llm_line(data["response"])
            actual_lines = get_actual_changed_lines(bug_id)
            
            if llm_line > 0 and actual_lines:
                min_diff = min(abs(llm_line - actual) for actual in actual_lines)
                by_model[model].append({
                    "bug": bug_id,
                    "llm_line": llm_line,
                    "actual": actual_lines,
                    "distance": min_diff,
                    "correct_5": min_diff <= 5,
                    "correct_10": min_diff <= 10
                })
        except Exception as e:
            pass
    
    # Print summary per model
    print("=" * 70)
    print("ACCURACY BY MODEL (Chart bugs 1-10)")
    print("=" * 70)
    
    for model in sorted(by_model.keys()):
        results = by_model[model]
        if not results:
            print(f"\n{model}: No results")
            continue
        
        correct_5 = sum(1 for r in results if r["correct_5"])
        correct_10 = sum(1 for r in results if r["correct_10"])
        avg_distance = sum(r["distance"] for r in results) / len(results)
        
        print(f"\n{model}:")
        print(f"  Bugs evaluated: {len(results)}/10")
        print(f"  Accuracy (±5):  {correct_5}/{len(results)} = {100*correct_5/len(results):.1f}%")
        print(f"  Accuracy (±10): {correct_10}/{len(results)} = {100*correct_10/len(results):.1f}%")
        print(f"  Avg distance:   {avg_distance:.1f} lines")
    
    # Overall
    print("\n" + "=" * 70)
    total_bugs = sum(len(v) for v in by_model.values())
    total_correct_5 = sum(
        sum(1 for r in v if r["correct_5"]) for v in by_model.values()
    )
    total_correct_10 = sum(
        sum(1 for r in v if r["correct_10"]) for v in by_model.values()
    )
    
    if total_bugs > 0:
        print(f"OVERALL: {total_correct_5}/{total_bugs} = {100*total_correct_5/total_bugs:.1f}% (±5 lines)")
        print(f"OVERALL: {total_correct_10}/{total_bugs} = {100*total_correct_10/total_bugs:.1f}% (±10 lines)")
    else:
        print("No results found!")

if __name__ == "__main__":
    main()