#!/usr/bin/env python3
"""Inspect bug data: see what code/tests/output we're loading."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import argparse
from eval.config import EvalConfig

def main():
    p = argparse.ArgumentParser(description="Inspect bug folder contents")
    p.add_argument("--bug", required=True, help="Bug folder name (e.g. Chart_1)")
    p.add_argument("--config", default="eval/eval_config.yaml")
    args = p.parse_args()

    cfg = EvalConfig(args.config)
    data_root = Path(cfg.data_root)
    bug_dir = data_root / args.bug

    if not bug_dir.exists():
        print(f"✗ Bug dir not found: {bug_dir}")
        return 1

    print(f"Bug folder: {bug_dir}\n")
    print("Contents:")
    for item in sorted(bug_dir.rglob("*")):
        rel_path = str(item.relative_to(bug_dir))
        if item.is_file():
            size = item.stat().st_size
            print(f"  {rel_path:50s} ({size:8d} bytes)")
        else:
            print(f"  {rel_path:50s} (dir)")

    print("\n" + "="*70)
    print("BUGGY CODE")
    print("="*70)
    buggy_dir = bug_dir / "buggy_code"
    if buggy_dir.exists():
        java_files = list(buggy_dir.rglob("*.java"))
        if java_files:
            code = java_files[0].read_text()
            print(f"File: {java_files[0].name}")
            print(f"Lines: {len(code.splitlines())}")
            print(f"Chars: {len(code)}")
            print("\nFirst 50 lines:")
            print("\n".join(code.splitlines()[:50]))
        else:
            print("(no .java files found)")
    else:
        print("(buggy_code/ does not exist)")

    print("\n" + "="*70)
    print("FAILING TESTS")
    print("="*70)
    ft_dir = bug_dir / "failing_tests"
    if ft_dir.exists():
        java_files = list(ft_dir.glob("*.java"))
        if java_files:
            tests = java_files[0].read_text()
            print(f"File: {java_files[0].name}")
            print(f"Lines: {len(tests.splitlines())}")
            print(f"Chars: {len(tests)}")
            print("\nFirst 50 lines:")
            print("\n".join(tests.splitlines()[:50]))
        else:
            print("(no .java files found)")
    else:
        print("(failing_tests/ does not exist)")

    print("\n" + "="*70)
    print("TEST OUTPUT")
    print("="*70)
    to = bug_dir / "test_output.txt"
    if to.exists():
        output = to.read_text()
        print(f"Lines: {len(output.splitlines())}")
        print(f"Chars: {len(output)}")
        print("\nContent:")
        print(output[:1000])
        if len(output) > 1000:
            print(f"\n... ({len(output) - 1000} more chars)")
    else:
        print("(test_output.txt does not exist)")

    return 0

if __name__ == "__main__":
    sys.exit(main())