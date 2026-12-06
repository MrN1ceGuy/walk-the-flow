"""Locate a Walk the Flow project's shared output directory."""

import argparse
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from urllib.parse import quote, urlsplit


def absolute_root(value):
    path = Path(value).expanduser()
    if not path.is_absolute():
        raise ValueError("Give an absolute folder path or a path starting with ~/.")
    return path


def pr_folder(url):
    source = urlsplit(url)
    if source.scheme not in ("http", "https") or not source.hostname:
        raise ValueError("Give the full PR URL, or use --project with a stable source key.")
    parts = source.path.strip("/").split("/")
    for index in range(1, len(parts) - 1):
        if parts[index] not in ("pull", "pull-requests", "merge_requests", "pullrequest"):
            continue
        number = parts[index + 1]
        if not re.fullmatch("[0-9]+", number):
            continue
        repo = parts[:index]
        if repo[-1] == "-":  # GitLab's /-/merge_requests/ route
            repo = repo[:-1]
        if len(repo) == 4 and repo[0] == "projects" and repo[2] == "repos":
            repo = [repo[1], repo[3]]  # Bitbucket Data Center
        host = source.hostname
        if source.port is not None:
            host += f"-{source.port}"
        components = [quote(part.lower(), safe="") for part in [host, *repo]]
        return "+".join([*components, f"pr-{int(number)}"])
    raise ValueError("Unrecognized PR URL. Use --project with a stable host, repository, and PR key.")


def save_root(config, root):
    config.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=config.parent, delete=False) as handle:
        handle.write(str(root) + "\n")
        temp = Path(handle.name)
    try:
        temp.replace(config)
    finally:
        temp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--pr", metavar="URL", help="Canonical PR or merge request URL")
    action.add_argument("--project", metavar="KEY", help="Stable folder key for a ticket, design, or other topic")
    action.add_argument("--set-root", metavar="DIR", help="Remember a shared root for future explanations")
    parser.add_argument("--root", metavar="DIR", help="Use a different root for this explanation")
    args = parser.parse_args()
    config = Path.home() / ".config" / "simplifier" / "artifact-root.txt"
    try:
        if args.set_root is not None:
            if args.root is not None:
                parser.error("Use --set-root on its own.")
            root = absolute_root(args.set_root)
            root.mkdir(parents=True, exist_ok=True)
            save_root(config, root)
            print(root)
            return
        if args.pr is not None:
            key = pr_folder(args.pr)
        else:
            key = args.project
            if not re.fullmatch(r"[a-z0-9][a-z0-9._-]*", key):
                raise ValueError("Use a lowercase project key with letters, digits, dots, hyphens, or underscores.")
        if args.root is not None:
            root = absolute_root(args.root)
        elif config.exists():
            root = absolute_root(config.read_text(encoding="utf-8").rstrip("\r\n"))
        else:
            root = Path.home() / "Documents" / "Simplifier Artifacts"
        destination = root / key
        destination.mkdir(parents=True, exist_ok=True)
        print(destination)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
