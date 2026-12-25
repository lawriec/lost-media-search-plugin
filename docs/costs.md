# The costs

Some commands of the toolkit call a service that takes money.
`docs/toolkit.md` tells how the toolkit works, `docs/search.md` tells about `lmt search`, and `docs/model-service.md` tells about the calls of `lmt ask` and `lmt transcribe`.
This file tells how the toolkit counts the money: the ledger, the prices, the estimate and the cost limit.

| Module | Role |
| --- | --- |
| `commands/cost.py` | `lmt cost limit` and `lmt cost total` |
| `services/ledger.py` | The ledger, the total, the limit, and the check before a paid call |
| `models/prices.py` | The price of each service, the cost of one call in USD, and the default limit |

## The ledger

The ledger is `ledger.jsonl` in the investigation folder, so one investigation has one total and one limit.

- The investigation folder is the nearest folder, from the current folder upward, that holds `INVESTIGATION.md`.
  `--investigation DIR` names the folder, and `DIR` itself must hold `INVESTIGATION.md`.
  Each paid command and `lmt cost` have this option, because the shell of a subagent can start each command in another folder.
  The result files of a paid command go to the same folder.
- With no such folder, the command stops with `no_investigation` (2) and sends nothing.
  Otherwise a call would count against a second limit, or against none.
- `lmt search` and `lmt ask` write one line for each paid call, `lmt forum search` writes one for each site, and `lmt transcribe` writes one for each part.

```json
{"time": "2026-12-23T14:05:11Z", "type": "call", "command": "search", "service": "kagi", "requests": 1, "price": {"request": 0.012}, "usd": 0.012}
{"time": "2026-12-23T14:09:40Z", "type": "call", "command": "ask", "service": "gemini", "model": "gemini-helium", "tokens": {"input": 15430, "cached": 0, "output": 3012}, "price": {"input": 1.5, "cached": 0.075, "output": 7.5}, "usd": 0.045735}
{"time": "2026-12-23T14:20:02Z", "type": "limit", "usd": 20.0}
```

- The line of a question with `--source` also has `sources`, with the same rows as the result of the command.
- The price of tokens is for 1 million tokens.
  `input` includes the cached tokens, and `output` includes the thought tokens.
- The command writes the line as soon as the answer arrives, so an answer that is empty or not complete also counts.
  A request with an error writes no line.
  When an answer has no token count, the line has the price of the estimate, and a warning tells it.
  A request with no answer in its time limit goes out again, and only the answer has a line.
- A lock of the state folder covers each read and each write, so processes that write at the same time keep each line.
- A line that is not a call or a limit, or a file that the command cannot read, stops the command with `bad_ledger` (3).
  A file that the command cannot write gives `not_writable` (2).
  The check before a call finds this, so nothing goes to the service.
  When the file fails after the answer, the call has no line, but the output or the state folder keeps the paid text.

### The warning for the records

A paid command gives a warning when many paid calls ran and nobody changed `INVESTIGATION.md`.
An agent can otherwise do the work of hours with its results only in its context, and a later session reads only the files.

- `Ledger.add` counts the calls of the ledger whose time is after the last change of `INVESTIGATION.md`.
  So each paid command has the warning with no code of its own.
- The warning comes at the 10th, the 20th and the 30th call, and not at the calls between them.
  After the 30th call it does not come again before a change of the file.
- The call is paid at that time, so a file that cannot be read gives no warning and no error, and a closed stderr does not stop the command.

## The prices

`models/prices.py` is the one place for a price in the code, also for the benchmark, and its docstring gives the date of the check.
It has the price of one Kagi request, and the list prices of the Gemini models that fit these commands best.

- A call counts at the list price also with a key of the free tier, because the service does not tell which tier the key has.
- A model that is not in the table counts at the highest price in it.
  The command then gives a warning with no number.
- When a price changes, change the table and the date.

## The estimate

`lmt ask --dry-run` and `lmt transcribe --dry-run` give `estimated_usd` next to `estimated_input_tokens`.
They send nothing, and they need no key and no investigation folder.
The check before a call uses the same calculation.

| Job | Input tokens | Output tokens |
| --- | --- | --- |
| `transcribe` | 30 for each second, with the overlap of the parts | 10 for each second |
| `ask` about sound | 30 for each second | 1,500 |
| `ask` about a video with a range or `--high-detail` | 100 for each second, or 310 with high detail | 5,300 |
| `ask` about a full video, where the model selects the parts | The same, but at most 85,000 | 5,300 |

- A question about several sources counts the input tokens of each source, and one answer with the largest number of output tokens.
- The output numbers and the 85,000 are near the maxima of the benchmark and of a transcript of 9 minutes, so most calls cost less.
  The cost of one clip can change by up to two times between runs.
- The length of a YouTube video is unknown with no `--end`.
  `lmt ask --dry-run` then gives no estimate, and the check before the call counts 85,000 tokens.
  With `--start` or `--high-detail`, the model loads the full video or all of the rest, so the check counts the 1,048,576 tokens that the model can take.
  A sound file with no length in its header counts the same number, because the model loads all of it.
- With several sources, one unknown length gives no estimate, and the message names each source that needs a range.
  The check before the call counts at most 1,048,576 tokens for all sources, because the model takes no more.

## The cost limit

- The default is 5 USD, and `lmt cost limit <USD>` sets another limit when the user gives one.
  The last line of the type `limit` is in force, and a limit of 0 permits no paid call.
- Before a paid call, and before an upload, the command adds the cost of this call to the total of the ledger.
  When the sum is above the limit, the command stops with `cost_limit` (5).
- `lmt transcribe` first checks all parts that remain, and then each part before its request.
  A stop between two parts keeps the finished parts, and the same command continues after a higher limit.
- Calls at the same time can go above the limit by the cost of the calls that already run.
- Only the message of `cost_limit` gives the total, the limit and the cost of a call.
  A normal result has no cost and no token count, so that the agent does not plan its work with this number.
  `lmt cost total` gives the total for the report.

## A new paid command

The command checks its options and its key first.
Then it gets the ledger with `ledger.of_investigation(command, folder)`.
`Ledger.check(usd)` stops the command at the limit, and `Ledger.add(charge)` writes the line when the answer arrives.
A function in `models/prices.py` makes the `Charge`: the service, the cost, and the units with their price.
The option comes from `params.investigation_option`, and `Result.folder` puts a result file into the same folder.
