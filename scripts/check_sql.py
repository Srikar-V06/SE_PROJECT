"""Reject runtime-built statements at SQLite execution sites in application code."""

import ast
from pathlib import Path


def violations(path, root):
    source = path.read_text(encoding="utf-8")
    for call in ast.walk(ast.parse(source)):
        if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Attribute):
            continue
        method = call.func.attr
        if method not in {"execute", "executemany", "executescript"}:
            continue
        if not call.args:
            # The service's keyword-only IdempotencyService.execute is not SQLite.
            if method == "execute" and any(kw.arg == "action" for kw in call.keywords):
                continue
            yield call.lineno
            continue
        statement = call.args[0]
        if isinstance(statement, ast.Constant) and isinstance(statement.value, str):
            continue
        if (
            path.relative_to(root).as_posix() == "ledger_api/db/connection.py"
            and method == "executescript"
            and ast.unparse(statement) == "migration.read_text(encoding='utf-8')"
        ):
            continue
        yield call.lineno


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1] / "src"
    errors = [
        f"{path.relative_to(root)}:{line}: use literal SQL and bind values"
        for path in sorted(root.rglob("*.py"))
        for line in violations(path, root)
    ]
    print("\n".join(errors) or "SQL parameter-binding check: PASS")
    raise SystemExit(bool(errors))
