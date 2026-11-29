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
# Blob IDs pin the files used in the feature comparisons.
REVIEWS = {
    "dialect-keypad.js": (
        "aaron-gh/backtalk-scripts", "93d602486efea75ee3d2bfc14aaf698090c6a482",
        "5f8f3c763c52db7fec7afd1389a0f38d78d70ab5", True,
    ),
    "whatsapp-messages.js": (
        "trypsynth/backtalk-scripts", "046bb685ed7f0dccf37b13100eb5ce017908b9b8",
        "a0cf6ee1bf8e2db8ece8562d9c057c6d234d8465", False,
    ),
    "youtube-actions.js": (
        "trypsynth/backtalk-scripts", "56d0155cb180a5ca0ae148d2707536797833b47f",
        "f79d69ad3b8faa0818e53eeb387109e2200b428a", False,
    ),
}
MANIFEST = re.compile(r"\bexport\s+const\s+manifest\s*=\s*\{")


def gh(*args):
    return subprocess.check_output(["gh", *args], encoding="utf-8")


def api(endpoint):
    return json.loads(gh("api", endpoint))


def parity_status():
    sandfly = {
        entry["name"]: entry["sha"]
        for entry in api("repos/aaron-gh/sandfly-scripts/contents")
    }
    status = {}
    for name, (repo, reviewed_native, reviewed_lua, matches) in REVIEWS.items():
        native = {
            entry["name"]: entry["sha"]
            for entry in api(f"repos/{repo}/contents")
        }
        lua = name.removesuffix(".js") + ".lua"
        if native.get(name) != reviewed_native or sandfly.get(lua) != reviewed_lua:
            status[name] = "Review needed (upstream changed)"
        else:
            status[name] = "Feature match verified" if matches else "Feature gap verified"
    return status


def scripts(parity):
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
            if entry["type"] != "file" or not name.endswith(".js"):
                continue
            if name in REVIEWS:
                reviewed_repo, reviewed_blob, _, _ = REVIEWS[name]
                if (repo != reviewed_repo or entry["sha"] != reviewed_blob
                        or parity[name] != "Feature match verified"):
                    continue
            path = quote(entry["path"], safe="")
            source = gh("api", f"repos/{repo}/contents/{path}?ref={branch}",
                        "-H", "Accept: application/vnd.github.raw+json")
            if not MANIFEST.search(source):
                continue
            commit, = api(f"repos/{repo}/commits?sha={branch}&path={path}&per_page=1")
            updated = datetime.fromisoformat(commit["commit"]["committer"]["date"].replace("Z", "+00:00"))
            url = entry["html_url"]
            if name in REVIEWS:
                url = f"https://github.com/{repo}/blob/{commit['sha']}/{path}"
            rows.append((updated, repo, name, url))
    return sorted(rows, reverse=True)


def main():
    parity = parity_status()
    lines = [
        "# Native Backtalk scripts",
        "",
        "Public GitHub scripts, newest file commit first. Dates are UTC.",
        "Share a script link to Backtalk to import it.",
        "",
    ]
    listed = set()
    for updated, repo, name, url in scripts(parity):
        if name in listed:
            continue
        listed.add(name)
        lines.append(f"- {updated:%Y-%m-%d} — [{name} ({repo})]({url})")
    lines += [
        "",
        "## SandFly feature-parity checks",
        "",
        "The updater checks both versions against the files used in the feature review.",
        "Upstream changes require a fresh feature comparison before the native script can be listed.",
        "",
    ]
    for name, status in parity.items():
        lines.append(f"- `{name}` — {status}")
    catalog = Path(__file__).resolve().parents[1] / "NATIVE-SCRIPTS.md"
    with catalog.open("w", encoding="utf-8", newline="\n") as output:
        output.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
