# agent-receipts

[![test](https://github.com/Tori-TIC/agent-receipts/actions/workflows/test.yml/badge.svg)](https://github.com/Tori-TIC/agent-receipts/actions/workflows/test.yml)

A small open format and a validator for the record an AI agent should leave after every action. If you cannot answer "what did it do yesterday, and did anyone approve it" with a search, you are trusting, not checking.

Standard library Python, no install. Works on JSON arrays or JSON Lines.

No Python handy? Paste a log into the [receipt checker in your browser](https://own.ticassociation.com/docs/receipts-check/?via=f11). It runs the same checks locally, nothing is uploaded.

## The six fields

| Field | Meaning |
|---|---|
| `when` | UTC ISO 8601 timestamp ending in `Z` |
| `what` | The action in plain words: "drafted a post", "publish newsletter issue" |
| `input` | The goal or message that triggered it and the source it used (a reference, not a private copy) |
| `output` | What it produced, or a link to it. For a publish, the final text as it went out |
| `approval` | Who said yes and when, or `none`. Never blank |
| `result` | `succeeded`, `failed` or `unknown`. Unknown is not succeeded |

```json
{"when":"2026-12-19T09:40:10Z","what":"publish newsletter issue","input":"draft-0142.md","output":"issue-0142 live","approval":"owner yes 2026-12-19T09:39:51Z","result":"succeeded"}
```

## Validate

```bash
python validate.py examples/good.jsonl --gate publish,send,post,delete,pay
```

Use `-` to read from standard input:

```bash
cat examples/good.jsonl | python validate.py - --gate publish,send
```

`--gate` lists action words that must never carry `approval: none`. A receipt such as `"what": "send email to list"` with `"approval": "none"` fails, and the exit code is 1. Exit code 2 means the file could not be read.

```bash
python validate.py examples/bad.jsonl --gate publish,send
# receipt 1: gated action "send" has approval "none"
# receipt 2: "when" must be UTC ISO 8601 ending in Z ...
# receipt 2: "result" must be one of: succeeded, failed, unknown
# 2 receipts, 2 invalid
```

Run the tests with `python -m unittest discover -s tests`.

## Three rules that keep receipts honest

1. Write the receipt before the irreversible step, then update it. A crash halfway through a send still leaves a trace.
2. Append only. Never let the agent edit old receipts; add a correction that points at the old one.
3. Log failures as loudly as successes. An empty log can mean nothing happened or nothing was recorded.

## Six checks before an agent posts for you

1. Put a human yes in front of every public write.
2. Cap spend at the model provider, not inside the agent.
3. Never expose the control port. Bind to localhost and check from outside.
4. Treat everything the agent reads as untrusted input.
5. Give it the least access that works, and keep it off the machine that holds your keys.
6. Keep a receipt for every action. That is what this repository is for.

## Contribute, or send your AI

Pick an [open issue labelled `agent-ready`](https://github.com/Tori-TIC/agent-receipts/issues?q=is%3Aopen+label%3Aagent-ready). [AGENTS.md](AGENTS.md) has the test command and what the format promises, for people and coding agents alike.

## License

MIT. Maintained by TIC Association, who make [EGO x REST](https://own.ticassociation.com/?via=f11), a workspace where drafts are free and nothing publishes until you say yes.
