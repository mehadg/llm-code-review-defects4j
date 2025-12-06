import requests
import json

class LLMClient:
    def __init__(self, config):
        self.api_url = config['api_url']
        self.api_key = config['api_key']
        self.model = config['model']

    def send_prompt(self, prompt):
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
        data = {
            'model': self.model,
            'prompt': prompt
        }
        response = requests.post(self.api_url, headers=headers, data=json.dumps(data))
        return response.json()

    def get_response(self, prompt):
        response = self.send_prompt(prompt)
        return response.get('choices', [{}])[0].get('text', '')

    def evaluate_code(self, code_snippet):
        prompt = f"Evaluate the following code for bugs:\n{code_snippet}"
        return self.get_response(prompt)