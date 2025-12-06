#!/usr/bin/env python3
import sys
from pathlib import Path

# Add parent directory to path so eval module is found
sys.path.insert(0, str(Path(__file__).parent.parent))

import argparse
import json
from eval.config import EvalConfig
from eval.llm_interface import get_llm_client
from eval.prompts import PromptTemplate

def load_bug_data(bug_dir: Path):
    data = {"buggy_code": "", "failing_tests": "", "test_output": ""}
    buggy_dir = bug_dir / "buggy_code"
    if buggy_dir.exists():
        java_files = list(buggy_dir.rglob("*.java"))
        if java_files:
            data["buggy_code"] = java_files[0].read_text()
    ft_dir = bug_dir / "failing_tests"
    if ft_dir.exists():
        java_files = list(ft_dir.glob("*.java"))
        if java_files:
            data["failing_tests"] = java_files[0].read_text()
    to = bug_dir / "test_output.txt"
    if to.exists():
        data["test_output"] = to.read_text()
    return data

def find_fixed_code(bug_dir: Path):
    # try common locations
    candidates = [bug_dir / "fixed_code.java", bug_dir / "fixed" / "fixed_code.java"]
    for c in candidates:
        if c.exists():
            return c.read_text()
    return ""

def main():
    p = argparse.ArgumentParser(description="Run one bug through one LLM")
    p.add_argument("--bug", required=True, help="Bug folder name (e.g. Chart_1)")
    p.add_argument("--model", required=True, choices=["llama3","mistral7b"])
    p.add_argument("--context", default="L3_full", choices=["L1_minimal","L2_tests","L3_full"])
    p.add_argument("--config", default="eval/eval_config.yaml")
    p.add_argument("--outdir", default="results/one_bug")
    args = p.parse_args()

    cfg = EvalConfig(args.config)
    data_root = Path(cfg.data_root)
    bug_dir = data_root / args.bug
    if not bug_dir.exists():
        raise SystemExit(f"Bug dir not found: {bug_dir}")

    bug_data = load_bug_data(bug_dir)
    fixed_code = find_fixed_code(bug_dir) or bug_data["buggy_code"]

    model_cfg = cfg.get_model_config(args.model)
    client = get_llm_client(args.model, model_cfg)

    results = {"bug": args.bug, "model": args.model, "context": args.context, "localization": None, "patch_classification": None}

    # Localization
    if args.context == "L1_minimal":
        prompt = PromptTemplate.localization_prompt(bug_data["buggy_code"])
    else:
        prompt = PromptTemplate.localization_with_tests_prompt(bug_data["buggy_code"], bug_data["failing_tests"], bug_data["test_output"])
    loc_resp = client.generate(prompt)
    results["localization"] = {"prompt": prompt, "response": loc_resp}
    print("\n--- Localization response ---\n")
    print(loc_resp)

    # Patch classification
    if args.context == "L1_minimal":
        p2 = PromptTemplate.patch_classification_prompt(bug_data["buggy_code"], fixed_code)
    else:
        p2 = PromptTemplate.patch_classification_with_tests_prompt(bug_data["buggy_code"], fixed_code, bug_data["failing_tests"], bug_data["test_output"])
    pc_resp = client.generate(p2)
    results["patch_classification"] = {"prompt": p2, "response": pc_resp}
    print("\n--- Patch classification response ---\n")
    print(pc_resp)

    # Save results
    outp = Path(args.outdir)
    outp.mkdir(parents=True, exist_ok=True)
    fname = outp / f"{args.bug}_{args.model}_{args.context}.json"
    fname.write_text(json.dumps(results, indent=2))
    print(f"\nSaved output to {fname}")

if __name__ == "__main__":
    main()