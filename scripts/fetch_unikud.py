#!/usr/bin/env python3
"""Fetch only pinned UNIKUD model artifacts; no text inputs or model API."""
from pathlib import Path
import argparse
import hashlib
import os
import shutil
import tempfile
from urllib.request import urlopen
from unikud_local import ARTIFACTS, MODEL_ID

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output', type=Path, default=Path.home()/'.cache/unikud/model')
    args = ap.parse_args()
    dest = args.output.expanduser().resolve()
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.mkdir(mode=0o700, exist_ok=True)
    repo, revision = MODEL_ID.split('@')
    for name, expected in ARTIFACTS.items():
        target = dest / name
        if target.exists():
            with target.open('rb') as cur:
                if hashlib.file_digest(cur,'sha256').hexdigest() != expected:
                    raise SystemExit(f'Existing artifact checksum mismatch: {name}; choose a clean directory.')
            continue
        tmp = None
        try:
            with urlopen(f'https://huggingface.co/{repo}/resolve/{revision}/{name}', timeout=45) as response:
                with tempfile.NamedTemporaryFile(dir=dest, prefix='.download-', delete=False) as out:
                    tmp=Path(out.name)
                    shutil.copyfileobj(response,out,1024*1024)
            with tmp.open('rb') as check:
                if hashlib.file_digest(check,'sha256').hexdigest() != expected:
                    raise SystemExit(f'Download checksum mismatch: {name}')
            os.replace(tmp,target)
        finally:
            if tmp is not None:
                tmp.unlink(missing_ok=True)
    print(dest)

if __name__=='__main__':
    main()
