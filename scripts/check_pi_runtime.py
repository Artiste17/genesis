"""Read-only comparison of a staged Pi runtime with a Git commit."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
TREES = ("derivatives", "inventory")


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def blob_id(path, algorithm):
    digest = hashlib.new(algorithm)
    with path.open("rb") as stream:
        digest.update(f"blob {path.stat().st_size}\0".encode())
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path,
                         default=Path.home() / ".local/share/obl-genesis/runtime")
    parser.add_argument("--ref", default="HEAD")
    args = parser.parse_args()
    commit = git("rev-parse", "--verify", "--end-of-options",
                 args.ref + "^{commit}").decode().strip()
    algorithm = git("rev-parse", "--show-object-format").decode().strip()
    expected = {}
    for item in git("ls-tree", "-rz", commit, "--", *TREES).split(b"\0"):
        if item:
            meta, name = item.split(b"\t", 1)
            expected[name.decode()] = meta.split()[2].decode()
    if not expected or not args.runtime.is_dir():
        parser.error("Missing Git sources or runtime directory")
    print(f"Commit {commit}\nRuntime {args.runtime}")
    found = set()
    changed = extras = 0

    def scan(directory):
        for path in directory.iterdir():
            name = path.relative_to(args.runtime).as_posix()
            if path.is_symlink():
                yield name, None
            elif path.is_dir():
                yield from scan(path)
            elif name in expected or not (path.suffix == ".pyc" and "__pycache__" in path.parts):
                yield name, path

    for tree in TREES:
        folder = args.runtime / tree
        if folder.is_symlink():
            parser.error(f"Refusing symlink: {folder}")
        if not folder.is_dir():
            continue
        for name, path in sorted(scan(folder)):
            if name not in expected:
                print("EXTRA", name)
                extras += 1
                continue
            found.add(name)
            if path is None or not path.is_file() or blob_id(path, algorithm) != expected[name]:
                print("CHANGED", name)
                changed += 1
    missing = expected.keys() - found
    for name in sorted(missing):
        print("MISSING", name)
    print(f"Tracked {len(expected)}, identical {len(found)-changed}, changed {changed}, "
          f"missing {len(missing)}, extra {extras}")
    return int(bool(changed or missing or extras))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Runtime check failed: {error}")
