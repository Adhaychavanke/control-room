"""Sync bot: carries out jobs that the original Claude chat drops into the Drive folder bot-updates.

Every run (every 15 minutes):
  1. list bot-updates on Drive (read through the service account), find job files job-*.json not done yet
  2. run each job's steps in order, with the zips the job names (also in bot-updates)
  3. write the result to LOG.md and done_jobs.txt in this repo (public, so the chat can read it)

Job file (JSON):
  {"id": "2026-12-29-01", "note": "what this job is for",
   "steps": [
     {"do": "push_zip",  "repo": "stoicrise-autopost", "zip": "x.zip", "strip": "folder-inside-zip",
      "delete": ["old/file.py"], "message": "commit message"},
     {"do": "create_repo", "repo": "herdesire-posts", "description": "..."},
     {"do": "set_secrets", "repo": "herdesire-posts", "names": ["META_TOKEN", "GEMINI_API_KEY"]},
     {"do": "set_file", "repo": "herdesire-posts", "path": "live.txt", "text": "yes\\n", "message": "..."},
     {"do": "run_workflow", "repo": "herdesire-posts", "workflow": "posts.yml", "inputs": {"mode": "test"}},
     {"do": "disable_workflow", "repo": "moneyyrefined-oldmoney", "workflow": "reels_page2.yml"},
     {"do": "enable_workflow", "repo": "...", "workflow": "..."},
     {"do": "set_ref", "repo": "page-engine", "branch": "stable", "from": "main"}
   ]}
Secrets the bot can copy into other repos: only those saved in THIS repo and passed to it by the
workflow (GH_PAT is never copied). Values never appear in logs or files.
"""
import base64
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

HERE = Path(__file__).parent
FOLDER = os.environ.get("BRIDGE_FOLDER_ID") or "1tEzA2TlGDPG4DtOtU9MXOAqDmNUvNF5R"
OWNER = os.environ.get("GH_OWNER") or "Adhaychavanke"
PAT = os.environ["GH_PAT"]
API = "https://api.github.com"
GH = {"Authorization": f"Bearer {PAT}", "Accept": "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28"}
COPYABLE = ["META_TOKEN", "GOOGLE_SERVICE_ACCOUNT", "GOOGLE_API_KEY", "GEMINI_API_KEY", "GROQ_API_KEY",
            "CF_ACCOUNT_ID", "CF_API_TOKEN"]
DONE = HERE / "done_jobs.txt"
LOG = HERE / "LOG.md"
IST = timezone(timedelta(hours=5, minutes=30))


# ---------- Drive (read only, service account) ----------
def drive_session():
    from google.oauth2 import service_account
    from google.auth.transport.requests import AuthorizedSession
    info = json.loads(os.environ["GOOGLE_SERVICE_ACCOUNT"])
    creds = service_account.Credentials.from_service_account_info(
        info, scopes=["https://www.googleapis.com/auth/drive.readonly"])
    return AuthorizedSession(creds)


def drive_list(s):
    out, token = [], None
    while True:
        r = s.get("https://www.googleapis.com/drive/v3/files", params={
            "q": f"'{FOLDER}' in parents and trashed = false", "pageSize": 1000, "pageToken": token,
            "fields": "nextPageToken, files(id, name, mimeType, modifiedTime, size)"}, timeout=60)
        r.raise_for_status()
        d = r.json()
        out += d.get("files", [])
        token = d.get("nextPageToken")
        if not token:
            return out


def drive_get(s, fid):
    r = s.get(f"https://www.googleapis.com/drive/v3/files/{fid}", params={"alt": "media"}, timeout=300)
    r.raise_for_status()
    return r.content


# ---------- GitHub ----------
def gh(method, path, ok=(200, 201, 204), **kw):
    r = requests.request(method, f"{API}{path}", headers=GH, timeout=60, **kw)
    if r.status_code not in ok:
        raise RuntimeError(f"GitHub {method} {path}: {r.status_code} {r.text[:300]}")
    return r.json() if r.text.strip() else {}


def git(*args, cwd=None):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"git {' '.join(args[:2])} failed: {(r.stderr or r.stdout).replace(PAT, '***')[-400:]}")
    return r.stdout


def clone(repo):
    d = Path(tempfile.mkdtemp())
    git("clone", "--depth", "1", f"https://x-access-token:{PAT}@github.com/{OWNER}/{repo}.git", str(d / "r"))
    git("config", "user.name", "sync-bot", cwd=d / "r")
    git("config", "user.email", "sync-bot@users.noreply.github.com", cwd=d / "r")
    return d / "r"


def commit_push(path, message):
    git("add", "-A", cwd=path)
    if not git("status", "--porcelain", cwd=path).strip():
        return "nothing changed"
    git("commit", "-m", message, cwd=path)
    for attempt in range(3):
        try:
            git("push", cwd=path)
            break
        except RuntimeError:
            if attempt == 2:
                raise
            git("pull", "--rebase", cwd=path)
            time.sleep(3)
    return git("rev-parse", "--short", "HEAD", cwd=path).strip()


def step_push_zip(st, files):
    data = files[st["zip"]]
    repo = clone(st["repo"])
    z = zipfile.ZipFile(io.BytesIO(data))
    strip = st.get("strip", "").strip("/")
    n = 0
    for info in z.infolist():
        name = info.filename
        if strip:
            if not name.startswith(strip + "/"):
                continue
            name = name[len(strip) + 1:]
        if not name or name.endswith("/") or "__pycache__" in name or name.startswith(".git/"):
            continue
        target = repo / name
        if ".." in Path(name).parts:
            raise RuntimeError(f"unsafe path in zip: {name}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(z.read(info))
        n += 1
    for rel in st.get("delete", []):
        p = repo / rel
        if p.is_dir():
            shutil.rmtree(p)
        elif p.exists():
            p.unlink()
    sha = commit_push(repo, st.get("message", f"update from sync bot ({st['zip']})"))
    return f"{n} files -> {st['repo']} ({sha})"


def step_set_file(st, files):
    repo = clone(st["repo"])
    p = repo / st["path"]
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(st["text"])
    return f"{st['path']} in {st['repo']}: " + commit_push(repo, st.get("message", f"set {st['path']}"))


def step_create_repo(st, files):
    r = requests.get(f"{API}/repos/{OWNER}/{st['repo']}", headers=GH, timeout=60)
    if r.status_code == 200:
        return f"{st['repo']} already exists"
    gh("POST", "/user/repos", json={"name": st["repo"], "description": st.get("description", ""),
                                     "private": False, "auto_init": True})
    for _ in range(10):                       # wait until the first commit exists
        if requests.get(f"{API}/repos/{OWNER}/{st['repo']}/commits", headers=GH, timeout=60).status_code == 200:
            break
        time.sleep(3)
    gh("PUT", f"/repos/{OWNER}/{st['repo']}/actions/permissions/workflow",
       json={"default_workflow_permissions": "write", "can_approve_pull_request_reviews": False})
    return f"created https://github.com/{OWNER}/{st['repo']}"


def step_set_secrets(st, files):
    from nacl import encoding, public
    key = gh("GET", f"/repos/{OWNER}/{st['repo']}/actions/secrets/public-key")
    pk = public.PublicKey(key["key"].encode(), encoding.Base64Encoder())
    done, missing = [], []
    for entry in st["names"]:
        src, _, dest = entry.partition(":")      # "META_TOKEN_RAZERITE:META_TOKEN" copies under another name
        dest = dest or src
        if src not in COPYABLE and not src.startswith("META_TOKEN_"):
            missing.append(f"{src} (not allowed)")
            continue
        val = os.environ.get(src, "")
        if not val.strip():
            missing.append(f"{src} (not saved in control-room)")
            continue
        enc = base64.b64encode(public.SealedBox(pk).encrypt(val.encode())).decode()
        gh("PUT", f"/repos/{OWNER}/{st['repo']}/actions/secrets/{dest}", json={"encrypted_value": enc, "key_id": key["key_id"]})
        done.append(dest if dest == src else f"{src} as {dest}")
    msg = f"secrets set in {st['repo']}: {', '.join(done) or 'none'}"
    if missing:
        msg += f"; missing: {', '.join(missing)}"
    return msg


def step_run_workflow(st, files):
    for attempt in range(8):                  # a just-pushed workflow can take a minute to be known
        try:
            gh("POST", f"/repos/{OWNER}/{st['repo']}/actions/workflows/{st['workflow']}/dispatches",
               json={"ref": st.get("ref", "main"), "inputs": st.get("inputs", {})})
            break
        except RuntimeError:
            if attempt == 7:
                raise
            time.sleep(15)
    return f"started {st['workflow']} in {st['repo']} with {st.get('inputs', {})}: https://github.com/{OWNER}/{st['repo']}/actions"


def step_workflow_state(st, files, enable):
    gh("PUT", f"/repos/{OWNER}/{st['repo']}/actions/workflows/{st['workflow']}/{'enable' if enable else 'disable'}")
    return f"{'enabled' if enable else 'disabled'} {st['workflow']} in {st['repo']}"


def step_set_ref(st, files):
    """{"do": "set_ref", "repo": "page-engine", "branch": "stable", "from": "main"}"""
    sha = gh("GET", f"/repos/{OWNER}/{st['repo']}/git/ref/heads/{st.get('from', 'main')}")["object"]["sha"]
    r = requests.get(f"{API}/repos/{OWNER}/{st['repo']}/git/ref/heads/{st['branch']}", headers=GH, timeout=60)
    if r.status_code == 200:
        gh("PATCH", f"/repos/{OWNER}/{st['repo']}/git/refs/heads/{st['branch']}", json={"sha": sha, "force": True})
    else:
        gh("POST", f"/repos/{OWNER}/{st['repo']}/git/refs", json={"ref": f"refs/heads/{st['branch']}", "sha": sha})
    return f"{st['repo']} {st['branch']} -> {sha[:7]}"


STEPS = {"set_ref": step_set_ref, "push_zip": step_push_zip, "set_file": step_set_file, "create_repo": step_create_repo,
         "set_secrets": step_set_secrets, "run_workflow": step_run_workflow,
         "disable_workflow": lambda st, f: step_workflow_state(st, f, False),
         "enable_workflow": lambda st, f: step_workflow_state(st, f, True)}


def main():
    done = set(DONE.read_text().split()) if DONE.exists() else set()
    s = drive_session()
    listing = drive_list(s)
    by_name = {f["name"]: f for f in listing}
    jobs = sorted(f["name"] for f in listing if f["name"].startswith("job-") and f["name"].endswith(".json"))
    todo = [j for j in jobs if j not in done]
    print(f"{len(listing)} files in bot-updates, {len(jobs)} jobs, {len(todo)} new")
    if not todo:
        return
    entries = []
    for jname in todo:
        now = datetime.now(IST).strftime("%d %b %Y %H:%M IST")
        try:
            job = json.loads(drive_get(s, by_name[jname]["id"]))
        except Exception as e:
            entries.append(f"## {now} - {jname}: FAILED to read job ({e})\n")
            done.add(jname)
            continue
        lines = [f"## {now} - {jname}", f"{job.get('note', '')}", ""]
        files, ok = {}, True
        for i, st in enumerate(job.get("steps", []), 1):
            try:
                z = st.get("zip")
                if z and z not in files:
                    if z not in by_name:
                        raise RuntimeError(f"{z} is not in bot-updates")
                    files[z] = drive_get(s, by_name[z]["id"])
                result = STEPS[st["do"]](st, files)
                lines.append(f"- step {i} {st['do']}: OK - {result}")
            except Exception as e:
                lines.append(f"- step {i} {st['do']}: FAILED - {str(e).replace(PAT, '***')}")
                lines.append("- remaining steps skipped")
                ok = False
                break
        lines.append(f"- result: {'DONE' if ok else 'STOPPED'}")
        entries.append("\n".join(lines) + "\n")
        done.add(jname)
        print("\n".join(lines))
    old = LOG.read_text() if LOG.exists() else "# Sync bot log (newest first)\n\n"
    head, _, rest = old.partition("\n\n")
    LOG.write_text(head + "\n\n" + "\n".join(reversed(entries)) + "\n" + rest)
    DONE.write_text("\n".join(sorted(done)) + "\n")


if __name__ == "__main__":
    main()
