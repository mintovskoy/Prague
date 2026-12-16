"""Launcher preflight. Only the new Rail profiles receive the one-time layout.
Never use user.js: it would undo the user's later placement on every start.
"""
from pathlib import Path
from subprocess import run
import sys

ROOT = Path(__file__).resolve().parents[1]
SEED = Path(__file__).with_name("first-run.prefs").read_text(encoding="ascii")


def seed(path):
    # Deliberately never touch profiles which were already used.
    if path.exists():
        return
    path.mkdir()
    with (path / "prefs.js").open("x", encoding="ascii") as stream:
        stream.write(SEED)


def main():
    mode = sys.argv[1]
    if mode not in ("normal", "private", "smoke", "check"):
        raise SystemExit("Unknown Prague Rail mode")
    run([sys.executable, "-B", "-I", "-S", str(Path(__file__).with_name("integrity.py")), "--check"], check=True)
    if mode == "check":
        print("Prague Rail verified")
        return
    if mode == "smoke":
        # The smoke branch has no access to the normal/private profile paths.
        from tempfile import mkdtemp
        qa = Path(mkdtemp(prefix="qa-smoke-", dir=str(ROOT / "stage-rail")))
        profile = qa / "profile"
        seed(profile)
        # Exercise the same --new-instance/-profile launch in an isolated
        # process and read back XREExeF + ProfD. Never enable remote in a user profile.
        from shutil import which
        node = which("node.exe")
        if not node:
            raise SystemExit("Node is required only for the offline QA harness.")
        cmd = [node, str(ROOT / "stage-rail/probe.mjs"), "ru", qa.name]
        run(cmd, cwd=qa, check=True, timeout=50, creationflags=0x08000000)
        if (qa / "smoke.png").stat().st_size < 1024:
            raise SystemExit("Empty smoke capture")
        print("Verified native startup:", (qa / "verified-launch.json").read_text(encoding="utf-8"))
        return
    path = ROOT / "data" / ("test-rail-private" if mode == "private" else "test-rail")
    if path.resolve() != path:
        raise SystemExit("Unexpected Rail profile path")
    path.parent.mkdir(exist_ok=True)
    seed(path)


if __name__ == "__main__":
    main()
