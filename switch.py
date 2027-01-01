"""Moves ClassyLegacy from moneyyrefined-oldmoney (old) to classylegacy-reels (new) on its own, safely.
Runs every hour (switch.yml). State in switch_state.json, result in SWITCH.md.

1. start:  once START_AFTER has passed, the old repo stops ClassyLegacy (reels_live_2.txt = no), the new
           repo gets the old repo's latest state (theme rotation, tracks, bad clips, last slot) and starts.
2. watch:  wait for the new repo's first 3 reels, and until the 3rd is 2 hours old. Reels that nobody can
           see (like the Development-mode ones) get exactly 0 reactions; visible ClassyLegacy reels always get
           some. Pass (3+ reactions in total, or any comment/share): the switch is made permanent (old workflow
           off). Fail, or no reel within 4 hours: everything goes back to the old repo.
"""
import base64
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

HERE = Path(__file__).parent
OWNER = "Adhaychavanke"
OLD, NEW = "moneyyrefined-oldmoney", "classylegacy-reels"
PAGE_ID = "892503753954224"
START_AFTER = "2027-01-01T18:30:00+05:30"       # so the first reel from the new repo is the 18:52 slot
API, GRAPH = "https://api.github.com", "https://graph.facebook.com/v23.0"
IST = timezone(timedelta(hours=5, minutes=30))
PAT = os.environ["GH_PAT"]
GH = {"Authorization": f"Bearer {PAT}", "Accept": "application/vnd.github+json"}
STATE = HERE / "switch_state.json"
NOW = datetime.now(IST)


def log(msg):
    print(msg)
    old = (HERE / "SWITCH.md").read_text() if (HERE / "SWITCH.md").exists() else "# ClassyLegacy switch log\n\n"
    head, _, rest = old.partition("\n\n")
    (HERE / "SWITCH.md").write_text(f"{head}\n\n- {NOW:%d %b %H:%M} IST: {msg}\n{rest}")


def read(repo, path):
    r = requests.get(f"{API}/repos/{OWNER}/{repo}/contents/{path}", headers=GH, timeout=60)
    r.raise_for_status()
    d = r.json()
    return base64.b64decode(d["content"]).decode(), d["sha"]


def write(repo, path, text, msg):
    try:
        _, sha = read(repo, path)
    except requests.HTTPError:
        sha = None
    body = {"message": msg, "content": base64.b64encode(text.encode()).decode()}
    if sha:
        body["sha"] = sha
    r = requests.put(f"{API}/repos/{OWNER}/{repo}/contents/{path}", headers=GH, json=body, timeout=60)
    r.raise_for_status()


def workflow(repo, wf, on):
    r = requests.put(f"{API}/repos/{OWNER}/{repo}/actions/workflows/{wf}/{'enable' if on else 'disable'}",
                     headers=GH, timeout=60)
    r.raise_for_status()


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00").replace("+0000", "+00:00")).astimezone(IST)


def page_posts(since):
    sys_token = os.environ["META_TOKEN_RAZERITE"]
    tok = requests.get(f"{GRAPH}/{PAGE_ID}", timeout=60,
                       params={"fields": "access_token", "access_token": sys_token}).json()["access_token"]
    r = requests.get(f"{GRAPH}/{PAGE_ID}/published_posts", timeout=60, params={
        "access_token": tok, "limit": 100, "since": int(since.timestamp()),
        "fields": "id,created_time,shares,reactions.summary(total_count).limit(0),comments.summary(total_count).limit(0)"}).json()
    if "error" in r:
        raise RuntimeError(r["error"].get("message"))
    return [(ts(p["created_time"]), p["reactions"]["summary"]["total_count"]
             + (p.get("comments") or {}).get("summary", {}).get("total_count", 0)
             + (p.get("shares") or {}).get("count", 0)) for p in r.get("data", [])]


def go_back(st, why):
    text, _ = read(NEW, "reel_state.json")
    write(NEW, "reels_live.txt", "no\n", "switch test failed: back to the old repo")
    write(OLD, "reel_state_2.json", text, "ClassyLegacy back here (state from classylegacy-reels)")
    write(OLD, "reels_live_2.txt", "yes\n", "ClassyLegacy back here")
    workflow(OLD, "reels_page2.yml", True)
    st["phase"] = "reverted"
    log(f"REVERTED to the old repo: {why}")


def main():
    st = json.loads(STATE.read_text()) if STATE.exists() else {"phase": "waiting"}
    phase = st["phase"]
    if phase in ("done", "reverted"):
        print(f"nothing to do ({phase})")
        return
    if phase == "waiting":
        if NOW < ts(START_AFTER):
            print(f"waiting until {START_AFTER}")
            return
        write(OLD, "reels_live_2.txt", "no\n", "ClassyLegacy moving to classylegacy-reels (test)")
        text, _ = read(OLD, "reel_state_2.json")
        state = json.loads(text)
        state["last_slot"] = max(state.get("last_slot", ""), NOW.replace(second=0, microsecond=0).isoformat())
        write(NEW, "reel_state.json", json.dumps(state, indent=1), "latest state from the old repo")
        write(NEW, "reels_live.txt", "yes\n", "ClassyLegacy test: posting from here")
        st.update(phase="watching", started=NOW.isoformat())
        log("Started: old repo paused for ClassyLegacy, new repo posting. Waiting for its first reel.")
    elif phase == "watching":
        started = ts(st["started"])
        posts = page_posts(started - timedelta(hours=1))
        mine = sorted(p for p in posts if p[0] >= started)
        if not mine:
            if NOW - started > timedelta(hours=4):
                go_back(st, "the new repo posted nothing within 4 hours")
            else:
                print("no reel from the new repo yet")
        elif len(mine) < 3 and NOW - started < timedelta(hours=10):
            print(f"{len(mine)} reel(s) from the new repo so far, {sum(r for _, r in mine)} engagement; waiting for 3")
        else:
            last_time = mine[min(2, len(mine) - 1)][0]
            total = sum(r for _, r in mine[:3])
            if NOW - last_time < timedelta(hours=2):
                print(f"3rd reel posted {last_time:%H:%M}; judging 2 hours after it ({total} engagement so far)")
            else:
                verdict = (f"first {min(3, len(mine))} reels from the new repo "
                           f"({mine[0][0]:%d %b %H:%M} to {last_time:%H:%M}) got {total} reactions/comments/shares")
                if total >= 3:
                    workflow(OLD, "reels_page2.yml", False)
                    st["phase"] = "done"
                    log(f"SWITCHED for good: {verdict}. Old ClassyLegacy workflow is off.")
                else:
                    go_back(st, verdict + " - looks invisible or blocked")
    STATE.write_text(json.dumps(st, indent=1))


if __name__ == "__main__":
    main()
