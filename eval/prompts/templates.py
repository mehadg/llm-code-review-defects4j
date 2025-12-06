{
  "content": "PROMPT_TEMPLATE = \"\"\"\nThis is a template for evaluating LLMs on Java bugs from Defects4J.\n\nTask: {task}\nBuggy Code: {buggy_code}\nTest Case: {test_case}\n\nPlease provide your evaluation and suggestions for fixing the bug.\n\"\"\"\n\n# Example usage of the prompt template\n\ndef generate_prompt(task, buggy_code, test_case):\n    return PROMPT_TEMPLATE.format(task=task, buggy_code=buggy_code, test_case=test_case)\n\n# Additional templates can be added here as needed.",
  "file_path": "/llm-defects4j-eval/llm-defects4j-eval/eval/prompts/templates.py"
}