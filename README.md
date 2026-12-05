# Headless job

Turn an engineering request into a reviewable ticket, then run the approved work with headless Claude Code. Every ticket uses the same [Markdown template](skills/headless-job/template.md), from the proposed settings through the epic, individual issues, ship order, decisions, and exclusions. [See a filled example](examples/report-export.md).

## Install

With Python 3.8 or later available and Claude Code installed and signed in, run these commands from a directory where you keep tools. The last line links the skill into Claude Code for your user account.

```sh
git clone https://github.com/teslashibe/camp-ticket.git headless-job-source
mkdir -p "$HOME/.claude/skills"
ln -s "$PWD/headless-job-source/skills/headless-job" "$HOME/.claude/skills/"
```

For Codex, put the same link in `${CODEX_HOME:-$HOME/.codex}/skills/`. The worker uses your local Claude Code CLI in either case.

## Give it a job

Open Claude Code in the project you want to work on and ask:

> /headless-job Spec a CSV export for the reports page. It should export the filtered rows in display order. Save the spec for review.

New jobs default to **Opus, high effort, and Ultracode on**. The skill saves the draft under `docs/tickets/`, shows the settings and decisions, and records your answers. You can change any of these settings in the ticket before launch. Ask it to file the epic and sub-issues if you use GitHub, or keep the job local.

When you ask to launch, the skill shows the exact prompt and Claude command for review. The command uses the ticket's model, effort, Ultracode setting, tool rules, and MCP configuration. Run in the checkout and account recorded in the ticket. The owner can switch to a listed fallback profile if needed.

## Run a reviewed ticket from the shell

From the target checkout, inspect the prompt and settings before running the worker:

```sh
skill_dir="$HOME/.claude/skills/headless-job"
ticket=docs/tickets/YYYY-MM-DD-report-export.md
python3 "$skill_dir/scripts/make_launch_prompt.py" "$ticket"
python3 "$skill_dir/scripts/make_launch_prompt.py" "$ticket" --command
"$skill_dir/scripts/run-job" "$ticket"
```

The launcher also accepts an existing plain Markdown spec with additional Claude CLI options. Newly drafted tickets use the full template. [Headless CLI guide](https://code.claude.com/docs/en/headless)
