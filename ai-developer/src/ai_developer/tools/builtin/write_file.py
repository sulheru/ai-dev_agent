from pathlib import Path


def run(workspace_root: str, input_payload: dict) -> dict:
    rel_path = input_payload["path"]
    content = input_payload["content"]

    target = (Path(workspace_root) / rel_path).resolve()
    root = Path(workspace_root).resolve()

    if root not in target.parents and target != root:
        raise ValueError("Target path is outside workspace_root.")

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")

    return {
        "path": str(target),
        "bytes_written": len(content.encode("utf-8")),
    }
