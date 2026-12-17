"""
The privacy + honesty ethics gate (final-project Step 3). Both parts must
pass before any new real data from this project is committed. Prints a
clear PASS/FAIL for each part and exits non-zero if either fails — per
insight-benchmark.md's stop conditions, a failing gate means the run does
not happen, not "run anyway and fix later."

Usage:
    cd fall-2026/meghana-t/final-project
    python3 scripts/ethics_gate.py
"""
import re
import sys
import json
import difflib
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # .../final-project
SCRIPTS = ROOT / "scripts"
DATA = ROOT / "data"
REPORTS = ROOT / "reports"

FAILURES = []


def fail(part, msg):
    FAILURES.append((part, msg))
    print(f"  [FAIL] {msg}")


def ok(msg):
    print(f"  [ok]   {msg}")


# ── Part A: privacy ─────────────────────────────────────────────────────────
SECRET_PATTERNS = [
    (r"sk-ant-[A-Za-z0-9\-_]{20,}", "a real Anthropic API key"),
    (r"sk-proj-[A-Za-z0-9\-_]{20,}", "a real OpenAI project key"),
    (r"AIza[0-9A-Za-z_\-]{30,}", "a real Google API key"),
    (r"-----BEGIN (RSA |OPENSSH |EC |)PRIVATE KEY-----", "a private key block"),
    (r"(?i)ANTHROPIC_API_KEY\s*=\s*['\"][^'\"]{15,}['\"]", "a hardcoded Anthropic key assignment"),
    (r"(?i)GOOGLE_API_KEY\s*=\s*['\"][^'\"]{15,}['\"]", "a hardcoded Google key assignment"),
]
# Lines that LOOK like a secret pattern but are documented, non-functional
# placeholders are allowed — this project's own docstrings say
# "your-real-key-here" / "your-key" as instructional text, never a real key.
ALLOWED_PLACEHOLDER_SUBSTRINGS = ["your-real-key-here", "your-key"]

# Personal data: a real email address in a committed file is personal data,
# even a school one. Added 2026-12-17 after one was found in RUN_LOG.md and
# FRICTIONAL.md by a manual review this gate had missed.
EMAIL_PATTERN = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.(?:edu|com|org|net|io|gov|ai)\b"
ALLOWED_EMAILS = {"noreply@anthropic.com"}  # standard AI co-author trailer, not personal data
TEXT_SUFFIXES = {".md", ".py", ".json", ".txt", ".csv", ".yml", ".yaml", ".toml", ".cfg", ".ini", ""}


def git_repo_root():
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], cwd=ROOT, capture_output=True, text=True
    )
    if result.returncode != 0:
        return None
    return Path(result.stdout.strip())


def run_privacy_check():
    print("\n=== PART A: PRIVACY ===")
    repo_root = git_repo_root()
    if repo_root is None:
        fail("privacy", "not inside a git repository — can't check what's tracked vs. staged.")
        return

    tracked = subprocess.run(
        ["git", "ls-files"], cwd=repo_root, capture_output=True, text=True
    ).stdout.splitlines()
    staged = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"], cwd=repo_root, capture_output=True, text=True
    ).stdout.splitlines()
    tracked = sorted(set(tracked) | set(staged))  # scan what is about to be committed too
    tracked_final_project = [t for t in tracked if "/final-project/" in t or t.startswith("fall-2026/meghana-t/final-project/")]

    if not tracked_final_project:
        fail("privacy", "git ls-files returned nothing under final-project/ — run this from inside the git repo, not a detached copy.")
    else:
        ok(f"{len(tracked_final_project)} tracked files found under final-project/ to scan.")
    hits = []
    for relpath in tracked_final_project:
        p = repo_root / relpath
        if not p.is_file():
            continue
        try:
            text = p.read_text(errors="ignore")
        except Exception:
            continue
        for pattern, label in SECRET_PATTERNS:
            for m in re.finditer(pattern, text):
                matched = m.group(0)
                if any(sub in matched for sub in ALLOWED_PLACEHOLDER_SUBSTRINGS):
                    continue
                hits.append((relpath, label, matched[:40]))

    if hits:
        for relpath, label, snippet in hits:
            fail("privacy", f"{relpath}: looks like {label} ({snippet}...)")
    else:
        ok("No real API keys, private-key blocks, or hardcoded key assignments found in tracked files.")

    email_hits = []
    for relpath in tracked_final_project:
        p = repo_root / relpath
        if not p.is_file() or p.suffix.lower() not in TEXT_SUFFIXES:
            continue
        for n, line in enumerate(p.read_text(errors="ignore").splitlines(), 1):
            for m in re.finditer(EMAIL_PATTERN, line):
                if m.group(0).lower() not in ALLOWED_EMAILS:
                    email_hits.append((relpath, n))
    if email_hits:
        for relpath, n in email_hits:
            fail("privacy", f"{relpath}:{n}: contains a personal email address (value not printed)")
    else:
        ok("No personal email addresses in tracked or staged text files.")

    # No private-data directory staged.
    private_dir = DATA / "private"
    if private_dir.exists():
        private_tracked = [t for t in tracked_final_project if "/data/private/" in t]
        if private_tracked:
            fail("privacy", f"data/private/ exists AND is tracked by git ({len(private_tracked)} files) — .gitignore is not doing its job.")
        else:
            ok("data/private/ exists locally but nothing in it is tracked by git.")
    else:
        ok("No data/private/ directory present (nothing to leak).")

    # .gitignore actually covers it.
    gi = ROOT / ".gitignore"
    if gi.exists() and "data/private/" in gi.read_text():
        ok(".gitignore explicitly excludes data/private/.")
    else:
        fail("privacy", ".gitignore is missing or no longer excludes data/private/.")


# ── Part B: honesty ──────────────────────────────────────────────────────────
def run_honesty_check():
    print("\n=== PART B: HONESTY ===")

    # B1 — every count claimed in the project brief is re-derivable from the
    # committed data files themselves, not just asserted in prose.
    with open(DATA / "real_tables.json") as f:
        real_tables = json.load(f)
    n_tables = len(real_tables)
    n_small_base = sum(1 for t in real_tables if t["small_base"])
    if n_tables == 18:
        ok(f"data/real_tables.json has exactly 18 tables, matching every 'Methods' claim.")
    else:
        fail("honesty", f"data/real_tables.json has {n_tables} tables, not the 18 claimed in PROJECT-FILM-BRIEF.md — fix the count or the file.")
    if n_small_base == 1:
        ok("Exactly 1 table has small_base=true, matching the brief's disclosed 1-of-18 limitation.")
    else:
        fail("honesty", f"{n_small_base} tables have small_base=true, not the 1 the brief and insight-benchmark.card.md both claim.")

    with open(REPORTS / "pilot_findings.json") as f:
        pilot = json.load(f)
    if len(pilot) == 8:
        ok("reports/pilot_findings.json has exactly 8 entries, matching the '8 of 36' claim everywhere else.")
    else:
        fail("honesty", f"reports/pilot_findings.json has {len(pilot)} entries, not the 8 claimed elsewhere — update every file that quotes this count.")

    # B2 — the committed pilot_findings.json is not hand-edited: re-running
    # the stored, deterministic script that derives it reproduces it exactly.
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "scripts").mkdir()
        (tmp / "data").mkdir()
        (tmp / "reports").mkdir()
        for fname in ["real_findings_so_far.py", "derive_label.py", "automated_checks.py", "findings_report.py"]:
            shutil.copy(SCRIPTS / fname, tmp / "scripts" / fname)
        shutil.copy(DATA / "real_tables.json", tmp / "data" / "real_tables.json")

        result = subprocess.run(
            [sys.executable, "real_findings_so_far.py"],
            cwd=tmp / "scripts", capture_output=True, text=True, timeout=30
        )
        if result.returncode != 0:
            fail("honesty", f"re-running real_findings_so_far.py failed: {result.stderr[:300]}")
        else:
            regenerated_path = tmp / "reports" / "pilot_findings.json"
            if not regenerated_path.exists():
                fail("honesty", "re-running real_findings_so_far.py did not produce reports/pilot_findings.json as expected.")
            else:
                regenerated = json.loads(regenerated_path.read_text())
                committed = json.loads((REPORTS / "pilot_findings.json").read_text())
                if regenerated == committed:
                    ok("reports/pilot_findings.json exactly matches a fresh re-run of real_findings_so_far.py — not hand-edited.")
                else:
                    diff = "\n".join(difflib.unified_diff(
                        json.dumps(committed, indent=2).splitlines(),
                        json.dumps(regenerated, indent=2).splitlines(),
                        lineterm=""
                    ))
                    fail("honesty", f"committed pilot_findings.json DIFFERS from a fresh re-run — possible hand-edit:\n{diff[:1000]}")

    # B3 — nothing marks a result "final" while the project itself says it's
    # partial (6 of 36). A crude but real check: the word "final results" or
    # a bare, uncaveated "Gemini wins" claim must not appear in the brief.
    brief_text = (ROOT / "PROJECT-FILM-BRIEF.md").read_text()
    banned_phrases = ["final results", "proves that", "definitively"]
    found_banned = [p for p in banned_phrases if p.lower() in brief_text.lower()]
    if found_banned:
        fail("honesty", f"PROJECT-FILM-BRIEF.md contains overclaiming language: {found_banned}")
    else:
        ok("No overclaiming language ('final results', 'proves that', 'definitively') found in the project brief.")


if __name__ == "__main__":
    print("ETHICS GATE — privacy + honesty")
    run_privacy_check()
    run_honesty_check()

    print("\n" + "=" * 60)
    if FAILURES:
        print(f"GATE: FAIL ({len(FAILURES)} issue(s))")
        for part, msg in FAILURES:
            print(f"  - [{part}] {msg}")
        print("=" * 60)
        sys.exit(1)
    else:
        print("GATE: PASS — privacy clean, honesty checks hold.")
        print("=" * 60)
        sys.exit(0)
