# src/benchmarks.py
import json, os
from typing import List, Dict, Any

class BenchmarkClient:
    def __init__(self, provider: str='local', path: str='../data/benchmarks.json'):
        self.provider = provider
        self.path = path

    def get_channel_benchmarks(self, channels: List[str]) -> Dict[str, Dict[str, Any]]:
        if self.provider=='local' and os.path.exists(self.path):
            with open(self.path,'r',encoding='utf-8') as f:
                data = json.load(f)
            return {c: data.get(c,{}) for c in channels}
        default = {'median_conv_per_dollar': 0.02, 'median_roi': 1.5}
        return {c: default for c in channels}
