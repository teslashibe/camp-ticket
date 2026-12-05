---
name: headless-job
description: Scope engineering work as a Markdown ticket with proposed Claude settings, a decomposed epic, decisions, and ship order. Use to draft or review a ticket, file its issues on request, or launch the approved job with headless Claude Code.
---

# Headless job

## Draft the ticket

Inspect the target checkout and the user's request. Check the relevant paths, behavior, existing issues, and acceptance commands. State which evidence you could verify. Use [template.md](template.md) for every ticket, including a one-issue fix. Save it uncommitted at `docs/tickets/YYYY-MM-DD-<slug>.md` unless the user specifies a location.

Keep the eight section headings in the template's order. Fill the settings table with all sixteen rows in order and a reason for every proposal. Replace the placeholders and omit the settings confirmation line until the engineer confirms. The first line below the title records the scope, date, and status. Headings and short intro lines have no trailing period.

- **Summary and proposed settings** describes what ships and for whom. Show the same settings table in chat for review.
- **Why** describes the specific incident, gap, or need. **What exists** names relevant files, interfaces, owners, and access. **Goal** states the observable end result.
- **Decomposed tickets** starts with one epic and its done condition. Give each shippable slice its own numbered issue with the five subsections in the template. Mark paths in each file tree as `(new)` or `(changed)`. Name any files owned elsewhere.
- **Ship order** lists every issue once in dependency order. Identify parallel work and the delivery method. End each Ships via cell with `by <root name>` for this job or `by <other owner>` for someone else's work. Before filing, use the local issue ordinals in this table. After filing, use the real issue numbers.
- **Decisions** gives each question a D-number, a suggested answer, and the reason. Distinguish a proposed answer from a decision the engineer has made. Update the Suggestion cell to the engineer's choice when resolved. If there are no decisions, keep the table header and say so below it.
- **Out of scope** names the boundaries the worker must respect.

## Propose Claude settings

Use a descriptive root name ending in the date. Identify the owner, reviewer, repositories and actual checkout. Specify whether delivery ends at local changes, a PR, merge, or live verification. Name who owns any host-level work. Board may name the team's tracker or be None.

Use the local Claude Code runner, harness `claude`, the current authenticated profile, and fallback None for a single-account install. If a team uses multiple accounts, record the chosen profile and standby account, then select and verify the profile through its own tooling before launch. Switching accounts is a separate operator step.

| Work | Model | Effort | Ultracode |
|---|---|---|---|
| Bounded fix with clear acceptance checks | opus | medium | off |
| Multi-slice feature, migration, or cross-repo contract | opus | high | on |
| Mechanical change such as a rename or docs sync | sonnet | medium | off |

Use an available Claude model alias or ID and a supported effort level. Explain the choice. When Ultracode is on, check that the installed CLI and model support it and include the Workflow tool if the user approves it. Claude Code 2.1.284 or later can set Ultracode and effort independently. [Claude Code model settings](https://code.claude.com/docs/en/model-config#adjust-effort-level)

List the allowed tools as comma-separated Claude permission rules, such as `Read,Glob,Grep,Edit,Write,Bash(npm test)`. Include Read so the worker can open the ticket. Use None for MCP servers by default. If the job needs MCP, enter the path to a local Claude MCP config containing only the approved servers and name those servers in the Reason cell. Keep credentials outside the ticket. Record a user-specified budget in an optional Budget USD row.

## Confirm, review, and file

1. Show the proposed settings and the decision questions. Record the answers. Once settings are confirmed, add `Settings confirmed by <name> on YYYY-MM-DD` below the table.
2. Give the engineer the file to edit. Reread it after review and preserve their changes. Record what changed and when under the title. If an edit changes a confirmed setting, get confirmation of the new value.
3. File on request. With GitHub, inspect existing issues first, write each body to a file, and use `gh issue create/edit --body-file`. The epic carries the shared sections and a child checklist. Each child starts with `Part of #<epic>` and carries its five subsections. Link native sub-issues, read back the links, and update the checklist and ship order. Use `### Epic: <title> (<owner>/<repo>#<n>)` and `### <i>. <title> (#<n>)` for filed headings. A local job keeps its draft headings and uses the ticket itself as the source.

## Launch

From the confirmed checkout, generate the prompt and inspect the exact command separately. Resolve the helper path from the installed skill directory.

```sh
python3 "$skill_dir/scripts/make_launch_prompt.py" "$ticket"
python3 "$skill_dir/scripts/make_launch_prompt.py" "$ticket" --command
```

Show the exact prompt and launch settings to the engineer. Honor prior explicit approvals. Scope review, issue filing, and launch are separate actions. After prompt approval, reread the ticket and regenerate if it changed. Show any changed prompt or settings before launching.

```sh
"$skill_dir/scripts/run-job" "$ticket"
```

The worker runs in the current checkout with the generated prompt on stdin. Wait for it, inspect its changes, and report which acceptance checks passed, failed, or need another person's access. For filed work, link PRs and evidence to their issues. Close an issue once every criterion is met and issue closure is within the approved delivery stage.
