---
name: headless-job
description: Turn an engineering request into a runnable Markdown job spec, or execute an existing spec with headless Claude Code. Use when someone asks to spec a job for an agent or run a specified job unattended.
---

# Headless job

## Write the spec

Work from the target checkout. Read the project instructions and find the entry points, existing behavior, and test commands relevant to the request. The worker starts with a fresh conversation, so put the decisions it needs in the spec itself.

Use the project's usual spec directory, or `jobs/<short-name>.md` when it has none. A small change can fit in a few paragraphs. For larger jobs, break the work into independently checkable steps and give their dependency order.

- **Outcome.** Describe who needs the change, what they should observe, and what currently happens.
- **Scope and implementation.** Name the relevant paths and interfaces, distinguish proposed files from existing ones, and record compatibility requirements or exclusions that affect implementation.
- **Acceptance.** Give the exact commands or observable checks, with the result that counts as passing. Say how far to deliver the work. Use local changes as the default.
- **Handoff.** Record decisions already made. Resolve choices that would change the outcome before launching. Tell the worker what to report if a prerequisite or check is unavailable.

When asked for a draft, return the spec path for review. When given an existing spec, read it and use it directly if it identifies the project, outcome, and checks.

## Run the job

When the user requests execution, launch from the target checkout. Resolve `scripts/run-job` relative to this installed skill. Pass the spec as a separate, quoted path. Include any model or budget the user specified. For permissions, use the project's established rules and grant only the additional tools and commands required for the authorized work.

```sh
"$skill_dir/scripts/run-job" "$spec_path"
```

The helper runs Claude Code in print mode. It uses standard input for the spec, keeps the current working directory, and returns Claude's exit status. Additional arguments go to the Claude CLI. A headless worker cannot ask the user for a tool permission, so account for the commands in the acceptance checks before launching.

Wait for the worker, inspect its changes, and check the acceptance criteria. Report the spec path, the outcome, and any failed or unverified check. If the worker stops partway through, inspect what it already changed before deciding whether to retry.
