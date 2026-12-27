"""Statically inspect direct AKShare calls. Never import the scanned project."""

import argparse
import ast
import json
import os
from pathlib import Path

from .analysis import MAPPING, assess

SKIP = {".git", ".venv", "venv", "site-packages", "node_modules", "__pycache__"}
DEFAULT_REPORT = "quantdash-migration-report.html"


def _calls(file):
    tree = ast.parse(file.read_bytes())
    modules = set()
    names = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "akshare":
                    modules.add(alias.asname or alias.name)
        elif (
            isinstance(node, ast.ImportFrom)
            and node.module == "akshare"
            and not node.level
        ):
            for alias in node.names:
                names[alias.asname or alias.name] = alias.name
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        if (
            isinstance(func, ast.Attribute)
            and isinstance(func.value, ast.Name)
            and func.value.id in modules
        ):
            yield func.attr, node
        elif isinstance(func, ast.Name) and func.id in names:
            yield names[func.id], node


def scan(file):
    """Keep the original JSON Lines contract for callers of scan()."""
    for method, node in _calls(file):
        yield {
            "file": str(file),
            "line": node.lineno,
            "call": method,
            "target": MAPPING.get(method),
            "review": "核对参数、列、单位与权限" if method in MAPPING else "保留原调用",
        }


def _files(path, on_error):
    if SKIP.intersection(path.parts):
        return
    if path.is_file():
        yield path
        return
    for root, dirs, files in os.walk(path, onerror=on_error):
        folder = Path(root)
        dirs[:] = sorted(
            d for d in dirs if d not in SKIP and not (folder / d).is_symlink()
        )
        for name in sorted(files):
            file = folder / name
            if name.endswith(".py") and not file.is_symlink() and file.is_file():
                yield file


def _json_lines(path):
    def failed(file):
        print(json.dumps({"file": str(file), "error": "cannot parse"}))

    for file in sorted(_files(path, lambda exc: failed(exc.filename))):
        try:
            for row in scan(file):
                print(json.dumps(row, ensure_ascii=False))
        except (OSError, SyntaxError, UnicodeError, RecursionError, ValueError):
            failed(file)


def _html(path, output):
    from .report import Finding, render, summary

    base = path.parent if path.is_file() else path
    errors = []
    findings = []
    parsed = 0

    def failed(exc):
        errors.append(Path(exc.filename).relative_to(base).as_posix())

    for file in _files(path, failed):
        relative = file.relative_to(base).as_posix()
        try:
            calls = list(_calls(file))
        except (OSError, SyntaxError, UnicodeError, RecursionError, ValueError):
            errors.append(relative)
            continue
        parsed += 1
        for method, node in sorted(calls, key=lambda item: item[1].lineno):
            status, reason = assess(method, node)
            findings.append(
                Finding(
                    relative, node.lineno, method, MAPPING.get(method), status, reason
                )
            )
    report = render(parsed, findings, errors)
    # Exclusive creation also protects existing source files, hard links and symlinks.
    with output.open("x", encoding="utf-8", errors="replace") as stream:
        stream.write(report)
    print(
        f"已解析 {parsed} 个文件 · {summary(findings)} · 读取或解析失败 {len(errors)} 项"
    )
    print(f"报告已生成 {output}")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="在本机静态检查 AKShare 调用，默认逐行输出 JSON。"
    )
    parser.add_argument("command", choices=["scan"])
    parser.add_argument("path", type=Path, help="Python 文件或项目目录")
    parser.add_argument(
        "--html",
        nargs="?",
        const=Path(DEFAULT_REPORT),
        type=Path,
        metavar="PATH",
        help=f"生成离线 HTML 报告，默认写入 {DEFAULT_REPORT}，不覆盖已有文件",
    )
    args = parser.parse_args(argv)
    if args.path.is_symlink() or not (args.path.is_file() or args.path.is_dir()):
        parser.error("请提供存在的文件或目录，不能使用符号链接")
    if args.html is None:
        _json_lines(args.path)
        return
    if args.html.suffix.lower() not in {".html", ".htm"}:
        parser.error("报告路径须以 .html 或 .htm 结尾")
    try:
        _html(args.path, args.html)
    except FileExistsError:
        parser.error("报告已存在，请用 --html 另选一个文件名")
    except OSError as exc:
        parser.error(f"无法写入报告，请检查目录及权限 ({exc.strerror})")


if __name__ == "__main__":
    main()
