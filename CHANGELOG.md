# Changelog

Notable changes to auto-job-hunter, newest first. If you made your own copy from the template,
compare this list with your copy to see what's new. Full history is on the Commits page on GitHub.

## 1.10.0 (2026-11-30)

### Added
- **Weekly reminder to look up companies without a job board.** Once a week, `run_daily.py` starts the report with how many companies aren't being searched, the newest names and what to do. Why: the list grows quietly, and looking up hundreds at once is a big job.
- **`tools/company_boards.py`.** Writes `data/company_boards.csv` for you to paste careers links into, and `--apply` adds the job boards it can read. Other links and notes are saved so you aren't asked about those companies again.

## 1.9.0 (2026-10-29)

### Added
- **`home_state` in `config/profile.json` (optional).** Remote jobs that are open only in certain states are dropped when your state isn't one of them. Two cases are caught: the posting lists the states ("candidates must be based in California, Oregon, Washington, Utah, or Texas"; "eligible applicants must reside in one of the following states: ..."), or the location lists separate remote entries by state ("Remote Flex - North Carolina; Remote Flex - Texas; ..."). The report reason is "Remote, but not open to your state". The setup wizard fills it in from the state you enter. Leave it out to keep these jobs. Why: remote jobs that can't hire in your state were reaching the shortlist.

### Fixed
- **Jobs already in your tracker came back when the company name was written differently.** The title still has to match exactly, but the company now also matches on a name in parentheses ("Cambium Learning Group (Lexia)" and "Lexia Learning"), a longer form of the same name ("Kraken" and "Kraken Digital Asset Exchange"), or initials ("F&G" and "Fidelity & Guaranty Life Insurance Company").
- **Lever postings were read without their closing sections.** Pay and state lists often sit in the requirement lists or the closing paragraph, which were skipped. The whole posting is read now.
- **Jobs outside the US got through.** Remote jobs whose description is mostly in another alphabet (for example Ukrainian) now count as outside the US, and about 50 more foreign cities and regions were added (Manila, Kyiv, Latin America and others). A location ending in a US state code ("Dublin, CA", "Athens, GA") always counts as US.
- **Excluded industry words matched inside longer words.** "hospital" matched "Hospitality", so a hospitality company was dropped as healthcare. Pet and animal health ("pet health brands") no longer counts as "health" in the employer description.
- **Federal suitability checks counted as no clearance.** "DHS suitability" and similar federal background checks are Public Trust-type checks, so these jobs are now dropped with the other clearance jobs (when `exclude_clearance_required` is on).

## 1.8.1 (2026-10-26)

### Fixed
- **Remote jobs open to the US and Canada were dropped as "Outside the US".** A location like "Remote (United States | Canada)" or "Canada; United States" matched the foreign-place list and was excluded. A job now counts as outside the US only when it names a foreign place and no US place (a state, a major US city, your home area, or the country itself). Why: several well-paid remote roles open to US candidates were being excluded.
- **Jobs whose location is just "United States" or "US" were dropped as onsite.** With no city given, the job board's own remote/hybrid/onsite label wins when it has one; otherwise the description decides (remote wording such as "#LIRemote" or "fully remote" makes it remote), and if neither says, the job is kept as remote and flagged "check location".
- **"Latin America", "South America" and "Central America" now count as outside the US.** Before, "Remote - Latin America" could pass as a US remote job.

## 1.8.0 (2026-10-23)

### Added
- **Find companies on any job site, with an AI assistant.** A new section in AGENTS.md (and the Claude skill) walks your assistant through collecting employers from a site you choose (Built In, Wellfound, Indeed, Dice, ZipRecruiter, a city or industry job board): search your titles and locations, keep employers with a recent listing you could take, drop recruiters, staffing firms, excluded industries and companies you already have, show you the list for approval, then add it. It also covers being a good guest: go slowly, stop at any security check instead of getting around it, and never sign in for you. README Step 4 describes it for people. Why: the pipeline only searches companies on your list, and job sites are where most people discover employers.
- **`add_companies.py` reads lists from job sites.** `--file` now takes a CSV with a `company` column as well as a plain list. An optional `link` column with an apply link (Greenhouse, Lever, Ashby, SmartRecruiters, Workable or Workday) fills in that company's job board directly, with no guessing, including for companies already on your list that had no board yet. `--source "Site name"` records where each company came from (`discovered_via`). `--dry-run` shows what would be added, skipped and filled in.

### Changed
- `add_companies.py` now skips recruiters, staffing firms and aggregators, your `excluded_companies`, and names containing one of your `excluded_industry_words`, and lists names that look like companies you already have so you can check for duplicates.

## 1.7.0 (2026-10-23)

### Added
- **Find companies automatically** (`tools/discover_companies.py`). Reads the Common Crawl index (a free public archive of the web) to find Greenhouse, Lever and Ashby job boards, checks each board's current jobs once, and adds every company with a job that passes your title, location and industry rules, board included. Safe to stop and restart; `--dry-run` reports without changing anything; boards without a match are rechecked after 30 days, so a monthly run finds companies that start hiring. Why: the pipeline only searches companies on your list, and people starting from scratch had no list at all.
- The setup wizard offers to find companies when your list has fewer than 25 companies with a job board.

## 1.6.0 (2026-10-23)

### Added
- **Google Sheets trackers.** Your tracker can now be an Excel file, a Google Sheet, or a CSV file. `add_to_tracker.py` writes new jobs straight into a Google Sheet (dates as dates, a clickable Link, flags in Assistant Notes, your Notes untouched), and `import_tracker.py` reads it. Before each change a CSV copy is saved in `tracker/backups/`. Setup uses a Google service account; README.md, "Using Google Sheets", walks through it. Needs `pip3 install gspread`. Why: many people keep their tracker in Google Sheets rather than Excel.
- **Tracker step in the setup wizard.** The wizard asks whether you use Excel, Google Sheets or CSV and sets that up: it can create a tracker from the template, test the Google connection, add the template headers to an empty sheet, and ask for your column names when it can't find them. Run only this part with `python3 setup_wizard.py --tracker`.

### Changed
- `config/tracker_map.json` now also records where your tracker is (`source`). `import_tracker.py` and `add_to_tracker.py` use it, so they no longer need a path (a path or Google Sheets link still works and takes priority). Existing setups keep working: with no `source`, the tools use `tracker/my_job_tracker.xlsx` as before.
- `run_daily.py` suggests the right next command for your tracker type.

## 1.5.0 (2026-10-22)

### Added
- **`tools/add_to_tracker.py`: every qualifying job goes into your tracker.** It backs up your tracker to `tracker/backups/`, adds each job that passed your Fit Score gate (Status New, date, link, salary, location, work type, source, Fit Score), skips jobs already there, and updates `seen.json` so they don't come back. `--dry-run` shows what would be added. `run_daily.py` prints the command when jobs qualify. Why: approving 25 jobs one at a time before they're tracked is too slow. Now you review them in the tracker at your own pace.
- **Assistant Notes column** in the tracker template (.xlsx and .csv). Your assistant's Resume Match reasoning and flags go here, so **Notes stays yours.** `add_to_tracker.py` adds the column to an existing tracker that doesn't have one. `migrate_tracker.py` now puts its own notes (original status, unrecognized work type) in Assistant Notes and copies your Notes unchanged.
- **Review pass** in the AI assistant guide (AGENTS.md, CLAUDE.md and the Claude skill): when you finish reviewing, the assistant reads your Status and Notes, asks about patterns (for example, several jobs skipped as "too junior"), and suggests `profile.json` changes, made only after you agree.

### Changed
- The daily routine in AGENTS.md, the skill and the README: no per-job approval; the assistant adds every qualifying job, fills in Resume Match and Assistant Notes, and gives a short summary instead of asking about each job. Assistants never write in your Notes column.
- `export_shortlist.py` (for CSV trackers) includes the Assistant Notes column and puts flags there instead of in Notes.

## 1.4.0 (2026-10-22)

### Changed
- **Industry exclusions look beyond the job title.** Your `excluded_industry_words` are now also checked against the company name ("Spring Health") and how the posting describes the employer in its opening lines ("FreedomCare is a healthcare company"). Only the first 800 characters are read, and the word has to sit near "company", "provider", "platform" and similar, so benefits text like "Healthcare Plan" doesn't count. Excluded jobs still show as "Excluded industry word" in the report. Why: healthcare employers with neutral job titles ("Senior Insights Analyst") were reaching the qualifying list.
- **"Director" and "Head of" are suggested title exclusions.** The setup wizard's default list and the example `profile.json` now include them. Your existing `profile.json` is not changed; add them yourself if you want. "Associate Director" still passes through the default title exceptions.

### Docs
- README, AGENTS.md and the setup wizard explain where industry words are checked.

## 1.3.0 (2026-10-22)

### Added
- **Bring your existing tracker** (`tools/migrate_tracker.py`). Copies any tracker (Excel or CSV, any column layout) into the template: matches common column names automatically, standardizes statuses and dates, keeps links and extra columns, and never changes the original. `--dry-run` shows the column matches first. Then `import_tracker.py` carries your history over and adds every company in it to the search list.
- **Guide for AI assistants** (`AGENTS.md`): what the project does, a step-by-step setup conversation (including asking for and migrating an existing tracker), the daily routine, Resume Match scoring, tracker columns and status mapping, and rules (never apply or contact anyone without permission, don't overwrite the person's tracker, keep personal data out of git).
- **`CLAUDE.md`** so Claude Code loads the guide automatically, and a **Claude skill** (`skills/job-search-assistant/`) people can install.
- README sections: "Already tracking your applications somewhere?" and "Using an AI assistant".

### Changed
- `tracker/` is excluded from git, and is now the suggested home for your tracker.

## 1.2.0 (2026-10-21)

### Added
- **One-command daily run with a report** (`python3 run_daily.py`). Collects from every board, scores, and saves `reports/report_YYYY-MM-DD.md` with jobs found, excluded by your criteria (with a count per reason), already in your tracker, and qualifying for your tracker. It also lists every excluded job with its reason and includes the full descriptions of the qualifying jobs for Resume Match. Set `JOB_REPORT_DIR` to save reports somewhere else. `--report` rebuilds the report without collecting again.
- **Security clearance setting.** `exclude_clearance_required` in `config/profile.json` (default `true`) skips postings that require a clearance. "Clearance Required: None" is not treated as a requirement. The setup wizard now asks whether you hold an active clearance.
- **Title exclusion exceptions.** `excluded_title_exceptions` in `profile.json` keeps phrases such as Senior Associate, Associate Principal and Associate Director even when "Associate" is an excluded word.
- **Diagnostic mode.** `python3 collectors/collect.py --debug` prints every matching job and why it was kept or excluded, and for Workday how many matching titles each site returned.

### Changed
- **Home-area jobs that don't state remote, hybrid or onsite are kept,** flagged `check if hybrid`, and scored as hybrid. Jobs that say onsite are treated as onsite. Previously these were treated as onsite and usually dropped.
- **Each board is searched once per run,** even if two company entries point to the same board.
- **Scoring re-applies all collection rules,** including title exclusions, industry words and clearance, so changes to `profile.json` take effect without collecting again.
- **Collection summary** now prints found, excluded, already in tracker, and kept for scoring.

### Fixed
- **Title exclusions match whole words only.** "Intern" no longer excludes "Internal Audit Data Analyst".
- **Workday postings marked onsite** in Workday's own work-type field are now recognized as onsite.

## 1.1.1 (2026-10-21)

### Fixed
- **False Workable matches.** Workable returns a company name even for boards that don't exist, so `find_boards.py` now requires at least one real job posting.
- **Board finder appearing to hang.** Each guess times out after 8 seconds with no retries.

## 1.1.0 (2026-10-21)

### Added
- **Setup wizard** (`python3 setup_wizard.py`). About 15 plain-language questions that write `config/profile.json`, with answer checking, a summary with example scores, and a backup of your previous settings.
- **MIT license.** Free to use, change and share.

## 1.0.0 (2026-10-21)

### Added
- First release: collectors for Greenhouse, Lever, Ashby, SmartRecruiters, Workable and Workday; board finder and Workday address finder; Fit Score scoring from a single `config/profile.json`; tracker template (Excel and CSV); tracker import, company import and shortlist export tools; Resume Match guide for Claude; getting-started README.
