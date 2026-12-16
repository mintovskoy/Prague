"""Build Prague's source tree on the pinned Mozilla release (not a binary patcher)."""

import json
from pathlib import Path
import re
import subprocess
import sys

import inputs
from check_update_policy import check


ROOT = inputs.ROOT
SRC = inputs.SOURCE


def invoke(module, *args):
    print(f":: {module}", flush=True)
    subprocess.run([sys.executable, "-B", str(ROOT / module), *args], check=True, cwd=ROOT)


def main():
    if sys.flags.optimize:
        raise SystemExit("Source validation requires Python assertions; remove -O and PYTHONOPTIMIZE")
    inputs.check_source()
    inputs.check_locale()
    if not re.fullmatch(r"(?:[A-Za-z]:)?/[A-Za-z0-9_./-]+", ROOT.as_posix()):
        raise SystemExit("Use a short checkout path without spaces or shell metacharacters.")
    for name in ("src", "locale-upstream", "l10n", "logs", "assets", "obj", "mozconfig"):
        if (ROOT / name).resolve() != ROOT / name:
            raise SystemExit("Unexpected build link: " + name)
    (ROOT / "logs").mkdir(exist_ok=True)
    template = (ROOT / "config/mozconfig.in").read_text(encoding="utf-8")
    config = template.replace("@PRAGUE_ROOT@", ROOT.as_posix())
    check(config, json.loads((ROOT / "config/policies.json").read_text(encoding="utf-8-sig")))
    (ROOT / "mozconfig").write_text(config, encoding="utf-8", newline="\n")

    # Run the upstream anchor and resource tests before modifying UI strings.
    invoke("prepare.py")
    invoke("ui/apply.py", SRC)
    invoke("ui/apply.py", SRC, "--verify")
    invoke("ui/test_ui.py", SRC)
    invoke("qa/audit_locales.py")
    invoke("stage-home/privacy.py", SRC)
    invoke("qa/audit_home_native.py", "--staged")
    invoke("ui/settings.py")
    invoke("ui/refresh.py")
    invoke("ui/studio.py")

    # The first application has no layout hooks to undo. Subsequent builds
    # remove only the verified Rail sections before refreshing their base.
    controller = SRC / "browser/components/sidebar/browser-sidebar.js"
    if "PRAGUE-RAIL:accessor:BEGIN" in controller.read_text(encoding="utf-8"):
        invoke("stage-rail/apply.py", SRC, "--reset")
    invoke("stage-layout/apply.py", SRC, "--dock")
    invoke("stage-home/apply.py", SRC, "--dock")
    invoke("stage-home/privacy.py", SRC)
    invoke("stage-rail/apply.py", SRC)
    invoke("qa/audit_locales.py")
    print("Prague sources staged. No executable has been verified by this step.")


if __name__ == "__main__":
    main()
