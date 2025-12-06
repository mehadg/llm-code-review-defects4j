#!/usr/bin/env python3
"""Quick validation of pipeline without LLM calls."""

import sys
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from eval.config import EvalConfig
from eval.evaluate import Evaluator
from eval.metrics import LocalizationMetrics, PatchClassificationMetrics

def test_config():
    """Test config loading."""
    print("\n[TEST 1] Loading config...")
    try:
        config = EvalConfig("eval/eval_config.yaml")
        print(f"  ✓ Config loaded")
        print(f"    Data root: {config.data_root}")
        print(f"    Output dir: {config.output_dir}")
        print(f"    Models: {list(config.models.keys())}")
        return True
    except Exception as e:
        print(f"  ✗ Failed: {e}")
        return False

def test_data_loading():
    """Test loading bug data."""
    print("\n[TEST 2] Loading bug data...")
    try:
        config = EvalConfig("eval/eval_config.yaml")
        evaluator = Evaluator(config)
        
        data_root = Path(config.data_root)
        if not data_root.exists():
            print(f"  ✗ Data root does not exist: {data_root}")
            return False
        
        bug_dirs = sorted([d for d in data_root.iterdir() if d.is_dir()])
        if not bug_dirs:
            print(f"  ✗ No bug directories found in {data_root}")
            return False
        
        print(f"  ✓ Found {len(bug_dirs)} bug directories")
        
        # Load first 3 bugs
        for bug_dir in bug_dirs[:3]:
            bug_data = evaluator.load_bug_data(bug_dir)
            print(f"    {bug_dir.name}:")
            print(f"      - Buggy code: {len(bug_data['buggy_code'])} chars")
            print(f"      - Tests: {len(bug_data['failing_tests'])} chars")
            print(f"      - Test output: {len(bug_data['test_output'])} chars")
        
        return True
    except Exception as e:
        print(f"  ✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_metrics():
    """Test metrics computation."""
    print("\n[TEST 3] Testing metrics...")
    try:
        # RQ1 Localization metrics
        predicted = [5, 10, 15, 20]
        actual = [10, 15]
        
        top1 = LocalizationMetrics.top_k_accuracy(predicted, actual, k=1)
        mrr = LocalizationMetrics.mean_reciprocal_rank(predicted, actual)
        recall = LocalizationMetrics.recall_at_k(predicted, actual, k=3)
        
        print(f"  ✓ Localization metrics:")
        print(f"    - Top-1 accuracy: {top1}")
        print(f"    - MRR: {mrr}")
        print(f"    - Recall@3: {recall}")
        
        # RQ2/RQ3 Patch classification metrics
        y_true = ["ACCEPT", "ACCEPT", "REJECT", "REJECT"]
        y_pred = ["ACCEPT", "REJECT", "REJECT", "ACCEPT"]
        
        metrics = PatchClassificationMetrics.compute_metrics(y_true, y_pred)
        
        print(f"  ✓ Patch classification metrics:")
        print(f"    - Accuracy: {metrics['accuracy']:.2f}")
        print(f"    - Precision: {metrics['precision']:.2f}")
        print(f"    - Recall: {metrics['recall']:.2f}")
        print(f"    - F1: {metrics['f1']:.2f}")
        print(f"    - FAR: {metrics['far']:.2f}")
        print(f"    - FRR: {metrics['frr']:.2f}")
        
        return True
    except Exception as e:
        print(f"  ✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_parsing():
    """Test response parsing."""
    print("\n[TEST 4] Testing response parsing...")
    try:
        config = EvalConfig("eval/eval_config.yaml")
        evaluator = Evaluator(config)
        
        # Test parsing buggy lines
        response1 = "EXPLANATION: Bug in loop.\nBUGGY_LINES: [5, 10, 15]"
        lines = evaluator._parse_buggy_lines(response1)
        assert lines == [5, 10, 15], f"Expected [5, 10, 15], got {lines}"
        print(f"  ✓ Parsed buggy lines: {lines}")
        
        # Test parsing decision
        response2 = "DECISION: ACCEPT\nRATIONALE: Fix is correct."
        decision = evaluator._parse_decision(response2)
        assert decision == "ACCEPT", f"Expected ACCEPT, got {decision}"
        print(f"  ✓ Parsed decision: {decision}")
        
        return True
    except Exception as e:
        print(f"  ✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("=" * 60)
    print("LLM CODE REVIEW EVALUATION - QUICK TEST")
    print("=" * 60)
    
    tests = [
        ("Config Loading", test_config),
        ("Data Loading", test_data_loading),
        ("Metrics Computation", test_metrics),
        ("Response Parsing", test_parsing),
    ]
    
    results = []
    for name, test_fn in tests:
        try:
            result = test_fn()
            results.append((name, result))
        except Exception as e:
            print(f"\n✗ {name} crashed: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {name}")
    
    all_passed = all(r[1] for r in results)
    if all_passed:
        print("\n✓ All tests passed! Ready to run full evaluation.")
        return 0
    else:
        print("\n✗ Some tests failed. Fix errors above and retry.")
        return 1

if __name__ == "__main__":
    sys.exit(main())