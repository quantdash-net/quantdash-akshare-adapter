import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date, timedelta
from html import unescape
from pathlib import Path

from quantdash_akshare.cli import main


class TestReportCLI(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.project = self.root / "project"
        self.project.mkdir()

    def scan(self, path, *options):
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertIsNone(main(["scan", str(path), *options]))
        return output.getvalue()

    def test_without_html_keeps_json_lines_including_errors(self):
        script = self.project / "a.py"
        script.write_text(
            "import akshare as ak\nak.stock_zh_a_hist()\nak.unmapped()\n",
            encoding="utf-8",
        )
        broken = self.project / "b.py"
        broken.write_bytes(b"def bad(")
        rows = self.scan(self.project).splitlines()
        self.assertEqual(
            [json.loads(row) for row in rows],
            [
                {
                    "file": str(script),
                    "line": 2,
                    "call": "stock_zh_a_hist",
                    "target": "history",
                    "review": "核对参数、列、单位与权限",
                },
                {
                    "file": str(script),
                    "line": 3,
                    "call": "unmapped",
                    "target": None,
                    "review": "保留原调用",
                },
                {"file": str(broken), "error": "cannot parse"},
            ],
        )
        self.assertEqual(set(self.project.iterdir()), {script, broken})

    def test_default_report_is_created_in_working_directory_only_once(self):
        script = self.project / "example.py"
        script.write_bytes(b"import akshare as ak\nak.stock_zh_a_hist_em()\n")
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(self.root)
        self.scan(script, "--html")
        report = self.root / "quantdash-migration-report.html"
        self.assertIn("example.py", report.read_text(encoding="utf-8"))
        report.write_bytes(b"existing report")
        self.assert_usage_error(script)
        self.assertEqual(report.read_bytes(), b"existing report")

    def assert_usage_error(self, path, report=None):
        args = ["scan", str(path), "--html"]
        if report is not None:
            args.append(str(report))
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            main(args)
        self.assertEqual(error.exception.code, 2)

    def test_rejects_wrong_suffix_and_existing_output(self):
        for name in ("report", "report.html.py", "report.txt"):
            with self.subTest(name=name):
                report = self.root / name
                self.assert_usage_error(self.project, report)
                self.assertFalse(report.exists())
        report = self.root / "custom.htm"
        report.write_bytes(b"keep this")
        self.assert_usage_error(self.project, report)
        self.assertEqual(report.read_bytes(), b"keep this")

    def test_report_shows_findings_and_parse_failures_without_source_or_secrets(self):
        folder = self.project / "models"
        folder.mkdir()
        script = folder / "a&b.py"
        start = (date.today() - timedelta(days=30)).strftime("%Y%m%d")
        end = (date.today() - timedelta(days=3)).strftime("%Y%m%d")
        source = (
            "import akshare as ak\n"
            "raise RuntimeError('must_not_run')\n"
            + "\n"
            * 134
            + f"ak.stock_zh_a_hist(symbol='601876', start_date='{start}', end_date='{end}')\n"
            "ak.stock_zh_a_spot_em()\n"
            "ak.unmapped(token='private_argument')\n"
        )
        script.write_bytes(source.encode())
        (folder / "bad&file.py").write_bytes(b"def confidential_broken(")
        for name in (".venv", "node_modules"):
            ignored = self.project / name
            ignored.mkdir()
            (ignored / "ignored.py").write_bytes(b"import akshare as a\na.hidden()\n")

        report = self.root / "review.htm"
        output = self.scan(self.project, "--html", str(report))
        for category in ("可先对照", "需核对", "保留原调用"):
            self.assertIn(f"{category} 1", output)
        self.assertEqual(script.read_bytes(), source.encode())
        page = report.read_text(encoding="utf-8")
        visible = unescape(page).replace("\\", "/")
        for item in (
            "可先对照",
            "需核对",
            "保留原调用",
            "models/a&b.py:137",
            "models/bad&file.py",
            "stock_zh_a_hist",
            "stock_zh_a_spot_em",
            "unmapped",
        ):
            self.assertIn(item, visible)
        for item in (
            self.root.name,
            "ignored.py",
            "601876",
            start,
            end,
            "private_argument",
            "must_not_run",
            "confidential_broken",
            "import akshare",
        ):
            self.assertNotIn(item, visible)
        self.assertNotIn("a&b.py", page)
        self.assertNotIn("bad&file.py", page)
        # A normal link may be opened intentionally, but loading the report is local.
        self.assertNotRegex(
            page,
            r"(?i)(?:\b(?:src|srcset)\s*=|<link\b[^>]*href\s*=|url\(|@import)"
            r"""\s*['"]?(?:https?:)?//""",
        )

    @unittest.skipIf(os.name == "nt", "Windows forbids angle brackets in filenames")
    def test_filenames_cannot_inject_html_even_on_parse_failure(self):
        (self.project / "<b>call.py").write_bytes(
            b"import akshare as ak\nak.unmapped()\n"
        )
        (self.project / "<b>error.py").write_bytes(b"def bad(")
        report = self.root / "escaped.html"
        self.scan(self.project, "--html", str(report))
        page = report.read_text(encoding="utf-8")
        for name in ("<b>call.py", "<b>error.py"):
            self.assertIn(name, unescape(page))
            self.assertNotIn(name, page)

    def test_distinguish_no_files_no_calls_and_no_mapping(self):
        script = self.project / "sample.py"
        for index, (source, text) in enumerate(
            [
                (None, "没有成功解析"),
                (b"print('hello')", "未识别到直接调用"),
                (b"import akshare as ak\nak.unknown()", "暂无适配入口"),
            ]
        ):
            with self.subTest(text=text):
                if source is not None:
                    script.write_bytes(source)
                report = self.root / f"empty-{index}.html"
                self.scan(self.project, "--html", str(report))
                page = report.read_text(encoding="utf-8")
                self.assertIn(text, page)
                self.assertIn('<section hidden aria-label="实测指引">', page)

    def test_ignores_symlink_to_outside_source(self):
        external = self.root / "external.py"
        external.write_bytes(b"import akshare as ak\nak.external_call()\n")
        try:
            (self.project / "alias.py").symlink_to(external)
        except (OSError, NotImplementedError):
            self.skipTest("Symlink creation unavailable on this system")
        report = self.root / "empty.html"
        self.scan(self.project, "--html", str(report))
        page = report.read_text(encoding="utf-8")
        self.assertNotIn("external_call", page)
        self.assertNotIn("alias.py", page)
