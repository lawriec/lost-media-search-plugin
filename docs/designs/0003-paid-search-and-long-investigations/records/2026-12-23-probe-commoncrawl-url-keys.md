# 2026-12-23: probe of the URL key functions for Common Crawl

The report of a probe for PRD 0003, from the design session.
The session did it after the prototype of `2026-12-23-prototype-commoncrawl-index.md`, while it wrote the specification.
The probe sent no request: it used index lines that the prototype saved.
The saved lines and the scripts were in a temporary folder, and they are not in the repo.
[PRD 0003](../prd.md) holds the decisions that are in force.

## 1. The question

The toolkit makes the URL key of an address in its own code, with the standard library.
The prototype report gives 97.0% correct keys for such a function, on 66,000 index lines.
How good is the function for an address with a query, and for an address with no query?

## 2. Conditions

- Date: 2026-12-23.
- The data: one index block of 3,000 lines from each of the 131 crawls, which is 393,000 lines.
  It is the block near the key of `lostmediawiki.com` in each crawl, and the lines are from some hundreds of hosts.
  The prototype report used each sixth block, which is 66,000 lines.
- Each line has the URL key of Common Crawl and the address of the capture.
  A key function is correct for a line when it makes the same key from the address.
- Function 1 is the first function of the prototype.
- Function 2 is the second function of the prototype, with about 30 lines.
  It also removes a session parameter, decodes and encodes each parameter of the query again, and puts the parameters in order.
- 262,807 of the addresses have no query, and 130,193 have a query.

## 3. Results

| Function | Correct, no query | Correct, with a query | Correct, all lines |
| --- | --- | --- | --- |
| 1 | 262,515 of 262,807 (99.9%) | 95,687 of 130,193 (73.5%) | 358,202 of 393,000 (91.1%) |
| 2 | 262,515 of 262,807 (99.9%) | 113,126 of 130,193 (86.9%) | 375,641 of 393,000 (95.6%) |

- In each wrong key of an address with a query, the part before `?` is correct.
  That is 34,506 lines for function 1 and 17,067 lines for function 2.
- The wrong keys of an address with no query are 292 lines.
  Examples are a path with a second address in it, and a path that was percent-encoded two times.
- Two examples of the wrong keys with a query follow.
  Common Crawl decodes the query before it puts the parameters in order, so an encoded `&` in a value starts a new parameter.
  Where Common Crawl removed a session parameter, it kept an empty parameter, as in `?&f=5`.

## 4. Limits

- The lines are near one key, so they are no random sample of the web.
  One host, `lostmediawiki.com`, has about a quarter of the lines in a sample of 14 blocks.
- The probe did not run the package `surt`, which gave 99.98% in the prototype report.
- A wrong key gives no line for an exact lookup, which looks like "no capture".
