"""Claude Code runs this when a chat is about to ask for a permission (hook in ~/.claude/settings.json).
It only leaves a note for helper.py, which rings if nobody is at the PC. It never answers the question itself.
"python event.py install" adds the hook, "python event.py remove" takes it out again. Other settings stay as they are."""
import json, sys, time, uuid
from pathlib import Path

ME = Path(__file__).resolve()


def note():
    m = json.loads(sys.stdin.buffer.read())
    d = ME.parent / "events"
    d.mkdir(exist_ok=True)
    a = m.get("tool_input") or {}
    f = d / f"{uuid.uuid4().hex}.tmp"
    f.write_text(json.dumps({"session": m["session_id"], "tool": str(m.get("tool_name", ""))[:80], "about": str(a.get("description") or "")[:200], "at": time.time()}), encoding="utf-8")
    f.rename(f.with_suffix(".json"))


def hook(add, file=Path.home() / ".claude" / "settings.json"):
    s = json.loads(file.read_text(encoding="utf-8-sig")) if file.exists() else {}
    hooks = s.setdefault("hooks", {})
    mine = lambda h: str(ME) in (h.get("args") or [])
    groups = [{**g, "hooks": [h for h in g.get("hooks", []) if not mine(h)]} if any(map(mine, g.get("hooks", []))) else g for g in hooks.get("PermissionRequest", [])]
    groups = [g for g in groups if g.get("hooks")]
    if add:
        groups.append({"hooks": [{"type": "command", "command": str(Path(sys.executable).with_name("pythonw.exe")), "args": [str(ME)], "async": True, "timeout": 10}]})
    if groups:
        hooks["PermissionRequest"] = groups
    else:
        hooks.pop("PermissionRequest", None)
    if not hooks:
        del s["hooks"]
    if not add and not file.exists():
        return
    file.parent.mkdir(exist_ok=True)
    t = file.with_name("settings.seek-phone.tmp")
    t.write_text(json.dumps(s, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    t.replace(file)


if __name__ == "__main__":
    if sys.argv[1:] in (["install"], ["remove"]):
        hook(sys.argv[1] == "install")
    else:
        try:
            note()
        except Exception:
            pass  # never get in Claude Code's way
