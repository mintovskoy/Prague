"""Offline lint for the developer build. Does not fetch or apply updates."""

import json
from pathlib import Path
import re
import shlex
import sys


ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {"--disable-updater", "--disable-maintenance-service"}


def check(mozconfig: str, policies: dict) -> None:
    """Read a small declarative subset of mozconfig; never run it as a shell."""
    missing = REQUIRED.copy()
    for number, line in enumerate(mozconfig.splitlines(), 1):
        words = shlex.split(line, comments=True, posix=True)
        if not words:
            continue
        if len(words) != 2 or any(c in " ".join(words) for c in "$`;|&<>"):
            raise ValueError(f"mozconfig:{number}: expected one literal directive")
        command, option = words
        if command == "mk_add_options" and option.startswith("MOZ_OBJDIR="):
            continue
        if command != "ac_add_options" or not re.fullmatch(
            r"--[a-z0-9-]+(?:=[\w@./:-]+)?", option
        ):
            raise ValueError(f"mozconfig:{number}: unsupported directive")
        if option in REQUIRED:
            missing.discard(option)
        elif any(token in option for token in ("update", "maintenance-service", "mar-channel")):
            raise ValueError(f"mozconfig:{number}: unexpected update option")
    if missing:
        raise ValueError("missing: " + ", ".join(sorted(missing)))

    policy = policies.get("policies") if isinstance(policies, dict) else None
    if not isinstance(policy, dict):
        raise ValueError("expected a policies object")
    if "AppUpdateURL" in policy:
        raise ValueError("preview must not configure an app update endpoint")
    for name in ("AppAutoUpdate", "BackgroundAppUpdate"):
        if name in policy and policy[name] is not False:
            raise ValueError(f"preview must not request {name}")


def main() -> int:
    try:
        config = ROOT / "config"
        check(
            (config / "mozconfig.in").read_text(encoding="utf-8-sig"),
            json.loads((config / "policies.json").read_text(encoding="utf-8-sig")),
        )
    except (OSError, ValueError) as error:
        print(f"Update policy check failed: {error}", file=sys.stderr)
        return 1
    print("Preview configuration: application updater and maintenance service disabled.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
