import argparse, ast, json
from pathlib import Path


def scan(file):
    tree = ast.parse(file.read_bytes())
    modules = set()
    names = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.name == "akshare":
                    modules.add(a.asname or a.name)
        if isinstance(n, ast.ImportFrom) and n.module == "akshare":
            for a in n.names:
                names[a.asname or a.name] = a.name
    for n in ast.walk(tree):
        if not isinstance(n, ast.Call):
            continue
        f = n.func
        method = (
            f.attr
            if isinstance(f, ast.Attribute)
            and isinstance(f.value, ast.Name)
            and f.value.id in modules
            else names.get(getattr(f, "id", ""))
        )
        if method:
            mapped = {
                "stock_zh_a_hist": "history",
                "stock_zh_a_hist_em": "history",
                **{
                    x: x
                    for x in [
                        "stock_zh_a_spot_em",
                        "stock_zh_a_hist_min_em",
                        "fund_etf_hist_em",
                        "stock_hk_hist",
                        "stock_us_hist",
                    ]
                },
            }
            yield dict(
                file=str(file),
                line=n.lineno,
                call=method,
                target=mapped.get(method),
                review="核对参数、列、单位与权限" if method in mapped else "保留原调用",
            )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=["scan"])
    p.add_argument("path", type=Path)
    a = p.parse_args()
    if not a.path.exists():
        p.error("path not found")
    for f in [a.path] if a.path.is_file() else sorted(a.path.rglob("*.py")):
        if f.is_symlink() or set(f.parts) & {
            ".git",
            ".venv",
            "venv",
            "site-packages",
            "node_modules",
        }:
            continue
        try:
            for row in scan(f):
                print(json.dumps(row, ensure_ascii=False))
        except (OSError, SyntaxError, UnicodeError):
            print(json.dumps(dict(file=str(f), error="cannot parse")))
