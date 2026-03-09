from pathlib import Path


def run(workspace_root: str, input_payload: dict) -> dict:
    rel_path = input_payload.get("path", ".")
    query = input_payload["query"]

    target = (Path(workspace_root) / rel_path).resolve()
    root = Path(workspace_root).resolve()

    if root not in target.parents and target != root:
        raise ValueError("Target path is outside workspace_root.")

    if not target.exists():
        raise FileNotFoundError(f"Path not found: {target}")

    matches = []

    if target.is_file():
        files = [target]
    else:
        files = [p for p in target.rglob("*") if p.is_file()]

    for file_path in files:
        try:
            text = file_path.read_text(encoding="utf-8")
        except Exception:
            continue

        for line_no, line in enumerate(text.splitlines(), start=1):
            if query in line:
                matches.append(
                    {
                        "path": str(file_path),
                        "line_number": line_no,
                        "line": line,
                    }
                )

    return {
        "query": query,
        "path": str(target),
        "matches": matches,
        "count": len(matches),
    }
