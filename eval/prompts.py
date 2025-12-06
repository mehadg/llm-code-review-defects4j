class PromptTemplate:
    @staticmethod
    def _add_line_numbers(code: str) -> str:
        """Add line numbers to code for clarity."""
        lines = code.split('\n')
        return '\n'.join(f"{i+1:4d} | {line}" for i, line in enumerate(lines))

    @staticmethod
    def _extract_diff_hunk(buggy: str, fixed: str, context_lines: int = 3) -> str:
        """Show a unified diff hunk for the changed lines."""
        buggy_lines = buggy.split('\n')
        fixed_lines = fixed.split('\n')
        
        for i, (b, f) in enumerate(zip(buggy_lines, fixed_lines)):
            if b != f:
                start = max(0, i - context_lines)
                end = min(len(buggy_lines), i + context_lines + 1)
                hunk = f"--- BUGGY (lines {start+1}-{end}):\n"
                for j in range(start, end):
                    prefix = "- " if j == i else "  "
                    hunk += f"{prefix}{j+1:4d} | {buggy_lines[j]}\n"
                hunk += f"\n+++ FIXED (lines {start+1}-{end}):\n"
                for j in range(start, end):
                    prefix = "+ " if j == i else "  "
                    hunk += f"{prefix}{j+1:4d} | {fixed_lines[j]}\n"
                return hunk
        return "(No differences found)"

    @staticmethod
    def localization_with_tests_prompt(code: str, failing_tests: str, test_output: str) -> str:
        """
        Localization prompt: LLM identifies buggy line number.
        Format is strict to work with both llama3 and mistral.
        """
        numbered_code = PromptTemplate._add_line_numbers(code)
        
        return (
            "TASK: You are a Java bug localization expert.\n"
            "Review the numbered code below. The failing test reveals a BUG on ONE specific line.\n"
            "Your job is to find and report ONLY the line number of the bug.\n\n"
            "RESPOND WITH EXACTLY ONE LINE:\n"
            "LINE: <number>\n\n"
            "Example responses:\n"
            "LINE: 1797\n"
            "LINE: 542\n\n"
            "FAILING TEST:\n" + (failing_tests or "NONE") + "\n\n"
            "TEST ERROR:\n" + (test_output[:500] if test_output else "NONE") + "\n\n"
            "CODE (with line numbers):\n"
            + numbered_code + "\n\n"
            "NOW RESPOND WITH ONE LINE ONLY (just 'LINE: <number>'):\n"
        )

    @staticmethod
    def patch_classification_with_tests_prompt(buggy: str, fixed: str, failing_tests: str, test_output: str) -> str:
        """
        Strict patch classification. ONLY show diff hunk + minimal context.
        Avoids overwhelming the LLM with 2000+ line files.
        """
        diff_hunk = PromptTemplate._extract_diff_hunk(buggy, fixed, context_lines=8)
        
        return (
            "TASK: Compare buggy vs fixed code. Identify the changed line number and rate the fix.\n\n"
            "YOU MUST RESPOND WITH EXACTLY 3 LINES:\n"
            "BUGGY_LOCATION: <filename>:<line_number>\n"
            "DECISION: ACCEPT or REJECT\n"
            "EXPLANATION: <1-2 sentences>\n\n"
            "FAILING TEST:\n" + (failing_tests or "NONE") + "\n\n"
            "TEST ERROR (first 500 chars):\n" + (test_output[:500] if test_output else "NONE") + "\n\n"
            "DIFF (THE ONLY CHANGE):\n"
            + diff_hunk + "\n\n"
            "RESPOND NOW WITH 3 LINES (no markdown, no extra text):\n"
        )
    @staticmethod
    def localization_prompt(code: str) -> str:
        numbered_code = PromptTemplate._add_line_numbers(code)
        return (
            "TASK: Identify the EXACT line number of the bug.\n\n"
            "YOU MUST RESPOND WITH EXACTLY 3 LINES (no other text):\n"
            "BUGGY_LOCATION: <filename>:<line_number>\n"
            "DECISION: ACCEPT\n"
            "EXPLANATION: <brief explanation>\n\n"
            "CODE (line numbers on left):\n"
            + numbered_code + "\n\n"
            "RESPOND NOW WITH EXACTLY 3 LINES:\n"
        )

    @staticmethod
    def patch_classification_prompt(buggy: str, fixed: str) -> str:
        numbered_buggy = PromptTemplate._add_line_numbers(buggy)
        numbered_fixed = PromptTemplate._add_line_numbers(fixed)
        diff_hunk = PromptTemplate._extract_diff_hunk(buggy, fixed, context_lines=5)
        
        return (
            "TASK: Compare buggy vs fixed code. Identify the changed line and rate the fix.\n\n"
            "YOU MUST RESPOND WITH EXACTLY 3 LINES (no other text):\n"
            "BUGGY_LOCATION: <filename>:<line_number>\n"
            "DECISION: ACCEPT or REJECT\n"
            "EXPLANATION: <brief explanation>\n\n"
            "DIFF HUNK (exact changes):\n" + diff_hunk + "\n\n"
            "BUGGY VERSION (with line numbers):\n" + numbered_buggy + "\n\n"
            "FIXED VERSION (with line numbers):\n" + numbered_fixed + "\n\n"
            "RESPOND NOW WITH EXACTLY 3 LINES:\n"
        )