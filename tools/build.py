#!/usr/bin/env python3
"""Rebuild everything that's packaged from the readable copies. Run it after you change a plugin or a skill.

  python3 tools/build.py            write downloads/*.plugin, the no-plugin deal desk file and commission-run.skill
  python3 tools/build.py --check    change nothing. Exit 1 if a package doesn't match its source
"""
import io, os, subprocess, sys, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = os.path.join(ROOT, "projects", "virtual-deal-desk", "tools", "kit.py")
SKIP = {"__pycache__", ".git", ".DS_Store"}
# package, source folder, folder name inside the package
JOBS = [("downloads/finance-review.plugin", "plugins/finance-review", ""),
        ("downloads/financial-model-builder.plugin", "plugins/financial-model-builder", ""),
        ("downloads/deal-desk.plugin", "plugins/deal-desk", ""),
        ("pages/commission-calculator/commission-run.skill", "pages/commission-calculator/commission-run", "commission-run/")]


def contents(src, prefix):
    out = {}
    for d, ds, fs in os.walk(os.path.join(ROOT, src)):
        ds[:] = sorted(x for x in ds if x not in SKIP)
        for f in sorted(fs):
            if f not in SKIP and not f.endswith(".pyc"):
                p = os.path.join(d, f)
                with open(p, "rb") as h:
                    out[prefix + os.path.relpath(p, os.path.join(ROOT, src)).replace(os.sep, "/")] = h.read()
    return out


def pack(files):
    """Fixed dates, files only: the same source gives the same package."""
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            i = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; i.external_attr = 0o644 << 16
            z.writestr(i, data)
    return b.getvalue()


def main():
    check, bad = "--check" in sys.argv[1:], []
    for out, src, prefix in JOBS:
        path, want = os.path.join(ROOT, out), contents(src, prefix)
        if check:
            have = {}
            if os.path.exists(path):
                with zipfile.ZipFile(path) as z:
                    have = {n: z.read(n) for n in z.namelist() if not n.endswith("/")}
            if have != want:
                bad.append(out)
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as h:
            h.write(pack(want))
        print("Built " + out)
    if check:
        print("Out of date: " + ", ".join(bad) if bad else "Every package matches its source.")
        sys.exit(1 if bad else 0)
    subprocess.run([sys.executable, KIT, "build"], check=True)


if __name__ == "__main__":
    main()
