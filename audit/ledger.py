#!/usr/bin/env python3
"""Audit ledger: built from the per-page evidence files, never edited by hand.

  python3 audit/ledger.py check [--final] docs/<page>   gate one page (exit 1 lists the problems)
  python3 audit/ledger.py build                         rewrite audit/ledger.md
  python3 audit/ledger.py slug docs/<page>              print the page's slug

Evidence file: audit/evidence/<slug>.jsonl, one JSON object per line:
  n         example number from extract.py (kind "example"), or any label such as "s3" / "c7"
  kind      "example" | "syntax" | "claim"
  command   the daemon command (examples and syntax lines)
  claim     what was checked, in one sentence (syntax and claim lines)
  verdict   "confirmed" | "fixed" | "flagged" | "norun" | "pending-fixture" | "not-checkable"
  reason    for norun: one of NORUN_REASONS; for not-checkable: one of NOT_CHECKABLE_REASONS
            (free text goes in "note"); for flagged / pending-fixture: why
  evidence  list of: "E000123" (wrapper log id), "help/<cmd>.txt", "facts.md",
            "release-notes/<file>", "web/<file>.md" (a dated record of a
            public web page under audit/truth/web/), "src/<path>:<line>" (VerusCoin source),
            "repo/<path>:<line>" (a file in this wiki repository, e.g. repo/form-api/server.js:40)
  excerpt   trimmed output or the quoted source/help line (max 40 lines)
  pass      "A" | "B"
"""
import glob
import json
import os
import re
import sys

AUDIT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(AUDIT)
sys.path.insert(0, AUDIT)
import extract as extract_mod  # noqa: E402

VERDICTS = ("confirmed", "fixed", "flagged", "norun", "pending-fixture", "not-checkable")
KINDS = ("example", "syntax", "claim")
NORUN_REASONS = ("wildcard-rule", "never-list", "needs-idindex", "needs-other-chain", "mainnet-write",
                 "daemon-startup", "gui-or-mobile", "illustrative", "defi-disabled", "unknown-command")
# not-checkable: the statement is not something the daemon, its source or the release notes can settle.
# The page text is either left as it is (advice, opinion, third-party software) or labelled as approximate.
NOT_CHECKABLE_REASONS = ("advice", "opinion-or-comparison", "external-service", "third-party-software",
                         "labelled-estimate", "illustrative")
EXTRA_PAGES = ("docs/llms.txt", "docs/openapi.yaml", "docs/agent-index.json", "docs/ai-plugin.json")
EVIDENCE_REF = re.compile(r"^(E\d{6}|help/[a-z_0-9]+\.txt|facts\.md|release-notes/[\w.\-]+|web/[\w.\-]+\.md|src/[\w./\-]+:\d+(-\d+)?|repo/[\w./\-]+:\d+(-\d+)?)$")
MAX_EXCERPT_LINES = 40


def slug(page):
    rel = os.path.relpath(os.path.abspath(page), os.path.join(ROOT, "docs"))
    return os.path.splitext(rel)[0].replace(os.sep, "__")


def evidence_path(page):
    return os.path.join(AUDIT, "evidence", slug(page) + ".jsonl")


def load_evidence(path):
    lines = []
    with open(path, encoding="utf-8") as f:
        for i, raw in enumerate(f, 1):
            if raw.strip():
                try:
                    lines.append(json.loads(raw))
                except ValueError as e:
                    raise ValueError(f"line {i}: not valid JSON ({e})")
    return lines


def load_call_log():
    """{id: command} for every wrapper call that reached the daemon. None if there is no log."""
    path = os.path.join(AUDIT, "log", "calls.jsonl")
    if not os.path.exists(path):
        return None
    calls = {}
    with open(path) as f:
        for raw in f:
            e = json.loads(raw)
            if e["exit"] != 3:
                calls[e["id"]] = e["argv"][0]
    return calls


def problems(examples, lines, final=False, calls=None, truth_dir=None):
    """Pure check. examples: extract.py output. lines: evidence objects. Returns a list of strings."""
    out = []
    by_n = {}
    for i, ln in enumerate(lines, 1):
        tag = f"evidence line {i} (n={ln.get('n')!r})"
        if ln.get("kind") not in KINDS:
            out.append(f"{tag}: kind must be one of {KINDS}")
        verdict = ln.get("verdict")
        if verdict not in VERDICTS:
            out.append(f"{tag}: verdict must be one of {VERDICTS}")
            continue
        refs = ln.get("evidence") or []
        if not isinstance(refs, list):
            out.append(f"{tag}: evidence must be a list")
            refs = []
        for ref in refs:
            if not isinstance(ref, str) or not EVIDENCE_REF.match(ref):
                out.append(f"{tag}: evidence reference {ref!r} is not a recognised form")
            elif ref.startswith("E") and calls is not None and ref not in calls:
                out.append(f"{tag}: {ref} is not a daemon call in audit/log/calls.jsonl")
            elif truth_dir and ref.startswith(("help/", "release-notes/", "web/", "facts.md")) \
                    and not os.path.exists(os.path.join(truth_dir, ref)):
                out.append(f"{tag}: {ref} does not exist under audit/truth/")
        if verdict in ("confirmed", "fixed") and not refs:
            out.append(f"{tag}: a {verdict} verdict needs at least one evidence reference")
        if verdict == "norun" and ln.get("reason") not in NORUN_REASONS:
            out.append(f"{tag}: norun reason must be one of {NORUN_REASONS}")
        if verdict == "not-checkable" and ln.get("reason") not in NOT_CHECKABLE_REASONS:
            out.append(f"{tag}: not-checkable reason must be one of {NOT_CHECKABLE_REASONS}")
        if verdict in ("flagged", "pending-fixture") and not (ln.get("reason") or "").strip():
            out.append(f"{tag}: a {verdict} verdict needs a reason")
        if ln.get("kind") in ("syntax", "claim") and not (ln.get("claim") or "").strip():
            out.append(f"{tag}: syntax and claim lines need a \"claim\" sentence")
        if len((ln.get("excerpt") or "").split("\n")) > MAX_EXCERPT_LINES:
            out.append(f"{tag}: excerpt is longer than {MAX_EXCERPT_LINES} lines")
        if final and verdict == "pending-fixture":
            out.append(f"{tag}: still pending-fixture")
        if ln.get("kind") == "example":
            if ln.get("n") in by_n:
                out.append(f"{tag}: example n={ln.get('n')} appears twice")
            by_n[ln.get("n")] = ln
            if verdict in ("confirmed", "fixed") and calls is not None and ln.get("command") != "verusd":
                ran = [calls[r] for r in refs if r in calls]
                if ln.get("command") not in ran:
                    out.append(f"{tag}: no cited wrapper call ran {ln.get('command')!r}; "
                               "a confirmed example must cite the call that ran it")
    for ex in examples:
        ln = by_n.get(ex["n"])
        if ln is None:
            out.append(f"example {ex['n']} (line {ex['line']}, {ex['command']}): no evidence line")
        elif ln.get("command") != ex["command"]:
            out.append(f"example {ex['n']} (line {ex['line']}): page has {ex['command']!r} but the evidence line "
                       f"says {ln.get('command')!r}; re-run extract.py after editing the page")
    extra = set(by_n) - {ex["n"] for ex in examples}
    for n in sorted(extra, key=str):
        out.append(f"evidence for example n={n!r}, but the page has no such example")
    return out


def check_page(page, final=False):
    path = evidence_path(page)
    if not os.path.exists(path):
        return [f"no evidence file: {os.path.relpath(path, ROOT)}"]
    try:
        lines = load_evidence(path)
    except ValueError as e:
        return [str(e)]
    return problems(extract_mod.extract_file(page), lines, final, load_call_log(), os.path.join(AUDIT, "truth"))


def all_pages():
    pages = sorted(glob.glob(os.path.join(ROOT, "docs", "**", "*.md"), recursive=True))
    pages += [os.path.join(ROOT, p) for p in EXTRA_PAGES if os.path.exists(os.path.join(ROOT, p))]
    return [os.path.relpath(p, ROOT) for p in pages]


def build():
    reviewed_file = os.path.join(AUDIT, "reviewed.txt")
    reviewed = set(open(reviewed_file).read().split()) if os.path.exists(reviewed_file) else set()
    rows, detail, totals = [], [], dict.fromkeys(VERDICTS, 0)
    status_count = {}
    for page in all_pages():
        path = evidence_path(page)
        counts = dict.fromkeys(VERDICTS, 0)
        if not os.path.exists(path):
            status = "todo"
        else:
            try:
                lines = load_evidence(path)
            except ValueError:
                lines = []
            for ln in lines:
                if ln.get("verdict") in counts:
                    counts[ln["verdict"]] += 1
                    totals[ln["verdict"]] += 1
                if ln.get("verdict") in ("fixed", "flagged", "not-checkable"):
                    what = ln.get("claim") or ln.get("command") or ""
                    note = ln.get("reason") or ""
                    if ln["verdict"] == "not-checkable" and ln.get("note"):
                        note += ": " + ln["note"]
                    detail.append((ln["verdict"], page, str(ln.get("n")), what, note,
                                   ", ".join(ln.get("evidence") or [])))
            if check_page(page, final=False):
                status = "incomplete"
            elif counts["pending-fixture"]:
                status = "pass A done"
            else:
                status = "audited"
            if status == "audited" and slug(page) in reviewed:
                status = "reviewed"
        status_count[status] = status_count.get(status, 0) + 1
        rows.append(f"| `{page}` | {status} | " + " | ".join(str(counts[v]) for v in VERDICTS) + " |")

    def cell(s):
        return s.replace("|", "\\|").replace("\n", " ")

    md = ["# Wiki v1.3 audit ledger", "",
          "Generated by `python3 audit/ledger.py build` from `audit/evidence/*.jsonl`. Do not edit.", "",
          "Pages: " + ", ".join(f"{n} {s}" for s, n in sorted(status_count.items())) + ".  ",
          "Findings: " + ", ".join(f"{totals[v]} {v}" for v in VERDICTS) + ".", "",
          "| Page | Status | " + " | ".join(VERDICTS) + " |", "|---|---|" + "---|" * len(VERDICTS), *rows, ""]
    for verdict, title in (("fixed", "Fixed"), ("flagged", "Flagged (could not be settled; page left unchanged)"),
                           ("not-checkable", "Not checkable by this audit (advice, opinion, outside services, "
                                             "third-party software, labelled estimates)")):
        md += [f"## {title}", "", "| Page | Item | What | Note | Evidence |", "|---|---|---|---|---|"]
        md += [f"| `{p}` | {n} | {cell(w)} | {cell(r)} | {cell(e)} |" for v, p, n, w, r, e in detail if v == verdict]
        md.append("")
    with open(os.path.join(AUDIT, "ledger.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print("pages:", status_count, "findings:", totals)
    print("defi re-test items:", build_defi_retest())


DEFI_MARKER = "<!-- Everything below this line is generated by `python3 audit/ledger.py build`. Do not edit below. -->"


DEFI_ARGS = re.compile(r"convertto|exportto|mintnew|\bburn|preconvert|bridgeid|feecurrency", re.I)


def needs_defi_retest(ln, raw=""):
    """An evidence line that could not be settled live because DeFi is disabled on the chain.
    raw is the example's command text, for example lines."""
    if ln.get("retest") == "defi" or ln.get("reason") == "defi-disabled":
        return True
    if ln.get("verdict") not in ("flagged", "pending-fixture", "norun"):
        return False
    if ln.get("kind") == "example" and (ln.get("command") == "definecurrency" or DEFI_ARGS.search(raw)):
        return True
    return re.search(r"defi[- ](is )?(disabled|off|paused)", (ln.get("reason") or "").lower()) is not None


def build_defi_retest():
    """Rewrite the generated half of audit/defi-retest.md; the hand-written half above the marker is kept."""
    path = os.path.join(AUDIT, "defi-retest.md")
    head = open(path, encoding="utf-8").read().split(DEFI_MARKER)[0].rstrip() if os.path.exists(path) else "# To re-test when DeFi is re-enabled"

    def cell(s):
        return " ".join(str(s).split()).replace("|", "\\|")

    out, total = [head, "", DEFI_MARKER, ""], 0
    for page in all_pages():
        ev = evidence_path(page)
        if not os.path.exists(ev):
            continue
        raw = {e["n"]: e for e in extract_mod.extract_file(page)}
        try:
            lines = [ln for ln in load_evidence(ev)
                     if needs_defi_retest(ln, raw.get(ln.get("n"), {}).get("raw", "") if ln.get("kind") == "example" else "")]
        except ValueError:
            continue
        if not lines:
            continue
        out += [f"### `{page}` ({len(lines)})", "", "| Item | Page line | Command | What to run or check | Verified meanwhile against |", "|---|---|---|---|---|"]
        for ln in lines:
            ex = raw.get(ln.get("n")) if ln.get("kind") == "example" else None
            what = ex["raw"] if ex else (ln.get("claim") or ln.get("reason") or "")
            what = cell(what)
            what = "`" + what[:237] + ("…`" if len(what) > 237 else "`") if ex else what[:300]
            out.append(f"| {ln.get('n')} | {ex['line'] if ex else ''} | {ln.get('command') or ''} | {what} | {cell(', '.join(ln.get('evidence') or []))} |")
            total += 1
        out.append("")
    out.insert(4, f"**{total} items across the audited pages, as of the last ledger build.**")
    out.insert(5, "")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    return total


def main(argv):
    if argv[:1] == ["build"]:
        build()
        return 0
    if argv[:1] == ["slug"] and len(argv) == 2:
        print(slug(argv[1]))
        return 0
    if argv[:1] == ["check"]:
        final = "--final" in argv
        pages = [a for a in argv[1:] if a != "--final"]
        bad = 0
        for page in pages:
            found = check_page(page, final)
            for p in found:
                print(f"{page}: {p}")
            bad += bool(found)
            if not found:
                print(f"{page}: ok")
        return 1 if bad or not pages else 0
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
