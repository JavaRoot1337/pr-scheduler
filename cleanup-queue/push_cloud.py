import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

from gh_quota import get_remaining_remote_queue_dates, get_today_contributions

MSK = timezone(timedelta(hours=3))
QUEUE_DIR = Path(__file__).resolve().parent
BUNDLES_DIR = QUEUE_DIR / "bundles"
OWNER = "JavaRoot1337"
HARD_DAILY_CAP = 58
MAX_PER_RUN = 3


def run(cmd: list[str], cwd: Path | None = None, env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def apply_and_push_commit(token: str, item: dict, stamp: str) -> str:
    repo = item["repo"]
    branch = item["branch"]
    bundle_sha = item["sha"]
    bundle_path = BUNDLES_DIR / f"{repo}.bundle"
    if not bundle_path.exists():
        raise RuntimeError(f"missing bundle {bundle_path.name}")

    remote_url = f"https://x-access-token:{token}@github.com/{OWNER}/{repo}.git"
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "work"
        p = run(["git", "clone", "--branch", branch, "--single-branch", remote_url, str(work)])
        if p.returncode != 0:
            raise RuntimeError(f"clone failed: {p.stderr.strip()}")

        run(["git", "config", "user.name", "JavaRoot"], cwd=work)
        run(["git", "config", "user.email", "timvova2009@mail.ru"], cwd=work)

        p = run(["git", "fetch", str(bundle_path), "HEAD:refs/cleanup/head"], cwd=work)
        if p.returncode != 0:
            raise RuntimeError(f"bundle fetch failed: {p.stderr.strip()}")

        p = run(["git", "cherry-pick", "--allow-empty", bundle_sha], cwd=work)
        if p.returncode != 0:
            raise RuntimeError(f"cherry-pick failed for {bundle_sha[:8]}: {p.stderr.strip()}")

        env = {**os.environ, "GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp}
        p = run(["git", "commit", "--amend", "--no-edit", "--allow-empty", "--date", stamp], cwd=work, env=env)
        if p.returncode != 0:
            raise RuntimeError(f"amend failed: {p.stderr.strip()}")

        new_sha = run(["git", "rev-parse", "HEAD"], cwd=work).stdout.strip()
        p = run(["git", "push", "origin", f"HEAD:refs/heads/{branch}"], cwd=work)
        if p.returncode != 0:
            raise RuntimeError(f"push failed: {p.stderr.strip()}")
        return new_sha


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: push_cloud.py <schedule_manifest.json>", file=sys.stderr)
        return 1

    manifest_path = Path(sys.argv[1])
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""
    if not token:
        print("missing GH_TOKEN", file=sys.stderr)
        return 1

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    items = manifest.get("items", [])
    now = datetime.now(MSK)
    today_str = str(now.date())

    contrib = get_today_contributions()
    pushed_today = contrib["total"]
    remote_queues = get_remaining_remote_queue_dates()
    reserved_today = remote_queues.get(today_str, 0)
    remaining_budget = HARD_DAILY_CAP - (pushed_today + reserved_today)

    print(f"date={today_str} pushed={pushed_today} reserved={reserved_today} cap={HARD_DAILY_CAP} remaining={remaining_budget}")
    if remaining_budget <= 0:
        print(f"daily budget reached for {today_str}")
        return 0

    first_pending_idx: dict[str, int] = {}
    for idx, item in enumerate(items):
        if item.get("status") == "pending" and item["repo"] not in first_pending_idx:
            first_pending_idx[item["repo"]] = idx

    due_items = [
        items[idx]
        for idx in sorted(first_pending_idx.values())
        if datetime.fromisoformat(items[idx]["due_at"]) <= now
    ]
    if not due_items:
        print("no pending commits due right now")
        return 0

    to_push = min(MAX_PER_RUN, remaining_budget, len(due_items))
    changed = False
    pushed_now = 0

    for item in due_items:
        if pushed_now >= to_push:
            break
        due_dt = datetime.fromisoformat(item["due_at"])
        stamp_dt = due_dt if (now - due_dt).total_seconds() >= 600 else now
        stamp = stamp_dt.isoformat(timespec="seconds")
        try:
            new_sha = apply_and_push_commit(token, item, stamp)
            item["status"] = "pushed"
            item["pushed_sha"] = new_sha
            item["pushed_at"] = now.isoformat(timespec="seconds")
            pushed_now += 1
            changed = True
            print(f"pushed {item['repo']}@{item['branch']} {new_sha[:8]} ({item['msg']})")
        except Exception as exc:
            item["status"] = "error"
            item["error"] = str(exc)[:300]
            changed = True
            print(f"error {item['repo']}@{item['branch']} {item['sha'][:8]}: {item['error']}", file=sys.stderr)

    if changed:
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
