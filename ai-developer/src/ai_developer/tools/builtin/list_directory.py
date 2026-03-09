from pathlib import Path


def run(workspace_root: str, input_payload: dict) -> dict:
    rel_path = input_payload.get("path", ".")
    target = (Path(workspace_root) / rel_path).resolve()
    root = Path(workspace_root).resolve()

    if root not in target.parents and target != root:
        raise ValueError("Target path is outside workspace_root.")

    if not target.exists():
        raise FileNotFoundError(f"Directory not found: {target}")

    if not target.is_dir():
        raise NotADirectoryError(f"Not a directory: {target}")

    items = []
    for entry in sorted(target.iterdir(), key=lambda p: p.name.lower()):
        items.append(
            {
                "name": entry.name,
                "is_dir": entry.is_dir(),
                "is_file": entry.is_file(),
            }
        )

    return {
        "path": str(target),
        "items": items,
        "count": len(items),
    }
