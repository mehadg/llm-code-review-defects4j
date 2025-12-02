# llm-code-review-defects4j
LLM-Based Code Review Using Defects4J

This repository contains the implementation, scripts, and methodology for evaluating how accurately Large Language Models (LLMs) can identify faulty code regions in real-world Java bugs from the Defects4J benchmark.
The project reproduces a realistic developer debugging scenario by providing each LLM with the same information a developer sees when tests fail: the buggy code, the failing test cases, and the full test execution output.

Project Overview

The goal of this study is to answer the research question:

RQ1 — How accurately can large language models identify the faulty code regions in real-world Java bugs?

To evaluate this, we:

Extract all buggy versions from Defects4J.

Run the test suite on each buggy version to collect failure information.

Extract the buggy source files, failing tests, and test output.

Feed this context into LLMs (Llama3 and Mistral-7B-Instruct).

Parse each LLM’s output and compare it against the ground-truth developer patches.

Compute accuracy and generate the final evaluation.


Requirements:

WSL Ubuntu (with systemd=true)

Defects4J installed and configured

Ollama installed in Ubuntu

LLM models:

llama3

mistral:7b-instruct

Python 3.8+

Usage
1. Generate LLM Context for All Bugs

Extract buggy code, failing tests, and test output:

chmod +x scripts/generate_llm_context.sh
./scripts/generate_llm_context.sh


This creates a complete debugging context for every reproducible bug.

2. Run LLM Code Reviews

Feed each bug's context to a chosen LLM:

python3 scripts/run_llm_reviews.py


Each review is saved as a JSON file.

3. Compute Accuracy

Compare LLM predictions with developer-written patches:

python3 scripts/compare_reviews.py


This outputs the accuracy for RQ1.

Research Context:

This project aims to replicate the developer debugging workflow using LLMs and evaluate fault localization accuracy across multiple Java projects.
