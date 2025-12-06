# llm-defects4j-eval

## Overview
The `llm-defects4j-eval` project is designed to evaluate Large Language Models (LLMs) on Java bugs sourced from the Defects4J dataset. This project utilizes Python for evaluation scripts and Bash for data extraction, ensuring compatibility with Llama3 and Mistral 7B instruct models.

## Project Structure
```
llm-defects4j-eval
├── data
│   ├── defects4j
│   │   ├── raw
│   │   └── extracted
│   └── metadata
├── scripts
│   ├── extract
│   │   ├── extract_defects4j.sh
│   │   └── checkout_and_patch.sh
│   └── setup
│       └── install_defects4j.sh
├── eval
│   ├── prompts
│   │   └── templates.py
│   ├── llm_interface
│   │   ├── llm_client.py
│   │   └── config.py
│   ├── evaluate.py
│   └── metrics
│       └── metrics.py
├── models
│   ├── llama3
│   │   └── config.yaml
│   └── mistral7b-instruct
│       └── config.yaml
├── experiments
│   ├── configs
│   │   └── eval_config.yaml
│   └── runs
├── results
│   ├── raw_results
│   └── aggregated
├── tools
│   ├── docker
│   │   └── Dockerfile
│   └── ci
│       └── run_pipeline.sh
├── tests
│   ├── unit
│   │   └── test_evaluate.py
│   └── integration
│       └── test_extract.sh
├── .gitignore
├── requirements.txt
├── LICENSE
└── README.md
```

## Setup Instructions
1. **Clone the Repository**
   ```bash
   git clone <repository-url>
   cd llm-defects4j-eval
   ```

2. **Install Dependencies**
   Ensure you have Python and Bash installed. Then, install the required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Defects4J**
   Run the installation script to set up the Defects4J framework:
   ```bash
   bash scripts/setup/install_defects4j.sh
   ```

4. **Extract Data**
   Use the extraction scripts to obtain the necessary data from Defects4J:
   ```bash
   bash scripts/extract/extract_defects4j.sh
   ```

5. **Run Evaluations**
   Execute the evaluation pipeline:
   ```bash
   bash tools/ci/run_pipeline.sh
   ```

## Usage Guidelines
- Modify the configuration files in the `models` and `experiments/configs` directories to adjust model parameters and evaluation settings.
- Review the results in the `results` directory after running the evaluation pipeline.

## License
This project is licensed under the MIT License. See the LICENSE file for more details.