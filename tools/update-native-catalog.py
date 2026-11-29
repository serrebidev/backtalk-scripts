"""List native Backtalk scripts without downloading them for execution."""

from datetime import datetime
from hashlib import sha256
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
SAND_FLY_SOURCES = (
    "MHS-Softwares/Scripts-MHS-para-Sandfly",
    "aaron-gh/sandfly-scripts",
    "jaxcze/sandfly-scripts",
    "jharris171185/sandfly-scripts",
    "magiyastraha-tech/sandfly-scripts",
    "ruslan-gyulmagomedov/sandfly-scripts",
    "shpak1704/sandfly-scripts",
    "silak-blindzone/sandfly-scripts",
)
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
ROOT = Path(__file__).resolve().parents[1]
PORTS = {"whatsapp-messages.js": "whatsapp-messages-plus.js"}


def gh(*args):
    return subprocess.check_output(["gh", *args], encoding="utf-8")


def api(endpoint):
    return json.loads(gh("api", endpoint))


def reviewed_versions():
    file = ROOT / "tools" / "native-reviews.json"
    stored = json.loads(file.read_text(encoding="utf-8")) if file.exists() else {}
    return {
        name: (
            repo, stored[name]["native"], stored[name]["sandfly"],
            stored[name]["decision"], stored[name]["port_digest"],
        ) if name in stored else (repo, native, lua, "native" if matches else "blocked", "")
        for name, (repo, native, lua, matches) in REVIEWS.items()
    }


def live_versions():
    sandfly = {
        entry["name"]: entry["sha"]
        for entry in api("repos/aaron-gh/sandfly-scripts/contents")
    }
    sources = {
        repo: {
            entry["name"]: entry["sha"]
            for entry in api(f"repos/{repo}/contents")
        }
        for repo in sorted({value[0] for value in REVIEWS.values()})
    }
    return {
        name: (repo, sources[repo].get(name), sandfly.get(name.removesuffix(".js") + ".lua"))
        for name, (repo, *_) in REVIEWS.items()
    }


def parity_status(reviewed):
    status = {}
    for name, current in live_versions().items():
        repo, native, lua, decision, digest = reviewed[name]
        if current != (repo, native, lua):
            status[name] = "Review needed (upstream changed)"
        elif decision == "port":
            path = ROOT / PORTS.get(name, name)
            if not path.exists() or sha256(path.read_text(encoding="utf-8").encode("utf-8")).hexdigest() != digest:
                raise ValueError(f"Reviewed port differs from {path.name}")
            status[name] = f"Updated port verified ([{path.name}]({path.name}))"
        else:
            status[name] = "Feature match verified" if decision == "native" else "Feature gap verified"
    return status


def scripts(parity, reviewed):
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
                reviewed_repo, reviewed_blob, *_ = reviewed[name]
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


def sandfly_inventory():
    for repo in SAND_FLY_SOURCES:
        details = api(f"repos/{repo}")
        if details["size"] == 0:
            yield f"- [{repo}](https://github.com/{repo}) — empty repository"
            continue
        items = api(f"repos/{repo}/contents")
        files = sorted(
            (item["path"], item["sha"])
            for item in items
            if item["type"] == "file" and item["name"].endswith((".lua", ".zip"))
        )
        digest = sha256(json.dumps(files).encode("utf-8")).hexdigest()[:12]
        yield f"- [{repo}](https://github.com/{repo}) — {len(files)} script files or archives, snapshot `{digest}`"


def main():
    reviewed = reviewed_versions()
    parity = parity_status(reviewed)
    lines = [
        "# Native Backtalk scripts",
        "",
        "Public GitHub scripts, newest file commit first. Dates are UTC.",
        "Includes [Backtalk’s default source](https://github.com/trypsynth/backtalk-scripts).",
        "Share a script link to Backtalk to import it.",
        "",
    ]
    listed = set()
    for updated, repo, name, url in scripts(parity, reviewed):
        if name in listed:
            continue
        listed.add(name)
        lines.append(f"- {updated:%Y-%m-%d} — [{name} ({repo})]({url})")
    lines += [
        "",
        "## SandFly feature-parity checks",
        "",
        "The updater checks both versions against the files used in the feature review.",
        "Muse compares upstream changes before the updater lists a new native version or publishes a revised port.",
        "",
    ]
    for name, status in parity.items():
        lines.append(f"- `{name}` — {status}")
    lines += [
        "",
        "## Tracked SandFly sources",
        "",
        "A snapshot changes when a root-level Lua script or ZIP archive is added, removed, or updated.",
        "",
        *sandfly_inventory(),
    ]
    catalog = Path(__file__).resolve().parents[1] / "NATIVE-SCRIPTS.md"
    with catalog.open("w", encoding="utf-8", newline="\n") as output:
        output.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
