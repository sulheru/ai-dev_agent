# AI-Developer — Changelog

## 2026-03-10 — V2.1.B Tool Safety

### Added
- shell_safety module for exec_shell validation
- unit tests for shell safety
- unit tests for exec_shell policy

### Changed
- exec_shell now runs with shell=False
- commands parsed with shlex.split
- cwd restricted to workspace
- stdout/stderr truncated
- timeout configurable

### Security
- command allowlist enforced
- shell operators blocked
- workspace escape prevented

### Tests
pytest suite fully green (1 expected xfail)
