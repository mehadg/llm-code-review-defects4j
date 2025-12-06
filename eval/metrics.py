from typing import List, Dict, Any
import numpy as np

class LocalizationMetrics:
    """Compute RQ1 metrics: Top-k accuracy, MRR, Recall@k, EM, Over-localization."""
    
    @staticmethod
    def top_k_accuracy(predicted_lines: List[int], actual_lines: List[int], k: int = 1) -> bool:
        """Top-k localization accuracy: is actual bug in top-k predictions?"""
        if not predicted_lines or not actual_lines:
            return False
        top_k = sorted(predicted_lines)[:k]
        return any(line in top_k for line in actual_lines)
    
    @staticmethod
    def mean_reciprocal_rank(predicted_lines: List[int], actual_lines: List[int]) -> float:
        """MRR: 1 / rank of first correct prediction."""
        if not predicted_lines or not actual_lines:
            return 0.0
        for rank, line in enumerate(sorted(predicted_lines), 1):
            if line in actual_lines:
                return 1.0 / rank
        return 0.0
    
    @staticmethod
    def recall_at_k(predicted_lines: List[int], actual_lines: List[int], k: int = 5) -> float:
        """Recall@k: % of actual bugs found in top-k predictions."""
        if not actual_lines:
            return 0.0
        top_k = set(sorted(predicted_lines)[:k])
        found = len([line for line in actual_lines if line in top_k])
        return found / len(actual_lines)
    
    @staticmethod
    def exact_match(predicted_lines: List[int], actual_lines: List[int]) -> bool:
        """Exact Match: predicted == actual (exact line set)."""
        return set(predicted_lines) == set(actual_lines)
    
    @staticmethod
    def over_localization_rate(predicted_lines: List[int], actual_lines: List[int]) -> float:
        """Over-localization: # extra lines predicted / total predicted."""
        if not predicted_lines:
            return 0.0
        extra = len([line for line in predicted_lines if line not in actual_lines])
        return extra / len(predicted_lines)

class PatchClassificationMetrics:
    """Compute RQ2/RQ3 metrics: Accuracy, Precision, Recall, F1, FAR, FRR."""
    
    @staticmethod
    def compute_metrics(y_true: List[str], y_pred: List[str]) -> Dict[str, float]:
        """
        Compute classification metrics.
        y_true, y_pred: lists of "ACCEPT" or "REJECT"
        """
        if len(y_true) != len(y_pred):
            raise ValueError("y_true and y_pred must have same length")
        
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == "ACCEPT" and p == "ACCEPT")
        tn = sum(1 for t, p in zip(y_true, y_pred) if t == "REJECT" and p == "REJECT")
        fp = sum(1 for t, p in zip(y_true, y_pred) if t == "REJECT" and p == "ACCEPT")
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == "ACCEPT" and p == "REJECT")
        
        accuracy = (tp + tn) / len(y_true) if len(y_true) > 0 else 0.0
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
        
        # FAR: False Accept Rate (mistakenly accept buggy patches)
        # FRR: False Reject Rate (mistakenly reject correct fixes)
        far = fp / (fp + tn) if (fp + tn) > 0 else 0.0
        frr = fn / (fn + tp) if (fn + tp) > 0 else 0.0
        
        return {
            "accuracy": accuracy,
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "far": far,
            "frr": frr,
            "tp": tp,
            "tn": tn,
            "fp": fp,
            "fn": fn
        }

def aggregate_results(results_list: List[Dict[str, Any]]) -> Dict[str, float]:
    """Aggregate metrics across all bugs."""
    if not results_list:
        return {}
    
    keys = results_list[0].keys()
    aggregated = {}
    
    for key in keys:
        values = [r[key] for r in results_list if isinstance(r.get(key), (int, float))]
        if values:
            aggregated[f"{key}_mean"] = np.mean(values)
            aggregated[f"{key}_std"] = np.std(values)
    
    return aggregated