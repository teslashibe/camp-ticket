#!/usr/bin/env python3
"""Render the reviewed ticket for a headless Claude Code session."""
import argparse
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sections(text, level):
    """Split on headings at this level, leaving fenced code inside its section."""
    found = {}
    name = None
    fence = ""
    prefix = "#" * level + " "
    for line in text.splitlines():
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if marker:
            delimiter = marker[1]
            if not fence:
                fence = delimiter
            elif delimiter.startswith(fence) and line.strip() == delimiter:
                fence = ""
        elif not fence and line.startswith(prefix):
            name = line[len(prefix):].strip()
            require(name not in found, f"duplicate heading: {name}")
            found[name] = []
            continue
        if name is not None:
            found[name].append(line)
    return {key: "\n".join(lines).strip() for key, lines in found.items()}


def table(block):
    lines = [line.strip() for line in block.splitlines() if line.strip().startswith("|")]
    require(len(lines) >= 2, "expected a Markdown table")
    return [[cell.strip().replace(r"\|", "|") for cell in re.split(r"(?<!\\)\|", line[1:-1])]
            for line in lines[2:]]


def tree_paths(code):
    paths, stack = [], []
    for line in code.splitlines():
        if not line.strip():
            continue
        match = re.match(r"^((?:│   |    )*)([├└]── )?(.+?)\s*(?:\s+\((new|changed)\b.*)?$", line)
        if not match:
            continue
        indent, branch, name, mark = match.groups()
        depth = len(indent) // 4 + bool(branch)
        if depth == 0:
            stack = [name.rstrip("/").partition("/")[2]]
        else:
            stack = stack[:depth] + [name.rstrip("/")]
            if mark:
                paths.append("/".join(part for part in stack if part) + ("/" if name.endswith("/") else ""))
    return paths


def render(ticket):
    text = ticket.read_text(encoding="utf-8")
    blocks = sections(text, 2)
    template = Path(__file__).resolve().parents[1] / "template.md"
    schema = sections(template.read_text(encoding="utf-8"), 2)
    require(list(blocks) == list(schema), "use the eight ticket headings in template order")
    summary = blocks["Summary and proposed settings"]
    rows = table(summary)
    required = [r[0] for r in table(schema["Summary and proposed settings"])]
    require(all(len(r) == 3 for r in rows), "expected Setting, Proposed and Reason cells")
    keys = [r[0] for r in rows]
    require([key for key in keys if key in required] == required and len(keys) == len(set(keys)),
            "use the settings rows in template order")
    settings = {key: value.strip("`") for key, value, _ in rows}
    confirm = re.search(r"^Settings confirmed by (.+?) on (\d{4}-\d{2}-\d{2})\s*$", summary, re.M)
    require(confirm, "settings have not been confirmed")
    root = settings["Root name"]
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", root), "invalid Root name")
    require(settings["Owner"], "missing Owner")
    items = sections(blocks["Decomposed tickets"], 3)
    first = next(iter(items), "")
    require(first.startswith("Epic: "), "expected ### Epic: <title>")
    epic = re.fullmatch(r"Epic: (.+?)(?: \(([\w.-]+/[\w.-]+)#(\d+)\))?", first)
    require(epic, "invalid epic heading")
    title, repo, epic_num = epic.groups()
    issues = {}
    for heading, body in list(items.items())[1:]:
        match = re.fullmatch(r"(\d+)\. (.+?)(?: \(#(\d+)\))?", heading)
        require(match, f"invalid issue heading: {heading}")
        ordinal, issue_title, number = match.groups()
        require(bool(number) == bool(epic_num), "use either all local or all filed issue numbers")
        key = number or ordinal
        require(key not in issues, f"duplicate issue #{key}")
        parts = sections(body, 4)
        require(list(parts) == ["Goal", "User stories", "Acceptance criteria", "File tree and naming", "Tech spec"],
                f"issue #{key} needs its five subsections in template order")
        tree = re.search(r"^```[^\n]*\n(.*?)^```[ \t]*$", parts["File tree and naming"], re.M | re.S)
        issues[key] = (issue_title, tree_paths(tree[1]) if tree else [])
    owned, others, files, seen = [], [], [], set()
    for row in table(blocks["Ship order"]):
        require(len(row) == 5, "invalid Ship order row")
        number = re.search(r"#(\d+)\b", row[1])
        owner = re.search(r"\bby\s+(.+?)\s*$", row[4])
        require(number and number[1] in issues and owner, f"invalid ship order: {row[1]} / {row[4]}")
        key = number[1]
        require(key not in seen, f"duplicate ship order row for #{key}")
        seen.add(key)
        issue_title, paths = issues[key]
        who = owner[1].strip("`")
        if who == root:
            owned.append((key, issue_title))
            files.extend(paths)
        else:
            others.append(f"#{key} ({issue_title}) belongs to {who}.")
    require(seen == set(issues), "every issue needs a Ship order row")
    require(owned and files, f"no owned issues or marked file paths for {root}")
    decisions = []
    for row in table(blocks["Decisions"]):
        require(len(row) == 4 and re.fullmatch(r"D\d+", row[0]) and row[2], "invalid decision row")
        decisions.append(f"- {row[0]}: {row[1]} {row[2]}")
    reference = f"{repo}#{epic_num}" if repo else str(ticket)
    stage = settings["Delivery stage"]
    labels = ", ".join("#" + n for n, _ in owned)
    lines = [f"Owner: {settings['Owner']}", f"Ticket: {reference}"]
    if settings["Reviewer"].lower() not in ("", "none"):
        lines.append(f"Reviewer: {settings['Reviewer']}")
    lines.extend(["", f"Owner approved ({confirm[1]}, {confirm[2]}): one atomic job. {title}, issues {labels}.", "",
                  f"Before planning, read the ticket at {str(ticket)!r}. It holds the goal, user stories, acceptance criteria, file tree and tech spec."])
    if repo:
        lines.append(f"Read the epic and each issue with `gh issue view <n> --repo {repo}`.")
    lines.extend(others)
    order = "Order, one PR each" if re.search(r"\b(PR|pull request|merged)\b", stage, re.I) else "Order"
    lines.extend(["", f"## {order}, {stage}"])
    lines.extend(f"{i}. #{n}: {t}." for i, (n, t) in enumerate(owned, 1))
    lines.extend(["", "## Files you own"])
    lines.extend(f"- `{path}`" for path in dict.fromkeys(files))
    lines.append("Keep edits within the owned files.")
    if decisions:
        lines.extend(["", "## Decisions to hold to", *decisions])
    lines.extend(["", "## Rules", "- Follow the ticket's scope and delivery stage. Report a blocked check with the evidence still needed."])
    if repo:
        lines.append(f'- Start each PR body with "Part of #<issue>, part of #{epic_num}". Use "Closes #<issue>" only when merging meets every acceptance criterion.')
    lines.extend(["", "## Done when", f"- Reach the approved delivery stage ({stage}) and verify each owned issue's acceptance criteria.",
                  "- Report the evidence for each check and any remaining work."])
    return settings, "\n".join(lines) + "\n"


def command(settings):
    require(settings["Harness"].lower() == "claude", "the headless launcher requires Harness = claude")
    toggle = settings["Ultracode"].lower()
    require(toggle in ("on", "off"), "Ultracode must be on or off")
    require(settings["Model"] and settings["Effort"] in ("low", "medium", "high", "xhigh", "max"),
            "set Model to a CLI alias or ID and Effort to a supported level")
    argv = ["claude", "-p", "--permission-mode", "dontAsk", "--model", settings["Model"],
            "--effort", settings["Effort"], "--settings", json.dumps({"ultracode": toggle == "on"}),
            "--strict-mcp-config"]
    if settings["MCP servers"].lower() != "none":
        config = Path(settings["MCP servers"]).expanduser()
        require(config.is_file(), "MCP servers must be None or a local MCP config path")
        argv.extend(["--mcp-config", str(config)])
    rules = settings["Allowed tools"]
    require(re.search(r"(?:^|,)\s*Read(?:\([^)]*\))?\s*(?:,|$)", rules), "include Read in Allowed tools so the worker can open the ticket")
    # Claude accepts a comma-separated rules argument and keeps spaces inside Bash(...) intact.
    argv.extend(["--allowedTools", rules])
    if settings.get("Budget USD"):
        argv.extend(["--max-budget-usd", settings["Budget USD"]])
    return argv


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ticket", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--command", action="store_true", help="print the Claude command without launching")
    mode.add_argument("--run", action="store_true", help="send the generated prompt to Claude")
    args = parser.parse_args()
    try:
        settings, prompt = render(args.ticket)
        argv = command(settings)
        if args.command:
            print(shlex.join(argv))
        elif args.run:
            return subprocess.run(argv, input=prompt.encode("utf-8")).returncode
        else:
            sys.stdout.write(prompt)
    except (ValueError, OSError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
