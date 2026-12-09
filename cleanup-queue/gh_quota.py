import json
import subprocess
from datetime import datetime, timedelta, timezone

MSK = timezone(timedelta(hours=3))
ACTIVE_QUEUE_REPOS = ("antixray", "SmpShop", "javareport")


def get_today_contributions() -> dict:
    now_msk = datetime.now(MSK)
    start_msk = now_msk.replace(hour=0, minute=0, second=0, microsecond=0)
    end_msk = start_msk + timedelta(days=1) - timedelta(seconds=1)
    q = (
        "query($from: DateTime!, $to: DateTime!) { "
        "viewer { contributionsCollection(from: $from, to: $to) { "
        "totalCommitContributions restrictedContributionsCount "
        "} } }"
    )
    p = subprocess.run(
        [
            "gh", "api", "graphql",
            "-f", f"query={q}",
            "-F", f"from={start_msk.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}",
            "-F", f"to={end_msk.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if p.returncode != 0:
        raise RuntimeError(p.stderr.strip())
    cc = json.loads(p.stdout)["data"]["viewer"]["contributionsCollection"]
    pub = int(cc["totalCommitContributions"])
    priv = int(cc["restrictedContributionsCount"])
    return {"date_msk": str(now_msk.date()), "public": pub, "private": priv, "total": pub + priv}


def get_remaining_remote_queue_dates(repos=ACTIVE_QUEUE_REPOS) -> dict[str, int]:
    aliases = []
    for idx, repo in enumerate(repos):
        aliases.append(
            f'r{idx}: repository(owner: "JavaRoot1337", name: "{repo}") {{ '
            'object(expression: "HEAD:.commit-queue") { '
            '... on Tree { entries { name object { ... on Tree { entries { name object { ... on Blob { text } } } } } } } '
            '} }'
        )
    q = "query { " + " ".join(aliases) + " }"
    p = subprocess.run(["gh", "api", "graphql", "-f", f"query={q}"], capture_output=True, text=True, encoding="utf-8")
    if p.returncode != 0:
        raise RuntimeError(p.stderr.strip())
    data = json.loads(p.stdout).get("data", {})
    counts: dict[str, int] = {}
    for idx in range(len(repos)):
        repo_obj = (data.get(f"r{idx}") or {}).get("object") or {}
        for entry in repo_obj.get("entries", []):
            if entry["name"].startswith("."):
                continue
            sub = entry.get("object") or {}
            for sub_entry in sub.get("entries", []):
                if sub_entry["name"] == "due_at.txt":
                    raw = ((sub_entry.get("object") or {}).get("text") or "").strip()
                    day = raw[:10]
                    if day:
                        counts[day] = counts.get(day, 0) + 1
    return dict(sorted(counts.items()))
