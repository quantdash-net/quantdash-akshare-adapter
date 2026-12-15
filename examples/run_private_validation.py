"""Foreground-only entrypoint. The key is never a terminal command argument."""

import getpass
import os
import sys
import warnings

from validate_live import main


if __name__ == "__main__":
    if not sys.stdin.isatty():
        sys.exit("BLOCKED: run in an interactive foreground terminal")
    warnings.filterwarnings("error", category=getpass.GetPassWarning)
    try:
        key = getpass.getpass("QuantDash 测试 Key（输入不会显示）：").strip()
    except (EOFError, KeyboardInterrupt, getpass.GetPassWarning):
        sys.exit("BLOCKED: could not read a hidden key")
    if not key:
        sys.exit("BLOCKED: no key was entered")
    old = os.environ.get("QUANTDASH_API_KEY")
    os.environ["QUANTDASH_API_KEY"] = key
    del key
    try:
        result = main()
    finally:
        if old is None:
            os.environ.pop("QUANTDASH_API_KEY", None)
        else:
            os.environ["QUANTDASH_API_KEY"] = old
    print("LIVE VALIDATION:", "PASS" if result == 0 else "FAIL")
    sys.exit(result)
