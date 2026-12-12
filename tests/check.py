"""Run differential checks against generated trees using the standard Python library."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

tool = Path(sys.argv[1] if len(sys.argv) > 1 else "out/cleverfind").resolve()
with tempfile.TemporaryDirectory() as tmp:
    tree = Path(tmp)
    (tree / "src").mkdir()
    (tree / ".git").mkdir()
    (tree / ".gitignore").write_text("*.tmp\n!show.tmp\n")
    (tree / "src/.ignore").write_text("ignored*\n")
    selected = ["src/a.c", "src/नमस्ते.c", "src/show.tmp", "info.md", "src/line\nbreak"]
    for name in selected + ["hidden.tmp", ".dot", "src/ignored.c"]:
        (tree / name).touch()
    (tree / "alias").symlink_to("src")
    (tree / "empty").mkdir()

    def check(expected, *args, status=None):
        env = dict(os.environ, PWD=str(tree), CLEVER_ROOT=str(tree))
        p = subprocess.run([tool, "-0", *args], cwd=tree, env=env, capture_output=True, timeout=25)
        code = status if status is not None else (0 if expected else 1)
        assert p.returncode == code, (args, p.returncode, p.stderr)
        assert (not p.stderr) == (code != 2), (args, p.stderr)
        paths = sorted(p.stdout.split(b"\0")[:-1])
        assert paths == sorted(map(os.fsencode, expected)), (args, len(paths), len(expected))
        assert not p.stdout or p.stdout.endswith(b"\0")

    check(selected)
    check(["src/a.c", "src/नमस्ते.c"], "-g", "*.c")
    check(["info.md"], "--max-depth", "1")
    check(["src/a.c"], "src/a.c")
    check([], "empty")
    check([], "missing", status=2)
    check([], "--unknown", status=2)
    check(selected + ["hidden.tmp", "src/ignored.c"], "--no-ignore")
    check(selected + [".dot", ".gitignore", "src/.ignore"], "--hidden")
    wide = tree / "wide"
    wide.mkdir()
    for i in range(1600):
        name = f"wide/{i:04}" + "a" * 85 + ".c"
        (tree / name).touch()
        selected.append(name)
    for jobs in (1, 4, 16):
        check(selected, "-j", str(jobs))
    print("12 CleverFind checks passed")
