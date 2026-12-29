# control-room

The sync bot and the shared notebook for the Page automation. Public; no tokens or keys ever go in files here.

- sync.py + .github/workflows/sync.yml: every 15 minutes, carries out new jobs that the Claude chat puts
  in the Drive folder bot-updates (inside the clips folder): pushes files to repos, creates repos, copies
  secrets into them, runs test posts, switches workflows on or off.
- LOG.md: what every job did (newest first). done_jobs.txt: jobs already carried out.
- STATUS.md: current state of every Page.

Secrets saved here (Settings > Secrets and variables > Actions), entered once by the owner:
GH_PAT (classic token, scopes repo + workflow), GOOGLE_SERVICE_ACCOUNT, GEMINI_API_KEY, GROQ_API_KEY,
META_TOKEN (after the Meta System User exists). The bot copies the ones a Page needs into that Page's repo.
