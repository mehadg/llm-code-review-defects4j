#!/usr/bin/env python3
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from eval.config import EvalConfig
from eval.llm_interface import get_llm_client
from eval.prompts import PromptTemplate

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
            code = "\n\n".join(f.read_text() for f in java_files[:3])  # Limit to 3 files
            return {"buggy_code": code, "failing_tests": "", "test_output": ""}
    
    return {"buggy_code": "", "failing_tests": "", "test_output": ""}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bug", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--context", default="L3_full")
    args = parser.parse_args()
    
    cfg = EvalConfig()
    bug_dir = Path(cfg.data_root) / args.bug
    
    if not bug_dir.exists():
        print(f"✗ No data for {args.bug}")
        sys.exit(1)
    
    bug_data = load_bug_data(bug_dir)
    
    if not bug_data["buggy_code"]:
        print(f"✗ No code for {args.bug}")
        sys.exit(1)
    
    # Get LLM - hardcode Ollama config
    model_cfg = {"backend": "ollama", "model": args.model, "base_url": "http://localhost:11434"}
    llm = get_llm_client(args.model, model_cfg)
    
    # Build prompt
    prompt = PromptTemplate.localization_with_tests_prompt(
        bug_data["buggy_code"], 
        bug_data["failing_tests"], 
        bug_data["test_output"]
    )
    
    print(f"Querying {args.model}...")
    response = llm.generate(prompt)
    
    # Save raw response
    output = {
        "bug": args.bug,
        "model": args.model,
        "response": response
    }
    
    out_path = Path("results/one_bug") / f"{args.bug}_{args.model}_{args.context}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(output, indent=2))
    print(f"Saved: {out_path}")

if __name__ == "__main__":
    main()