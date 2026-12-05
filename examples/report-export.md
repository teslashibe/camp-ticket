# Export filtered report rows

Example ticket for a fictional reporting app, 2026-01-12, settings confirmed

## Summary and proposed settings

Add a CSV download to the reports page. The file should contain the rows the analyst is viewing, in the same order

| Setting | Proposed | Reason |
|---|---|---|
| Root name | `report-export-20260112` | Identifies this job in the ship order |
| Owner | Analyst tools maintainer | Owns the reports page |
| Reviewer | None | The maintainer will inspect the local diff |
| Runner | Local checkout | The project tests run locally |
| Board | None | The team is reviewing this ticket on disk |
| Harness | `claude` | Use the installed Claude Code CLI |
| Profile | Current Claude login | The maintainer has one account |
| Fallback | None | No second account is configured |
| Model | `opus` | Use the default model for this job |
| Effort | high | Check CSV quoting and row ordering against the acceptance criteria |
| Ultracode | on | Let Claude use a workflow to implement and verify the export |
| Allowed tools | `Read,Glob,Grep,Edit,Write,Workflow,Bash(npm test)` | Read the checkout, edit the owned files, run workflows, and execute the tests |
| MCP servers | None | All inputs are local |
| Repos and workspace | `reports-app`, repository root | The page and tests share a checkout |
| Delivery stage | Local changes | The maintainer requested a diff to review |
| Host-level steps | None | The checks run in the checkout |

Settings confirmed by Example Maintainer on 2026-01-12

## Why

Analysts copy visible rows by hand when they need a filtered report in a spreadsheet

## What exists

The page in `src/reports.js` already produces the filtered and sorted row array. The test suite in `test/reports.test.js` runs with `npm test`

## Goal

An analyst can download a CSV that reproduces the current report view

## Decomposed tickets

### Epic: Export the current view

Done when the download preserves row order, column headers, and cell contents

### 1. Download the visible rows as CSV

#### Goal

Add an export action to the existing reports page

#### User stories

- As an analyst, I want a CSV of the filtered report so that I can open those rows in a spreadsheet.

#### Acceptance criteria

- [ ] Run `npm test`. A test sorts three rows, filters out one, exports the view, and asserts the header and the two remaining rows in display order.
- [ ] A cell containing a comma or a double quote round-trips through the project's CSV reader.
- [ ] An empty view produces a header-only file.

#### File tree and naming

```
reports-app/
├── src/
│   └── reports.js            (changed)
└── test/
    └── reports.test.js       (changed)
```

Keep the existing module and test naming

#### Tech spec

Use the same visible-row array as the table. Serialize its displayed columns in header order and reuse the project's CSV quoting helper

## Ship order

| Step | Issue | Depends on | Can run beside | Ships via |
|---|---|---|---|---|
| 1 | #1 Download the visible rows as CSV | None | None | Local changes by report-export-20260112 |

## Decisions

| # | Question | Suggestion | Reason |
|---|---|---|---|
| D1 | What should an empty report export? | Write the header row | It preserves the column names for the analyst |

## Out of scope

- Server-side exports and scheduled downloads
