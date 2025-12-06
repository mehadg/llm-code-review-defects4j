#!/usr/bin/env python3
import argparse
import json
import time
from pathlib import Path
from eval.config import EvalConfig
from eval.evaluate import Evaluator

def main():
    p = argparse.ArgumentParser(description="Pilot run: evaluate first N bugs")
    p.add_argument("--limit", "-n", type=int, default=5, help="Number of bugs to run")
    p.add_argument("--models", nargs="+", help="Subset of models to run (by key in config)")
    p.add_argument("--contexts", nargs="+", help="Subset of contexts to run (L1_minimal, L2_tests, L3_full)")
    p.add_argument("--out", default="results/pilot_results.json", help="Output JSON file")
    p.add_argument("--config", default="eval/eval_config.yaml", help="Eval config path")
    args = p.parse_args()

    cfg = EvalConfig(args.config)
    evaluator = Evaluator(cfg)

    # apply model/context filters
    model_keys = args.models if args.models else list(cfg.models.keys())
    contexts = args.contexts if args.contexts else cfg.contexts

    data_root = Path(cfg.data_root)
    bug_dirs = sorted([d for d in data_root.iterdir() if d.is_dir()])[: args.limit]
    results = []
    start = time.time()

    for bug_dir in bug_dirs:
        bug_data = evaluator.load_bug_data(bug_dir)
        if not bug_data["buggy_code"]:
            print(f"Skipping {bug_dir.name}: no buggy code")
            continue

        for model_name in model_keys:
            if model_name not in evaluator.llm_clients and model_name in cfg.models:
                evaluator.llm_clients[model_name] = evaluator.llm_clients.get(model_name) or None  # no-op if missing

            for context in contexts:
                if "localization" in cfg.tasks:
                    r = evaluator.run_localization_task(bug_data, model_name, context)
                    r["bug_id"] = bug_dir.name
                    results.append(r)
                    print(f"[loc] {bug_dir.name} {model_name} {context} -> {r['predicted_lines'][:5]}")

                if "patch_classification" in cfg.tasks:
                    # load fixed code if available under bug_dir/fixed_code.java or fixed/ ; fallback to buggy
                    fixed_path = bug_dir / "fixed_code.java"
                    fixed_code = ""
                    if fixed_path.exists():
                        fixed_code = fixed_path.read_text()
                    else:
                        fixed_code = bug_data["buggy_code"]
                    r = evaluator.run_patch_classification_task(bug_data, fixed_code, model_name, context)
                    r["bug_id"] = bug_dir.name
                    results.append(r)
                    print(f"[patch] {bug_dir.name} {model_name} {context} -> {r['decision']}")

    elapsed = time.time() - start
    outp = Path(args.out)
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text(json.dumps(results, indent=2))
    print(f"\nSaved {len(results)} results to {outp} (elapsed {elapsed:.1f}s)")

if __name__ == "__main__":
    main()