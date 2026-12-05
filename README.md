# Headless job

Give Claude Code an engineering task in plain English. The skill inspects the target project and writes a Markdown job spec with the intended behavior, scope, and acceptance checks. When you ask it to run the job, it passes that spec to a fresh `claude -p` process in the target checkout.

## Install

With Claude Code installed and signed in, run these commands from a directory where you keep tools. The last line links the skill into Claude Code for your user account.

```sh
git clone https://github.com/teslashibe/camp-ticket.git headless-job-source
mkdir -p "$HOME/.claude/skills"
ln -s "$PWD/headless-job-source/skills/headless-job" "$HOME/.claude/skills/"
```

For Codex, put the same link in `${CODEX_HOME:-$HOME/.codex}/skills/`. The worker uses your local Claude Code CLI in either case.

## Give it a job

Open Claude Code in the project you want to work on and ask:

> /headless-job Spec a CSV export for the reports page. It should export the filtered rows in display order. Save the spec for review.

Once the spec looks right, say “Run that spec.” You can also ask to spec and run a job in one request. The worker prints its result in the terminal.

## Run an existing spec from the shell

From the target checkout, pass the spec path to the launcher. This example allows file edits and the test command for a project that uses pytest. Choose the commands that match your spec. Claude Code also applies the permission rules already configured for the project and user.

```sh
"$HOME/.claude/skills/headless-job/scripts/run-job" ./jobs/report-export.md \
  --allowedTools 'Read,Glob,Grep,Edit,Write,Bash(python3 -m pytest)'
```

The launcher reads the spec from disk and waits for Claude to finish. Use the final report and the acceptance checks to verify what changed. See [Anthropic’s headless CLI guide](https://code.claude.com/docs/en/headless) for output formats and other CLI options.
