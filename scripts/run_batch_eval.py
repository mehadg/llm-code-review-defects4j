#!/usr/bin/env python3
"""Run evaluation on multiple bugs and save results to CSV."""
import json
import re
import subprocess
from pathlib import Path
import csv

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
    """Extract line number from response."""
    match = re.search(r'LINE:\s*(\d+)', response, re.IGNORECASE)
    if match:
        return int(match.group(1))
    
    match = re.search(r'\.java:(\d+)', response)
    if match:
        return int(match.group(1))
    
    match = re.search(r'line\s+\*?\*?(\d{2,4})\*?\*?', response, re.IGNORECASE)
    if match:
        return int(match.group(1))
    
    matches = re.findall(r'\*\*(\d{3,4})\*\*', response)
    if matches:
        return int(matches[0])
    
    matches = re.findall(r'\b(\d{3,4})\b', response)
    if matches:
        return int(matches[0])
    
    return -1

def load_bug_data(bug_dir: Path):
    """Load context.txt OR read from buggy_code directory."""
    ctxf = bug_dir / "context.txt"
    
    # Try context.txt first
    if ctxf.exists():
        txt = ctxf.read_text()
        data = {"buggy_code": "", "failing_tests": "", "test_output": ""}
        
        if "--- BUGGY VERSION ---" in txt:
            start = txt.index("--- BUGGY VERSION ---") + len("--- BUGGY VERSION ---")
            end = txt.find("--- FIXED VERSION ---", start) if "--- FIXED VERSION ---" in txt else len(txt)
            data["buggy_code"] = txt[start:end].strip()
        
        if "--- FAILING TESTS ---" in txt:
            start = txt.index("--- FAILING TESTS ---") + len("--- FAILING TESTS ---")
            end = txt.find("--- TEST OUTPUT ---", start) if "--- TEST OUTPUT ---" in txt else len(txt)
            data["failing_tests"] = txt[start:end].strip()
        
        if "--- TEST OUTPUT ---" in txt:
            start = txt.index("--- TEST OUTPUT ---") + len("--- TEST OUTPUT ---")
            data["test_output"] = txt[start:].strip()
        
        return data
    
    # Fallback: read from buggy_code directory
    buggy_dir = bug_dir / "buggy_code"
    if buggy_dir.exists():
        java_files = list(buggy_dir.rglob("*.java"))
        if java_files:
            # Concatenate all Java files
            code = "\n\n".join(f.read_text() for f in java_files[:5])  # Limit to 5 files
            return {"buggy_code": code, "failing_tests": "", "test_output": ""}
    
    return {"buggy_code": "", "failing_tests": "", "test_output": ""}

def main():
    results_dir = Path("results/one_bug")
    
    # Group results by project
    projects = {}
    
    for result_file in sorted(results_dir.glob("*_*.json")):
        if "L3_full" not in result_file.name:
            continue
        
        data = json.loads(result_file.read_text())
        
        # Parse filename: "Chart_1_llama3_L3_full.json"
        stem = result_file.stem
        parts = stem.split("_")
        
        # Extract project and bug number
        project = parts[0]  # "Chart"
        bug_num = parts[1]  # "1"
        full_bug_id = f"{project}_{bug_num}"
        
        # Extract model
        if "_llama3_" in result_file.name:
            model = "llama3"
        elif "_mistral:7b-instruct_" in result_file.name:
            model = "mistral:7b-instruct"
        else:
            continue
        
        # Initialize project list if needed
        if project not in projects:
            projects[project] = []
        
        llm_line = extract_llm_line(data["response"])
        actual_lines = get_actual_changed_lines(full_bug_id)
        
        if actual_lines:
            actual_str = f"{min(actual_lines)}-{max(actual_lines)}" if len(actual_lines) > 1 else str(actual_lines[0])
            min_diff = min(abs(llm_line - actual) for actual in actual_lines)
            within_5 = min_diff <= 5
            within_10 = min_diff <= 10
            
            projects[project].append({
                "bug": full_bug_id,
                "model": model,
                "llm_line": llm_line if llm_line > 0 else "FAILED",
                "actual_line": actual_str,
                "distance": min_diff if llm_line > 0 else "N/A",
                "within_5": within_5,
                "within_10": within_10
            })
    
    # Write separate CSV for each project
    output_dir = Path("results")
    output_dir.mkdir(exist_ok=True)
    
    print("=" * 70)
    print("EVALUATION RESULTS BY PROJECT")
    print("=" * 70)
    
    for project in sorted(projects.keys()):
        rows = projects[project]
        
        if not rows:
            continue
        
        # Create filename: "evaluation_results_Chart.csv"
        output_file = output_dir / f"evaluation_results_{project}.csv"
        
        with open(output_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        
        print(f"\n✓ {project}:")
        print(f"  File: {output_file}")
        print(f"  Results: {len(rows)} bugs evaluated")
        
        # Print summary per project
        by_model = {}
        for row in rows:
            model = row["model"]
            if model not in by_model:
                by_model[model] = {"within_5": 0, "within_10": 0, "total": 0}
            by_model[model]["total"] += 1
            if row["within_5"]:
                by_model[model]["within_5"] += 1
            if row["within_10"]:
                by_model[model]["within_10"] += 1
        
        for model in sorted(by_model.keys()):
            stats = by_model[model]
            acc_5 = 100*stats['within_5']/stats['total']
            acc_10 = 100*stats['within_10']/stats['total']
            print(f"    {model}: {stats['within_5']}/{stats['total']} (±5) = {acc_5:.1f}% | {stats['within_10']}/{stats['total']} (±10) = {acc_10:.1f}%")
    
    print("\n" + "=" * 70)

if __name__ == "__main__":
    main()