#!/usr/bin/env python3
"""List the command examples in a wiki page.

  python3 audit/extract.py docs/<page>

Prints a JSON list of {"n", "line", "kind", "command", "raw"}:
  kind "cli"    - a `verus` / `./verus` line in a fenced block (client options stripped)
  kind "rpc"    - a JSON-RPC body with a "method" key (curl or bare JSON)
  kind "daemon" - a `verusd` start-up line (command is "verusd")
Backslash continuations and quotes left open across lines are joined into one example.
Files with no fenced blocks (llms.txt, yaml) are scanned line by line.
"""
import json
import re
import shlex
import sys

CLI = re.compile(r"^\s*(?:\$\s+)?(?:\./|\.\\)?(verusd?)(?:\.exe)?(?=\s|$)")
CURL = re.compile(r"^\s*(?:\$\s+)?curl\s")
METHOD = re.compile(r'"method"\s*:\s*"([A-Za-z_0-9]+)"')
FENCE = re.compile(r"^\s*(```|~~~)")


def _open_quote(text):
    """True if text ends inside an unclosed single or double quote (shell rules, roughly)."""
    quote = None
    i = 0
    while i < len(text):
        c = text[i]
        if quote is None:
            if c in "'\"":
                quote = c
            elif c == "\\":
                i += 1
        elif c == quote:
            quote = None
        elif c == "\\" and quote == '"':
            i += 1
        i += 1
    return quote is not None


def _command_of(joined):
    try:
        tokens = shlex.split(joined, comments=False, posix=True)
    except ValueError:
        tokens = joined.split()
    if tokens and tokens[0] == "$":
        tokens = tokens[1:]
    for tok in tokens[1:]:
        if not tok.startswith("-"):
            return tok
    return ""


def _examples_in(lines, start):
    """lines: the lines of one code block (or a whole unfenced file). start: 1-based line of lines[0]."""
    out = []
    i = 0
    while i < len(lines):
        line = lines[i]
        m = CLI.match(line)
        is_curl = bool(CURL.match(line))
        if not (m or is_curl):
            if not line.lstrip().startswith(("#", "//")):
                for mm in METHOD.finditer(line):
                    out.append({"line": start + i, "kind": "rpc", "command": mm.group(1), "raw": line.strip()})
            i += 1
            continue
        first = i
        joined = line.rstrip()
        while i + 1 < len(lines) and (joined.endswith("\\") or _open_quote(joined)):
            i += 1
            if joined.endswith("\\"):
                joined = joined[:-1].rstrip() + " " + lines[i].strip()
            else:
                joined = joined + "\n" + lines[i].rstrip()
        i += 1
        if is_curl:
            mm = METHOD.search(joined)
            if mm:
                out.append({"line": start + first, "kind": "rpc", "command": mm.group(1), "raw": joined.strip()})
        elif m.group(1) == "verusd":
            out.append({"line": start + first, "kind": "daemon", "command": "verusd", "raw": joined.strip()})
        else:
            out.append({"line": start + first, "kind": "cli", "command": _command_of(joined.strip()),
                        "raw": joined.strip()})
    return out


def extract(text):
    lines = text.split("\n")
    found, block, block_start, fenced = [], None, 0, False
    for idx, line in enumerate(lines):
        if FENCE.match(line):
            fenced = True
            if block is None:
                block, block_start = [], idx + 2
            else:
                found.extend(_examples_in(block, block_start))
                block = None
        elif block is not None:
            block.append(line)
    if block:  # unterminated fence
        found.extend(_examples_in(block, block_start))
    if not fenced:
        found = _examples_in(lines, 1)
    for n, ex in enumerate(found, 1):
        ex["n"] = n
    return [{"n": e["n"], "line": e["line"], "kind": e["kind"], "command": e["command"], "raw": e["raw"]}
            for e in found]


def extract_file(path):
    with open(path, encoding="utf-8") as f:
        return extract(f.read())


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    json.dump(extract_file(sys.argv[1]), sys.stdout, indent=1)
    print()
