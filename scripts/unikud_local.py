"""Offline, pinned UNIKUD adapter for the shared vowel pass."""
from __future__ import annotations
import hashlib
import os
from pathlib import Path

MODEL_ID = 'malper/unikud@73fdb7a158634826a73b66846d1b743fd700e990'
MAX_INPUT = 2046
ARTIFACTS = {
    'config.json': '1905fe6c943eb67c094a4360196f769c0dbed5f15e55176a6bfcc59901b9c4fd',
    'special_tokens_map.json': '63ade5ba36d52c1243ecf9f93e44cd8831595f076556c78982db89268e875a81',
    'tokenizer_config.json': 'e625b6f81e3eee5689cd5b8e26713c4f557c18ce5383d9f9fce700dbf6db8c52',
    'pytorch_model.bin': '479724d10596d526cfa5a82cf7f40a774f3a165936cd981e24dc99f24f20efcc',
}

class UnikudLocal:
    def __init__(self, model_directory: Path, threads: int):
        self.model_directory = model_directory.resolve()
        self.threads = threads
        self.model = None
        self.calls = 0
        self.cache_hits = 0

    def predict(self, unpointed: str) -> str:
        if len(unpointed) > MAX_INPUT:
            raise ValueError('UNIKUD input exceeds 2,046 codepoints.')
        if self.model is None:
            for filename, expected in ARTIFACTS.items():
                with (self.model_directory / filename).open('rb') as handle:
                    if hashlib.file_digest(handle, 'sha256').hexdigest() != expected:
                        raise ValueError(f'UNIKUD artifact checksum mismatch: {filename}')
            os.environ.update({'HF_HUB_OFFLINE': '1', 'TRANSFORMERS_OFFLINE': '1',
                               'TORCH_FORCE_WEIGHTS_ONLY_LOAD': '1', 'CUDA_VISIBLE_DEVICES': ''})
            import torch
            from unikud.framework import Unikud
            if self.threads:
                torch.set_num_threads(self.threads)
                torch.set_num_interop_threads(1)
            self.torch = torch
            self.model = Unikud(str(self.model_directory), device='cpu')
            self.model.model.eval()
        self.calls += 1
        with self.torch.inference_mode():
            # Stock UNIKUD may drop source consonants as part of its spelling
            # conversion. Lock them for both display and phonetic output.
            return self.model(unpointed, d_thresh=1.0)
