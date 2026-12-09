"""Weekly: search GitHub for new SandFly and Backtalk script repositories."""

import json
from pathlib import Path
from runpy import run_path
from urllib.parse import quote


ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "tools" / "sources.json"
CATALOG = run_path(str(ROOT / "tools" / "update-native-catalog.py"))
gh, api, MANIFEST = CATALOG["gh"], CATALOG["api"], CATALOG["MANIFEST"]


def search(query):
    return json.loads(gh(
        "search", "repos", query, "--limit", "100", "--sort", "updated",
        "--json", "fullName,isFork",
    ))


def root_files(repo):
    try:
        return [item for item in api(f"repos/{repo}/contents") if item["type"] == "file"]
    except Exception:  # empty or vanished repository
        return []


def is_sandfly_source(repo):
    # "script" in the name keeps out sound-theme ZIPs and unrelated sandfly projects.
    return "script" in repo.lower() and any(
        item["name"].endswith((".lua", ".zip")) for item in root_files(repo)
    )


def is_native_source(repo):
    for item in root_files(repo):
        if item["name"].endswith(".js"):
            path = quote(item["path"], safe="")
            code = gh("api", f"repos/{repo}/contents/{path}",
                      "-H", "Accept: application/vnd.github.raw+json")
            if MANIFEST.search(code):
                return True
    return False


def main():
    sources = json.loads(SOURCES.read_text(encoding="utf-8"))
    known = {repo.lower() for repo in sources["native"] + sources["sandfly"]}
    known.add("serrebidev/backtalk-scripts")
    for kind, query, check in (
        ("sandfly", "sandfly", is_sandfly_source),
        ("native", "backtalk", is_native_source),
    ):
        for item in search(query):
            repo = item["fullName"]
            if item["isFork"] or repo.lower() in known or not check(repo):
                continue
            known.add(repo.lower())
            sources[kind].append(repo)
            print(f"Added {kind} source {repo}")
        sources[kind].sort(key=str.lower)
    SOURCES.write_text(json.dumps(sources, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
