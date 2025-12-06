{
  "content": "class Config:\n    API_KEY = 'your_api_key_here'\n    MODEL_NAME = 'llama3'\n    TIMEOUT = 30\n    MAX_TOKENS = 512\n    TEMPERATURE = 0.7\n    TOP_P = 0.9\n\n    @staticmethod\n    def get_model_config():\n        return {\n            'model_name': Config.MODEL_NAME,\n            'max_tokens': Config.MAX_TOKENS,\n            'temperature': Config.TEMPERATURE,\n            'top_p': Config.TOP_P\n        }",
  "file_path": "/llm-defects4j-eval/llm-defects4j-eval/eval/llm_interface/config.py"
}