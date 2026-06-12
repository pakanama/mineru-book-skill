#!/usr/bin/env python3
"""Check that all dependencies are satisfied."""

import os
import sys
import importlib

EXIT = 0

def _check_package(name: str, pip_name: str):
    global EXIT
    try:
        importlib.import_module(name)
        print(f"  [OK] {pip_name}")
    except ImportError:
        print(f"  [MISS] {pip_name}")
        EXIT = 1

def _check_env(var: str):
    global EXIT
    if os.environ.get(var):
        print(f"  [OK] {var} is set")
    else:
        print(f"  [MISS] {var} is not set")
        EXIT = 1


print("Python packages:")
_check_package("mineru", "mineru-open-sdk")
_check_package("openai", "openai")
_check_package("pypdf", "pypdf")
_check_package("click", "click")

print("\nEnvironment variables:")
_check_env("MINERU_API_TOKEN")
_check_env("LLM_API_KEY")

sys.exit(EXIT)
