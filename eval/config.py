import yaml
import os
from pathlib import Path
from typing import Dict, Any

class EvalConfig:
    def __init__(self, config_path: str = None):
        if config_path is None:
            config_path = "eval/eval_config.yaml"
        
        with open(config_path, 'r') as f:
            self.cfg = yaml.safe_load(f)
    
    @property
    def data_root(self) -> str:
        return self.cfg['data']['root']
    
    @property
    def output_dir(self) -> str:
        return self.cfg['output']['dir']
    
    @property
    def models(self) -> Dict[str, Any]:
        return self.cfg['models']
    
    @property
    def inference(self) -> Dict[str, Any]:
        return self.cfg['inference']
    
    @property
    def contexts(self) -> list:
        return self.cfg['run']['contexts']
    
    @property
    def tasks(self) -> list:
        return self.cfg['run']['tasks']

    def get_model_config(self, model_name: str) -> Dict[str, Any]:
        return self.models.get(model_name, {})