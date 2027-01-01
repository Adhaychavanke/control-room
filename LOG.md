# Sync bot log (newest first)

## 01 Jan 2027 10:13 IST - job-0021.json
Automatic ClassyLegacy switch: from 18:30 today the new repo posts; after its first 3 reels prove visible it becomes permanent, otherwise it goes back to the old repo by itself.

- step 1 set_file: OK - switch.py in control-room: 9a421d6
- step 2 set_file: OK - .github/workflows/switch.yml in control-room: 584d006
- result: DONE

## 01 Jan 2027 09:35 IST - job-0020.json
Health check with the real error lines (read-only).

- step 1 health: OK - HEALTH.md written: 9 repos, 6 things to look at
- result: DONE

## 01 Jan 2027 09:24 IST - job-0019.json
URGENT: ClassyLegacy reels from the new repo reach nobody (new app still in Development mode). Post from the old repo again until the app is Live. Health check shows real error lines.

- step 1 set_file: OK - reels_live.txt in classylegacy-reels: f3723b2
- step 2 set_file: OK - reel_state_2.json in moneyyrefined-oldmoney: 1b606df
- step 3 set_file: OK - reels_live_2.txt in moneyyrefined-oldmoney: cbfb5ba
- step 4 enable_workflow: OK - enabled reels_page2.yml in moneyyrefined-oldmoney
- step 5 set_file: OK - sync.py in control-room: a7306e8
- result: DONE

## 01 Jan 2027 09:02 IST - job-0018.json
MoneyRefined uses only nstopwealth clips; lag check on the actual frames of every piece (live repo + engine); read-only insights report for all Pages; health check of all repos.

- step 1 set_file: OK - reel_bot.py in moneyyrefined-oldmoney: 1d3eb4d
- step 2 set_file: OK - .github/workflows/reels.yml in moneyyrefined-oldmoney: ff352c0
- step 3 set_file: OK - reel_bot.py in page-engine: 65abc89
- step 4 set_ref: OK - page-engine stable -> 65abc89
- step 5 set_file: OK - insights.py in comment-replier: 2c3c418
- step 6 set_file: OK - .github/workflows/insights.yml in comment-replier: c2cbcb7
- step 7 run_workflow: OK - started insights.yml in comment-replier with {'days': '10'}: https://github.com/Adhaychavanke/comment-replier/actions
- step 8 health: OK - HEALTH.md written: 9 repos, 6 things to look at
- result: DONE

## 30 Dec 2026 22:50 IST - job-0017.json
HerDesire goes live. ClassyLegacy switch: old workflow off, new repo classylegacy-reels on; MoneyRefined also avoids ClassyLegacy's shot orders.

- step 1 set_file: OK - live.txt in herdesire-posts: 5bd9166
- step 2 set_file: OK - reel_bot.py in moneyyrefined-oldmoney: b92df55
- step 3 set_file: OK - .github/workflows/reels.yml in moneyyrefined-oldmoney: e951bb4
- step 4 disable_workflow: OK - disabled reels_page2.yml in moneyyrefined-oldmoney
- step 5 set_file: OK - reels_live_2.txt in moneyyrefined-oldmoney: 1483f45
- step 6 set_file: OK - reel_state.json in classylegacy-reels: 5d76d32
- step 7 set_file: OK - reels_live.txt in classylegacy-reels: 0c5803d
- result: DONE

## 30 Dec 2026 22:50 IST - job-0015.json
Sync bot update: new read-only 'health' step (checks every repo, workflow runs, commits, access) -> HEALTH.md.

- step 1 set_file: OK - sync.py in control-room: 185311d
- step 2 set_file: OK - .github/workflows/sync.yml in control-room: c0c2090
- result: DONE

## 30 Dec 2026 22:50 IST - job-0014.json
Reels: never crash over stuttering clips (try 20 picks, then post anyway) - live repo and engine.

- step 1 set_file: OK - reel_bot.py in moneyyrefined-oldmoney: 1d5858a
- step 2 set_file: OK - reel_bot.py in page-engine: 950764d
- step 3 set_ref: OK - page-engine stable -> 950764d
- result: DONE

## 30 Dec 2026 20:08 IST - job-0013.json
ClassyLegacy to its own repo, step 1: engine gets the duplicate/stutter fix (stable), create classylegacy-reels (paused), secrets, test reels (nothing posted).

- step 1 push_zip: OK - 1 files -> page-engine (e1d80ed)
- step 2 set_ref: OK - page-engine stable -> e1d80ed
- step 3 create_repo: OK - created https://github.com/Adhaychavanke/classylegacy-reels
- step 4 push_zip: OK - 8 files -> classylegacy-reels (7e4a830)
- step 5 set_secrets: OK - secrets set in classylegacy-reels: META_TOKEN_RAZERITE as META_TOKEN, GOOGLE_SERVICE_ACCOUNT; missing: GOOGLE_API_KEY (not saved in control-room)
- step 6 run_workflow: OK - started reels.yml in classylegacy-reels with {'mode': 'test'}: https://github.com/Adhaychavanke/classylegacy-reels/actions
- result: DONE

## 30 Dec 2026 19:17 IST - job-0012.json
Copy META_TOKEN_LIMITLESS (and META_TOKEN_RAZERITE if saved) to comment-replier; token check, nothing posted.

- step 1 set_secrets: OK - secrets set in comment-replier: META_TOKEN_LIMITLESS, META_TOKEN_RAZERITE
- step 2 run_workflow: OK - started replies.yml in comment-replier with {'mode': 'check'}: https://github.com/Adhaychavanke/comment-replier/actions
- result: DONE

## 30 Dec 2026 00:58 IST - job-0011.json
Comment replier goes live (StoicRise, HerDesire; others when their tokens exist).

- step 1 set_file: OK - pages.json in comment-replier: d8908e2
- result: DONE

## 30 Dec 2026 00:03 IST - job-0010.json
New META_TOKEN (with comment permissions): copy to comment-replier and herdesire-posts, dry run comments again.

- step 1 set_secrets: OK - secrets set in comment-replier: META_TOKEN
- step 2 set_secrets: OK - secrets set in herdesire-posts: META_TOKEN
- step 3 run_workflow: OK - started replies.yml in comment-replier with {'mode': 'dry'}: https://github.com/Adhaychavanke/comment-replier/actions
- result: DONE

## 29 Dec 2026 23:57 IST - job-0009.json
Post the two approved ClassyLegacy previews: mafia_1 on MoneyRefined, mafia_2 on ClassyLegacy (each Page's next scheduled reel is skipped).

- step 1 push_zip: OK - 2 files -> moneyyrefined-oldmoney (0dbaf67)
- step 2 run_workflow: OK - started post_file.yml in moneyyrefined-oldmoney with {'file': 'reel_test_2/mafia_1.mp4', 'text': 'Big money never comes clean.', 'page': ''}: https://github.com/Adhaychavanke/moneyyrefined-oldmoney/actions
- step 3 run_workflow: OK - started post_file.yml in moneyyrefined-oldmoney with {'file': 'reel_test_2/mafia_2.mp4', 'text': 'Money is money, legal or illegal.', 'page': '2'}: https://github.com/Adhaychavanke/moneyyrefined-oldmoney/actions
- result: DONE

## 29 Dec 2026 23:47 IST - job-0008.json
Reels: skip duplicate copies of the same video and clips that stutter; preview workflow; ClassyLegacy preview with the new mafia track (nothing posted).

- step 1 push_zip: OK - 2 files -> moneyyrefined-oldmoney (6fa09bb)
- step 2 run_workflow: OK - started reel_preview.yml in moneyyrefined-oldmoney with {'music_folder': '1XqtKeYBiixbxqG608xCIjdSkR2wa-MXx', 'page': '2', 'themes': 'mafia,mafia'}: https://github.com/Adhaychavanke/moneyyrefined-oldmoney/actions
- result: DONE

## 29 Dec 2026 23:47 IST - job-0007.json
Comment replier: fix the save step (dry-run results were not saved), run the dry run again.

- step 1 set_file: OK - .github/workflows/replies.yml in comment-replier: 48bcd08
- step 2 run_workflow: OK - started replies.yml in comment-replier with {'mode': 'dry'}: https://github.com/Adhaychavanke/comment-replier/actions
- result: DONE

## 29 Dec 2026 23:15 IST - job-0006.json
Comment replier for all Pages: new repo, secrets, first run as a dry run (nothing posted).

- step 1 create_repo: OK - created https://github.com/Adhaychavanke/comment-replier
- step 2 push_zip: OK - 5 files -> comment-replier (cb5da1d)
- step 3 set_secrets: OK - secrets set in comment-replier: META_TOKEN, GROQ_API_KEY, GEMINI_API_KEY; missing: META_TOKEN_LIMITLESS (not saved in control-room), META_TOKEN_RAZERITE (not saved in control-room)
- step 4 run_workflow: OK - started replies.yml in comment-replier with {'mode': 'dry'}: https://github.com/Adhaychavanke/comment-replier/actions
- result: DONE

## 29 Dec 2026 22:20 IST - job-0005.json
HerDesire warm-up schedule: 8 posts a day (5 reels, 3 photos). Still OFF (live.txt = no) until the owner says go.

- step 1 set_file: OK - page.json in herdesire-posts: e8cb1cb
- result: DONE

## 29 Dec 2026 21:37 IST - job-0004.json
Stable engine label; Pages and templates use it. HerDesire: approved 20 quotes first, style examples, 15 new spares. Then HerDesire test run (posts nothing).

- step 1 set_ref: OK - page-engine stable -> 8b993a7
- step 2 push_zip: OK - 4 files -> herdesire-posts (568306c)
- step 3 push_zip: OK - 1 files -> card-template (c0f3a2d)
- step 4 push_zip: OK - 1 files -> montage-template (d9fc829)
- step 5 run_workflow: OK - started posts.yml in herdesire-posts with {'mode': 'test'}: https://github.com/Adhaychavanke/herdesire-posts/actions
- result: DONE

## 29 Dec 2026 21:30 IST - job-0003.json
Sync bot update (stable engine label, key copying under other names, retries) + HerDesire repo with its keys. Nothing posts (live.txt = no).

- step 1 push_zip: OK - 2 files -> control-room (1404772)
- step 2 create_repo: OK - created https://github.com/Adhaychavanke/herdesire-posts
- step 3 push_zip: OK - 15 files -> herdesire-posts (2644210)
- step 4 set_secrets: OK - secrets set in herdesire-posts: META_TOKEN, GEMINI_API_KEY, GROQ_API_KEY
- result: DONE

## 29 Dec 2026 21:03 IST - job-0002.json
Create the shared engine and the two Page templates (nothing posts).

- step 1 create_repo: OK - created https://github.com/Adhaychavanke/page-engine
- step 2 push_zip: OK - 15 files -> page-engine (8b993a7)
- step 3 create_repo: OK - created https://github.com/Adhaychavanke/montage-template
- step 4 push_zip: OK - 7 files -> montage-template (a992a44)
- step 5 create_repo: OK - created https://github.com/Adhaychavanke/card-template
- step 6 push_zip: OK - 10 files -> card-template (850dd74)
- result: DONE

## 29 Dec 2026 20:27 IST - job-0001.json
StoicRise: 9 s reels, music loops without gaps or clicks (render.py).

- step 1 push_zip: OK - 1 files -> stoicrise-autopost (c284c0a)
- result: DONE

