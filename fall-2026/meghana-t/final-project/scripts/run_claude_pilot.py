"""
REAL EXECUTION — Claude, via `claude -p` (Claude Code, Northeastern account).

No API key anywhere in this file, and none is read from the environment.
Per the course's final-project rule, every model call goes through the
`claude` CLI headlessly: `claude -p "<prompt>"`. That command uses whatever
account is already logged into Claude Code on the machine it runs on — your
Northeastern Claude Premium seat, not a key. If ANTHROPIC_API_KEY happens to
be set in your shell, `claude -p` would prefer it over your login, so this
script checks for that and refuses to run rather than let it leak in.

Run on your own machine, logged into Claude Code with your Northeastern
account (`claude /login` once, if you haven't):
    python3 scripts/run_claude_pilot.py                 # Claude Code's default model
    python3 scripts/run_claude_pilot.py --model sonnet  # pin a model (recommended)

The model actually requested is written into every log entry. Without
--model, the entry says "claude-code-default-unpinned", because the script
cannot see which model Claude Code chose by default.

Each call is a separate `claude -p` subprocess and counts against your
Northeastern usage limit, so this defaults to just 2 tables. Read the output
before raising that number.
"""
import os
import re
import sys
import json
import argparse
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from prompt_contract import build_prompt
from automated_checks import check_schema_valid, check_cited_figures_exist, check_percentage_tolerance

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE.parent / "data"
REPORTS_DIR = HERE.parent / "reports"
from derive_label import derive_label

KEY_NAME = "ANTHROPIC_" + "API_KEY"


def refuse_if_key_present():
    """Only checks whether the variable EXISTS; its value is never read."""
    if KEY_NAME in os.environ:
        print(f"ERROR: {KEY_NAME} is set in this shell.")
        print("  `claude -p` would use it instead of your Northeastern login, which")
        print("  this project is not allowed to do. Unset it first:")
        print(f"    unset {KEY_NAME}")
        sys.exit(1)


def child_env():
    """Environment for the `claude -p` subprocess, with the key variable
    removed, so a key can never be used even if one appears later."""
    return {k: v for k, v in os.environ.items() if k != KEY_NAME}


def claude_version():
    try:
        out = subprocess.run(["claude", "--version"], capture_output=True, text=True, timeout=20, env=child_env())
        return out.stdout.strip() or None
    except (OSError, subprocess.TimeoutExpired):
        return None


def call_claude(prompt, model=None, timeout_s=90):
    """One real `claude -p` call. Raises on a non-zero exit or on timeout —
    both are reported as a real failure, not silently skipped."""
    cmd = ["claude", "-p", prompt]
    if model:
        cmd += ["--model", model]
    result = subprocess.run(
        cmd, capture_output=True, text=True, timeout=timeout_s, env=child_env()
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"claude -p exited {result.returncode}. stderr: {result.stderr.strip()[:500]}"
        )
    return result.stdout.strip()


def format_run_log_entry(results_log, command, model_label, meta):
    """The recipe's log template (recipes/insight-benchmark.md, section 8),
    filled from this run's own results — nothing typed by hand."""
    ok = [r for r in results_log if "error" not in r and "parse_error" not in r]
    bad = [r for r in results_log if r not in ok]
    lines = [
        "",
        "---",
        "",
        f"## {meta['run_at_utc'][:10]} — claude -p pilot run (written automatically by run_claude_pilot.py)",
        "- **Recipe:** insight-benchmark",
        "- **Input:** data/real_tables.json (table ids: " + ", ".join(r["table_id"] for r in results_log) + ")",
        f"- **Command:** `{command}`",
        f"- **Model:** {model_label} (claude --version: {meta.get('claude_version') or 'unknown'})",
        "- **Output:** reports/claude_pilot_log.json (raw responses, parsed responses and the exact prompt sent)",
        f"- **Worked:** {len(ok)} of {len(results_log)} calls returned a parseable response",
        "- **Did not work:** " + ("; ".join(f"{r['table_id']}: {r.get('error') or r.get('parse_error')}" for r in bad) or "none"),
        "- **Evidence:** " + ("; ".join(
            f"{r['table_id']}: schema={r.get('schema_valid')}, citations={r.get('citations_ok')}, tolerance={r.get('tolerance_ok')}"
            for r in ok) or "none"),
        "- **Human labels still needed:** correct_driver for each response; small_base_caveat on small-base tables",
        "- **Next:** a human reads each raw response and records the 2 judgment labels before any finding is derived",
        "",
    ]
    return "\n".join(lines)


def append_run_log(path, text):
    """Append-only: earlier entries are records and are never rewritten."""
    with open(path, "a", encoding="utf-8") as f:
        f.write(text)


def parse_json_response(raw_text):
    """`claude -p` often wraps JSON in prose or a fenced code block even when
    asked for JSON only — this pulls out the first {...} block rather than
    assuming the whole stdout is clean JSON."""
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("```")[1]
        if cleaned.startswith("json"):
            cleaned = cleaned[4:]
        cleaned = cleaned.strip()
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    candidate = match.group(0) if match else cleaned
    try:
        return json.loads(candidate), None
    except json.JSONDecodeError as e:
        return None, f"could not parse as JSON: {e}. Raw text: {raw_text[:300]}"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Real claude -p pilot run (no API key).")
    ap.add_argument("--model", default=None,
                    help="model to pin, passed to `claude -p --model` (e.g. sonnet, opus). "
                         "Omit to use Claude Code's default, which is then logged as unpinned.")
    args = ap.parse_args()
    refuse_if_key_present()

    MODEL_LABEL = f"claude-code:{args.model}" if args.model else "claude-code-default-unpinned"
    RUN_META = {"run_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "claude_version": claude_version(), "model_requested": args.model}

    with open(DATA_DIR / "real_tables.json") as f:
        all_tables = json.load(f)

    test_tables = all_tables[:2]  # 2 real generations per run, by design
    results_log = []

    print("=" * 60)
    print("REAL EXECUTION — Claude, via `claude -p` (no API key)")
    print("=" * 60)

    for table in test_tables:
        prompt = build_prompt(table)
        print(f"\n{'='*60}\nTable: {table['table_id']} ({table['domain']}, years {table['years_compared']})")
        print(f"True driver: {table['ground_truth']['true_driver']}, true pct: {table['ground_truth']['true_percentage_change']}")
        print(f"{'='*60}")

        print(f"\n--- claude -p (REAL headless call) ---")
        try:
            raw = call_claude(prompt, model=args.model)
            print(f"Raw response:\n{raw}")
            parsed, parse_error = parse_json_response(raw)

            if parse_error:
                print(f"\nPARSE FAILED: {parse_error}")
                results_log.append({"table_id": table["table_id"], "model_name": MODEL_LABEL, **RUN_META,
                                     "prompt": prompt, "raw_response": raw, "parse_error": parse_error})
                continue

            schema_ok, schema_msg = check_schema_valid(parsed)
            cit_ok = tol_ok = None
            print(f"\nSchema check: {schema_ok} ({schema_msg})")
            if schema_ok:
                cit_ok, cit_msg = check_cited_figures_exist(parsed, table)
                tol_ok, tol_msg = check_percentage_tolerance(parsed, table)
                print(f"Citations check: {cit_ok} ({cit_msg})")
                print(f"Tolerance check: {tol_ok} ({tol_msg})")

            print(f"\n*** The 2 hand-labeled judgment calls still need a human to read")
            print(f"    this response and decide — that step is not automated. ***")

            results_log.append({
                "table_id": table["table_id"], "domain": table["domain"], "model_name": MODEL_LABEL, **RUN_META,
                "true_driver": table["ground_truth"]["true_driver"],
                "true_percentage": table["ground_truth"]["true_percentage_change"],
                "prompt": prompt, "raw_response": raw, "parsed_response": parsed,
                "schema_valid": schema_ok, "citations_ok": cit_ok, "tolerance_ok": tol_ok
            })
        except subprocess.TimeoutExpired:
            print("claude -p TIMED OUT after 90s")
            results_log.append({"table_id": table["table_id"], "model_name": MODEL_LABEL, **RUN_META,
                                 "prompt": prompt, "error": "timeout"})
        except (RuntimeError, FileNotFoundError) as e:
            print(f"claude -p CALL FAILED: {e}")
            results_log.append({"table_id": table["table_id"], "model_name": MODEL_LABEL, **RUN_META,
                                 "prompt": prompt, "error": str(e)})

    # Append, never overwrite: earlier real runs are records, not scratch.
    log_path = REPORTS_DIR / "claude_pilot_log.json"
    previous = []
    if log_path.exists():
        try:
            previous = json.loads(log_path.read_text())
        except json.JSONDecodeError:
            print(f"ERROR: {log_path} exists but is not valid JSON; not overwriting it.")
            sys.exit(1)
    with open(log_path, "w") as f:
        json.dump(previous + results_log, f, indent=2)

    command = "python3 scripts/run_claude_pilot.py" + (f" --model {args.model}" if args.model else "")
    append_run_log(HERE.parent / "RUN_LOG.md", format_run_log_entry(results_log, command, MODEL_LABEL, RUN_META))
    print("RUN_LOG.md: entry appended automatically (recipe log template).")

    print(f"\n\n{'='*60}")
    print(f"DONE. {len(results_log)} `claude -p` log entries appended to reports/claude_pilot_log.json (model: {MODEL_LABEL}).")
    print(f"{'='*60}")
