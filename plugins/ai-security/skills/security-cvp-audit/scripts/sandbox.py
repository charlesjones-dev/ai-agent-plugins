#!/usr/bin/env python3
"""Turn Claude Code's Bash sandbox on for one project, and back off.

    python3 sandbox.py status    show which settings files touch the sandbox, and what loosens it
    python3 sandbox.py probe     try to write to the home folder, and say whether the sandbox blocked it
    python3 sandbox.py on        turn on the strict sandbox in .claude/settings.local.json
    python3 sandbox.py off       put the earlier sandbox settings back

Claude Code reloads that file while a session runs, so `on` takes effect within seconds. `off` is
for the user to run: a sandboxed command can't write to the file. Standard library only.
"""

import errno
import json
import os
import stat
import subprocess
import sys
from pathlib import Path

STRICT = {"enabled": True, "autoAllowBashIfSandboxed": True, "allowUnsandboxedCommands": False}
LISTS = ("excludedCommands", "allowUnsandboxedCommands", "enableWeakerNestedSandbox", "enableWeakerNetworkIsolation")
NESTED = {"filesystem": ("allowWrite", "allowRead"),
          "network": ("allowedDomains", "allowUnixSockets", "allowAllUnixSockets", "allowLocalBinding", "allowMachLookup",
                      "httpProxyPort", "socksProxyPort")}


def git(*args):
    done = subprocess.run(["git", *args], capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 else None


def load(path):
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8") or "{}")
    if not isinstance(data, dict):
        raise ValueError(f"{path} doesn't hold a JSON object")
    return data


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def loosening(data):
    """Entries in one settings file that widen what a sandboxed command can do."""
    sandbox = data.get("sandbox") if isinstance(data.get("sandbox"), dict) else {}
    found = [f"sandbox.{key}" for key in LISTS if sandbox.get(key)]
    if sandbox.get("enabled") is False:
        found.append("sandbox.enabled: false")
    for group, keys in NESTED.items():
        inner = sandbox.get(group) if isinstance(sandbox.get(group), dict) else {}
        found += [f"sandbox.{group}.{key}" for key in keys if inner.get(key)]
    permissions = data.get("permissions") if isinstance(data.get("permissions"), dict) else {}
    if permissions.get("additionalDirectories"):
        found.append("permissions.additionalDirectories")
    found += [f"permissions.allow: {rule}" for rule in permissions.get("allow") or []
              if isinstance(rule, str) and rule.startswith(("Edit(", "WebFetch("))]
    return found


def status(root):
    strict = "not set"
    for path in (Path.home() / ".claude" / "settings.json", root / ".claude" / "settings.json", root / ".claude" / "settings.local.json"):
        data = load(path)
        sandbox = data.get("sandbox") if isinstance(data.get("sandbox"), dict) else {}
        print(f"{path}: enabled={sandbox.get('enabled', 'not set')}, "
              f"allowUnsandboxedCommands={sandbox.get('allowUnsandboxedCommands', 'not set')}")
        strict = sandbox.get("allowUnsandboxedCommands", strict)
        for item in loosening(data):
            print(f"  loosens the sandbox: {item}")
    print("strict mode: " + {False: "yes", True: "no"}.get(strict, "no, unless a launch flag or managed settings turn it on"))
    print("This shows settings, not proof. Probe the sandbox before you rely on it.")


def account_home():
    """The user's real home folder, even when HOME points somewhere else."""
    try:
        import pwd
        return Path(pwd.getpwuid(os.getuid()).pw_dir)
    except (ImportError, KeyError):
        return Path.home()


def probe(home):
    """True if the sandbox blocks a write that the user could normally make, False if it doesn't."""
    info = home.stat()
    if hasattr(os, "getuid") and (info.st_uid != os.getuid() or not info.st_mode & stat.S_IWUSR):
        raise ValueError(f"the user can't normally write to {home}, so this probe can't tell. Treat the sandbox as off")
    target = home / f".ai-security-probe-{os.getpid()}"
    try:
        os.close(os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    except OSError as exc:
        if exc.errno in (errno.EPERM, errno.EACCES, errno.EROFS):
            return True
        raise
    target.unlink()
    return False


def turn_on(root, local, backup):
    if git("ls-files", "--error-unmatch", str(local)) is not None:
        raise ValueError(f"git tracks {local}, so this would change a shared file. Turn the sandbox on with /sandbox instead.")
    data = load(local)
    before = data.get("sandbox")
    if isinstance(before, dict) and all(before.get(key) == value for key, value in STRICT.items()):
        print("The strict sandbox is already on for this project.")
        return
    if git("check-ignore", "-q", str(local)) is None:
        exclude = root / git("rev-parse", "--git-path", "info/exclude")
        exclude.parent.mkdir(parents=True, exist_ok=True)
        text = exclude.read_text(encoding="utf-8") if exclude.exists() else ""
        exclude.write_text(text + ("" if not text or text.endswith("\n") else "\n") + "/.claude/settings.local.json\n", encoding="utf-8")
    fresh = not backup.exists()
    if fresh:
        save(backup, {"existed": local.exists(), "sandbox": before})
    data["sandbox"] = {**(before if isinstance(before, dict) else {}), **STRICT}
    try:
        save(local, data)
    except OSError:
        if fresh:
            backup.unlink(missing_ok=True)
        raise ValueError(f"can't write {local}. A sandboxed command can't change it, so the sandbox may be on already. "
                         "The user can turn on strict mode in /sandbox, on the Overrides tab.") from None
    print(f"Turned on the strict sandbox in {local}.")


def turn_off(local, backup):
    if not backup.exists():
        raise ValueError("this script didn't turn the sandbox on here, so there is nothing to put back")
    earlier = load(backup)
    data = load(local)
    data.pop("sandbox", None)
    if earlier.get("sandbox") is not None:
        data["sandbox"] = earlier["sandbox"]
    if data or earlier.get("existed"):
        save(local, data)
    else:
        local.unlink(missing_ok=True)
    backup.unlink()
    print(f"Put the earlier sandbox settings back in {local}.")


def main():
    action = sys.argv[1] if len(sys.argv) == 2 else ""
    if action not in ("status", "probe", "on", "off"):
        sys.exit(__doc__.strip())
    if action == "probe":
        try:
            blocked = probe(account_home())
        except (OSError, ValueError) as exc:
            sys.exit(f"Error: {exc}")
        print("Sandbox: ON. A write to the home folder was blocked." if blocked
              else "Sandbox: OFF. A write to the home folder worked. The test file is gone again.")
        sys.exit(0 if blocked else 1)
    top = git("rev-parse", "--show-toplevel")
    if top is None:
        sys.exit("Error: this needs a git repository. Run git init and make a first commit.")
    root = Path(top)
    local = root / ".claude" / "settings.local.json"
    try:
        if local.is_symlink() or local.parent.is_symlink():
            raise ValueError(f"{local} is a symbolic link")
        backup = Path(git("rev-parse", "--absolute-git-dir")) / "ai-security-sandbox.json"
        if action == "status":
            status(root)
        elif action == "on":
            turn_on(root, local, backup)
        else:
            turn_off(local, backup)
    except (OSError, ValueError) as exc:
        sys.exit(f"Error: {exc}")


if __name__ == "__main__":
    main()
