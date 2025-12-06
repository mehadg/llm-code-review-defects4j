from pathlib import Path
from typing import Dict, List, Any
import json
from eval.config import EvalConfig
from eval.llm_interface import get_llm_client
from eval.prompts import PromptTemplate
from eval.metrics import LocalizationMetrics, PatchClassificationMetrics, aggregate_results

class Evaluator:
    def __init__(self, config: EvalConfig):
        self.config = config
        self.data_root = Path(config.data_root)
        self.output_dir = Path(config.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize LLM clients
        self.llm_clients = {}
        for model_name in config.models:
            self.llm_clients[model_name] = get_llm_client(
                model_name, 
                config.get_model_config(model_name)
            )
    
    def load_bug_data(self, bug_dir: Path) -> Dict[str, str]:
        """Load buggy code from context.txt (contains all relevant code and context)."""
        data = {
            "buggy_code": "",
            "failing_tests": "",
            "test_output": ""
        }
        
        # PRIMARY: Load from context.txt (contains the actual buggy code + context)
        context_file = bug_dir / "context.txt"
        if context_file.exists():
            full_context = context_file.read_text()
            # Limit to first 40k chars to avoid token overflow
            data["buggy_code"] = full_context[:40000]
        
        # SECONDARY: If no context.txt, use largest Java file from buggy_code/
        if not data["buggy_code"]:
            buggy_code_dir = bug_dir / "buggy_code"
            if buggy_code_dir.exists():
                java_files = list(buggy_code_dir.rglob("*.java"))
                if java_files:
                    # Pick the largest file (likely contains the main bug)
                    largest = max(java_files, key=lambda f: f.stat().st_size)
                    data["buggy_code"] = largest.read_text()[:40000]
        
        # Load failing tests list (test names)
        failing_tests_list = bug_dir / "failing_tests_list.txt"
        if failing_tests_list.exists():
            data["failing_tests"] = failing_tests_list.read_text()
        
        # Load test output
        test_output_file = bug_dir / "test_output.txt"
        if test_output_file.exists():
            data["test_output"] = test_output_file.read_text()
        
        return data
    
    def run_localization_task(self, bug_data: Dict[str, str], model_name: str, context: str) -> Dict[str, Any]:
        """RQ1: Fault Localization Task."""
        llm = self.llm_clients[model_name]
        
        # Generate prompt based on context level
        if context == "L1_minimal":
            prompt = PromptTemplate.localization_prompt(bug_data["buggy_code"])
        else:  # L2_tests, L3_full
            prompt = PromptTemplate.localization_with_tests_prompt(
                bug_data["buggy_code"],
                bug_data["failing_tests"],
                bug_data["test_output"]
            )
        
        # Call LLM
        response = llm.generate(prompt)
        
        # Parse response
        buggy_lines = self._parse_buggy_lines(response)
        
        return {
            "task": "localization",
            "model": model_name,
            "context": context,
            "response": response,
            "predicted_lines": buggy_lines
        }
    
    def run_patch_classification_task(self, bug_data: Dict[str, str], fixed_code: str, 
                                      model_name: str, context: str) -> Dict[str, Any]:
        """RQ2/RQ3: Patch Classification Task."""
        llm = self.llm_clients[model_name]
        
        # Generate prompt based on context level
        if context == "L1_minimal":
            prompt = PromptTemplate.patch_classification_prompt(
                bug_data["buggy_code"],
                fixed_code
            )
        else:  # L2_tests, L3_full
            prompt = PromptTemplate.patch_classification_with_tests_prompt(
                bug_data["buggy_code"],
                fixed_code,
                bug_data["failing_tests"],
                bug_data["test_output"]
            )
        
        # Call LLM
        response = llm.generate(prompt)
        
        # Parse response
        decision = self._parse_decision(response)
        
        return {
            "task": "patch_classification",
            "model": model_name,
            "context": context,
            "response": response,
            "decision": decision
        }
    
    def _parse_buggy_lines(self, response: str) -> List[int]:
        """Parse 'BUGGY_LINES: [1, 5, 10]' from LLM response."""
        try:
            if "BUGGY_LINES:" in response:
                line = [l for l in response.split('\n') if "BUGGY_LINES:" in l][0]
                # Extract numbers between [ and ]
                start = line.find('[')
                end = line.find(']')
                if start != -1 and end != -1:
                    nums_str = line[start+1:end]
                    return [int(x.strip()) for x in nums_str.split(',') if x.strip().isdigit()]
        except:
            pass
        return []
    
    def _parse_decision(self, response: str) -> str:
        """Parse 'DECISION: ACCEPT' or 'DECISION: REJECT' from LLM response."""
        try:
            if "DECISION:" in response:
                line = [l for l in response.split('\n') if "DECISION:" in l][0]
                if "ACCEPT" in line.upper():
                    return "ACCEPT"
                elif "REJECT" in line.upper():
                    return "REJECT"
        except:
            pass
        return "UNKNOWN"
    
    def evaluate_all_bugs(self):
        """Main evaluation loop: iterate over all bugs."""
        results = []
        
        # Iterate over bug directories
        for bug_dir in sorted(self.data_root.iterdir()):
            if not bug_dir.is_dir():
                continue
            
            print(f"Evaluating {bug_dir.name}...")
            
            bug_data = self.load_bug_data(bug_dir)
            
            if not bug_data["buggy_code"]:
                print(f"  Skipping {bug_dir.name}: no buggy code found")
                continue
            
            # For each model, context, and task
            for model_name in self.config.models:
                for context in self.config.contexts:
                    
                    # RQ1: Localization
                    if "localization" in self.config.tasks:
                        result = self.run_localization_task(bug_data, model_name, context)
                        result["bug_id"] = bug_dir.name
                        results.append(result)
                        print(f"  {model_name} / {context} / localization => {result['predicted_lines']}")
                    
                    # RQ2/RQ3: Patch Classification (dummy fixed code for now)
                    if "patch_classification" in self.config.tasks:
                        fixed_code = bug_data["buggy_code"]  # TODO: load actual fixed code
                        result = self.run_patch_classification_task(bug_data, fixed_code, model_name, context)
                        result["bug_id"] = bug_dir.name
                        results.append(result)
                        print(f"  {model_name} / {context} / patch => {result['decision']}")
        
        # Save results
        self.save_results(results)
        return results
    
    def save_results(self, results: List[Dict[str, Any]]):
        """Save results to JSON."""
        output_file = self.output_dir / "raw_results.json"
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"Saved raw results to {output_file}")

if __name__ == "__main__":
    config = EvalConfig("eval/eval_config.yaml")
    evaluator = Evaluator(config)
    evaluator.evaluate_all_bugs()