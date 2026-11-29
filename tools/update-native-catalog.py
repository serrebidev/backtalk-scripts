"""List native Backtalk scripts without downloading them for execution."""

from datetime import datetime
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import quote


REPOSITORIES = {
    "trypsynth/backtalk-scripts",
    "aaron-gh/backtalk-scripts",
    "kalahami/backtalk-scripts",
}
# These upstream scripts still lack features in the current SandFly versions.
BEHIND_SAND_FLY = {"whatsapp-messages.js", "youtube-actions.js"}
MANIFEST = re.compile(r"\bexport\s+const\s+manifest\s*=\s*\{")


def gh(*args):
    return subprocess.check_output(["gh", *args], encoding="utf-8")


def api(endpoint):
    return json.loads(gh("api", endpoint))


def scripts():
    results = json.loads(gh(
        "search", "repos", "backtalk-scripts in:name", "--limit", "100",
        "--sort", "updated", "--json", "fullName,isFork",
    ))
    found = REPOSITORIES | {
        item["fullName"] for item in results if not item["isFork"]
    }
    rows = []
    for repo in sorted(found - {"serrebidev/backtalk-scripts"}):
        branch = quote(api(f"repos/{repo}")["default_branch"], safe="")
        for entry in api(f"repos/{repo}/contents"):
            name = entry["name"]
            if entry["type"] != "file" or not name.endswith(".js") or name in BEHIND_SAND_FLY:
                continue
            path = quote(entry["path"], safe="")
            source = gh("api", f"repos/{repo}/contents/{path}?ref={branch}",
                        "-H", "Accept: application/vnd.github.raw+json")
            if not MANIFEST.search(source):
                continue
            commit, = api(f"repos/{repo}/commits?sha={branch}&path={path}&per_page=1")
            updated = datetime.fromisoformat(commit["commit"]["committer"]["date"].replace("Z", "+00:00"))
            rows.append((updated, repo, name, entry["html_url"]))
    return sorted(rows, reverse=True)


def main():
    lines = [
        "# Native Backtalk scripts",
        "",
        "Public GitHub scripts, newest file commit first. Dates are UTC.",
        "Share a script link to Backtalk to import it.",
        "",
    ]
    listed = set()
    for updated, repo, name, url in scripts():
        if name in listed:
            continue
        listed.add(name)
        lines.append(f"- {updated:%Y-%m-%d} — [{name} ({repo})]({url})")
    lines += [
        "",
        "For WhatsApp and YouTube version differences, see the [README](README.md).",
    ]
    catalog = Path(__file__).resolve().parents[1] / "NATIVE-SCRIPTS.md"
    with catalog.open("w", encoding="utf-8", newline="\n") as output:
        output.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
