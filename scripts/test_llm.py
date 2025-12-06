#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import argparse
from eval.config import EvalConfig
from eval.llm_interface import get_llm_client

p=argparse.ArgumentParser(); p.add_argument("--model", required=True); p.add_argument("--config", default="eval/eval_config.yaml")
args=p.parse_args()
cfg=EvalConfig(args.config)
client = get_llm_client(args.model, cfg.get_model_config(args.model))
print(client.generate("Ping: respond with exactly 'OK' on a single line"))