from pathlib import Path


def run(workspace_root: str, input_payload: dict) -> dict:
    rel_path = input_payload["path"]

    target = (Path(workspace_root) / rel_path).resolve()
    root = Path(workspace_root).resolve()

    if root not in target.parents and target != root:
        raise ValueError("Target path is outside workspace_root.")

    if not target.exists():
        raise FileNotFoundError(f"File not found: {target}")

    if not target.is_file():
        raise IsADirectoryError(f"Not a file: {target}")

    content = target.read_text(encoding="utf-8")

    return {
        "path": str(target),
        "content": content,
        "size_bytes": len(content.encode("utf-8")),
    }
