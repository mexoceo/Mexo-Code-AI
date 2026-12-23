"""Local tools for Mexo Code AI. Original code, Made by Mexo."""
import os, subprocess, pathlib

ROOT = pathlib.Path.cwd()

def _safe(path):
    p = (ROOT / path).resolve()
    if ROOT.resolve() not in p.parents and p != ROOT.resolve():
        raise ValueError("Path outside workspace: " + path)
    return p

def read_file(path):
    p = _safe(path)
    return p.read_text(encoding="utf-8", errors="replace")[:20000]

def write_file(path, content):
    p = _safe(path); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return f"Wrote {path} ({len(content)} chars)"

def edit_file(path, old, new):
    p = _safe(path); text = p.read_text(encoding="utf-8")
    if old not in text:
        return "ERROR: old text not found in " + path
    p.write_text(text.replace(old, new, 1), encoding="utf-8")
    return f"Edited {path}"

def search_files(query):
    hits = []
    for dirpath, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "node_modules")]
        for f in files:
            fp = pathlib.Path(dirpath) / f
            try:
                for i, line in enumerate(fp.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                    if query.lower() in line.lower():
                        hits.append(f"{fp.relative_to(ROOT)}:{i}: {line.strip()[:160]}")
                        if len(hits) >= 50: return "\n".join(hits)
            except Exception:
                pass
    return "\n".join(hits) or "No matches"

def list_files(path="."):
    p = _safe(path)
    return "\n".join(sorted(str(x.relative_to(ROOT)) for x in p.rglob("*") if ".git" not in x.parts)[:200])

def run_bash(command, approve=None):
    if approve is not None and not approve(command):
        return "User denied this command."
    r = subprocess.run(command, shell=True, cwd=ROOT, capture_output=True, text=True, timeout=120)
    out = (r.stdout + r.stderr)[:8000]
    return f"exit={r.returncode}\n{out}"

TOOL_DEFS = [
    {"type": "function", "function": {"name": "read_file", "description": "Read a file", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
    {"type": "function", "function": {"name": "write_file", "description": "Create or overwrite a file", "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}}},
    {"type": "function", "function": {"name": "edit_file", "description": "Replace old text with new text in a file", "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "old": {"type": "string"}, "new": {"type": "string"}}, "required": ["path", "old", "new"]}}},
    {"type": "function", "function": {"name": "search_files", "description": "Search text in files", "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}},
    {"type": "function", "function": {"name": "list_files", "description": "List files", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}}}},
    {"type": "function", "function": {"name": "run_bash", "description": "Run a shell command (needs user approval)", "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}},
]

def dispatch(name, args, approve=None):
    try:
        if name == "read_file": return read_file(args["path"])
        if name == "write_file": return write_file(args["path"], args["content"])
        if name == "edit_file": return edit_file(args["path"], args["old"], args["new"])
        if name == "search_files": return search_files(args["query"])
        if name == "list_files": return list_files(args.get("path", "."))
        if name == "run_bash": return run_bash(args["command"], approve)
        return "ERROR: unknown tool " + name
    except Exception as e:
        return "ERROR: " + str(e)
