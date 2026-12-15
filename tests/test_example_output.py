import os
from pathlib import Path
import subprocess
import sys
from unittest import TestCase


class TestOfflineDemoOutput(TestCase):
    def run_demo(self, encoding):
        root = Path(__file__).resolve().parents[1]
        env = os.environ.copy()
        for name in ("QUANTDASH_API_KEY", "QUANTDASH_APIKEY"):
            env.pop(name, None)
        env["PYTHONIOENCODING"] = encoding
        env["PYTHONUTF8"] = "0"
        result = subprocess.run(
            [sys.executable, str(root / "examples" / "offline_demo.py")],
            cwd=root,
            env=env,
            capture_output=True,
            check=True,
            timeout=30,
        )
        self.assertFalse(result.stderr)
        return result.stdout.decode(encoding).strip()

    def test_utf8_output_keeps_existing_chinese_summary(self):
        self.assertEqual(self.run_demo("utf-8"), "模拟数据： 21 行；20 日均线尾值： 11.05")

    def test_narrow_stdout_preserves_data_in_ascii(self):
        for encoding in ("cp1252", "ascii"):
            with self.subTest(encoding=encoding):
                self.assertEqual(
                    self.run_demo(encoding),
                    "Synthetic data: 21 rows; final MA20: 11.05",
                )
