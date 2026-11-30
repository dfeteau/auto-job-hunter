"""Look up job boards for companies the board finders couldn't match, a few at a time.
Usage: python3 tools/company_boards.py                      (list them and write data/company_boards.csv)
       python3 tools/company_boards.py --apply --dry-run    (show what your links would change)
       python3 tools/company_boards.py --apply              (save the links to config/companies.json)

Open data/company_boards.csv, find each company's careers page, and paste the address of its job list in the
"link" column. If there is nothing to paste, write a short note instead ("internal system", "closed"). Rows you
leave blank are asked about again. A Greenhouse, Lever, Ashby, SmartRecruiters, Workable or Workday address
adds the company's job board. Any other link or note is saved, so you aren't asked about that company again.

run_daily.py shows a reminder in the report once a week while any company still needs a look.
"""
import csv, json, re, sys, shutil, pathlib, datetime
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "collectors"))
sys.path.insert(0, str(ROOT / "tools"))
import common
from common import norm_co
from add_companies import board_from_link
from find_boards import SKIP_RE

SHEET = ROOT / "data" / "company_boards.csv"
STATE = ROOT / "data" / "board_reminder.json"
EVERY_DAYS = 7
LINK = re.compile(r"^(https?://\S+|[\w-]+(\.[\w-]+)*\.[A-Za-z]{2,}(/\S*)?)$")

def pending(companies):
    """(to look up, not searched yet): companies with no board that nobody has looked up."""
    open_ = [c for c in companies if not c.get("ats") and not c.get("skip") and not c.get("careers_url")
             and not c.get("board_note") and not SKIP_RE.search(c["company"])]
    return [c for c in open_ if c.get("probed")], [c for c in open_ if not c.get("probed")]

def read_sheet():
    """{company key: (company, link)} from the lookup sheet, if there is one."""
    if not SHEET.exists(): return {}
    with SHEET.open(newline="", encoding="utf-8-sig") as f:
        return {norm_co(r.get("company")): (r["company"].strip(), (r.get("link") or "").strip())
                for r in csv.DictReader(f) if (r.get("company") or "").strip()}

def write_sheet(todo):
    """List the companies to look up, newest first, keeping any links already typed in."""
    typed = {k: v for k, v in read_sheet().items() if v[1]}
    SHEET.parent.mkdir(parents=True, exist_ok=True)
    with SHEET.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["company", "link"])
        listed = set()
        for c in reversed(todo):
            k = norm_co(c["company"]); listed.add(k)
            w.writerow([c["company"], typed.get(k, ("", ""))[1]])
        for k, (name, link) in typed.items():
            if k not in listed: w.writerow([name, link])

def reminder(today=None):
    """Report lines for the weekly reminder, or [] when it isn't due or there is nothing to look up."""
    today = today or datetime.date.today()
    todo, unsearched = pending(common.load("companies.json")["companies"])
    if not todo and not unsearched: return []
    try: last = datetime.date.fromisoformat(json.loads(STATE.read_text())["last_shown"])
    except (OSError, ValueError, KeyError, TypeError): last = None
    # shown again on the same day, so rebuilding the report keeps it
    if last and 0 < (today - last).days < EVERY_DAYS: return []
    L = ["## Weekly reminder: companies without a job board", ""]
    if todo:
        try: write_sheet(todo)
        except OSError as e: L += [f"(Couldn't update data/company_boards.csv: {e.strerror}.)", ""]
        names = ", ".join(c["company"] for c in list(reversed(todo))[:10])
        L += [f"**Companies not being searched because no job board was found: {len(todo)}.** "
              "A few minutes each week keeps this list short.", "",
              f"Newest: {names}{' and more' if len(todo) > 10 else ''}.", "",
              "1. Open `data/company_boards.csv` and paste each company's careers or job-list link "
              "(or a short note if there isn't one).",
              "2. Run `python3 tools/company_boards.py --apply`.", ""]
    if unsearched:
        L += [f"Companies not yet searched for a board: {len(unsearched)}. Run "
              "`python3 collectors/find_boards.py` first.", ""]
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps({"last_shown": today.isoformat()}))
    return L

def apply(dry):
    rows = {k: v for k, v in read_sheet().items() if v[1]}
    if not rows: sys.exit(f"No links or notes found in {SHEET}. Run without --apply to create it.")
    data = common.load("companies.json")
    by_key = {norm_co(c["company"]): c for c in data["companies"]}
    boards, saved, skipped = [], [], []
    for key, (name, text) in rows.items():
        c = by_key.get(key)
        if c is None: skipped.append(f"{name} (not on your company list)"); continue
        if c.get("ats"): skipped.append(f"{name} (already has a job board)"); continue
        is_link = bool(LINK.match(text))
        ats, token, wd = board_from_link(text) if is_link else (None, None, None)
        if ats:
            c.update(ats=ats, token=token, match_check="from careers link")
            if wd: c["workday_url"] = wd
            boards.append(f"{c['company']} -> {ats}:{token or wd}")
        else:
            c["careers_url" if is_link else "board_note"] = text
            saved.append(f"{c['company']}: {text}")
    print(f"Job boards {'that would be ' if dry else ''}added: {len(boards)}")
    for n in boards: print(f"  + {n}")
    if saved:
        print(f"\nSaved, but not a board this project can read ({len(saved)}):")
        for n in saved: print(f"  ~ {n}")
    if skipped:
        print(f"\nSkipped {len(skipped)}:")
        for n in skipped: print(f"  - {n}")
    if dry:
        print("\nDry run: nothing was changed.")
        return
    shutil.copy(common.CFG / "companies.json", ROOT / "data" / "companies.backup.json")
    common.save("companies.json", data)
    SHEET.unlink()
    todo, _ = pending(data["companies"])
    if todo: write_sheet(todo)
    print(f"\nStill to look up: {len(todo)}. Previous list saved to data/companies.backup.json.")
    if boards: print("Open one job link from each new board to confirm it's the right company, after the next daily run.")

def main():
    if "-h" in sys.argv or "--help" in sys.argv: sys.exit(__doc__)
    if "--apply" in sys.argv: return apply("--dry-run" in sys.argv)
    todo, unsearched = pending(common.load("companies.json")["companies"])
    if todo:
        write_sheet(todo)
        print(f"{len(todo)} companies to look up, listed in {SHEET}")
    else:
        print("No companies to look up.")
    if unsearched:
        print(f"{len(unsearched)} not searched yet. Run: python3 collectors/find_boards.py")

if __name__ == "__main__":
    main()
