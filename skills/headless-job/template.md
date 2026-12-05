# <Title of the job>

<One line: what this ticket scopes, the date, and its status (draft, settings confirmed, filed as #N, launched)>

## Summary and proposed settings

<Two or three sentences: what ships, for whom, and what changes when it's done.>

| Setting | Proposed | Reason |
|---|---|---|
| Root name | `<slug>-YYYYMMDD` | |
| Owner | <Engineer the job is for> | |
| Reviewer | <Reviewer, or None> | |
| Runner | Local checkout | |
| Board | None | |
| Harness | `claude` | |
| Profile | Current Claude login | |
| Fallback | None | |
| Model | `opus` | |
| Effort | medium | |
| Ultracode | off | |
| Allowed tools | <Tool names and command rules this job needs> | |
| MCP servers | None | |
| Repos and workspace | <Repository and checkout path> | |
| Delivery stage | <Local changes, PR, merged, or verified live> | |
| Host-level steps | <None, or the step and who can do it> | |

Settings confirmed by <name> on YYYY-MM-DD

## Why

<The concrete problem: what broke or is missing, when, with numbers. One bullet per incident or gap.>

## What exists

<Current code, infra and access, with file paths, live versions and owners. Use a table when comparing.>

## Goal

<The end state in plain words, and how anyone can tell it's reached.>

## Decomposed tickets

### Epic: <title>

<What the epic tracks, and its done condition.>

### 1. <Issue title>

#### Goal

<What this slice changes.>

#### User stories

- As <who>, I want <what>, so that <why>.

#### Acceptance criteria

- [ ] <Exact command or observable check and the expected result>
- [ ] <If the worker lacks access for a check, name the person who can run it and the evidence needed>

#### File tree and naming

```
<repo>/
├── <new or changed path>   (new | changed)
└── ...
```

<Naming rules. Files owned by other jobs that must not be touched.>

#### Tech spec

<Components, contracts, data flow, failure behaviour, risks. High level.>

### 2. <Issue title>

<Same subsections as issue 1.>

## Ship order

| Step | Issue | Depends on | Can run beside | Ships via |
|---|---|---|---|---|
| 1 | #1 <title> | none | | PR by <root> |
| 2 | #2 <title> | 1 | | PR by <root> |

## Decisions

| # | Question | Suggestion | Reason |
|---|---|---|---|
| D1 | | | |

## Out of scope

- <What this job must not touch or build>
