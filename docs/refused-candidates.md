# The refused candidates

An improvement review finds sources, techniques and tools that the skill does not have, and the person decides on each one.
This file holds the candidates that the person refused, so that a later review does not propose them again with no new fact.
`CONTRIBUTING.md` gives the procedure of the review, with its list of the dimensions.

- A subagent of the review reads the rows of its dimension before it searches.
- It reports a refused candidate again only when the change of the last column occurred, and it gives the evidence.
- When the person refuses a candidate, the pull request of the review adds its row.

| Candidate | Dimension | The reason | Date of the decision | The change that makes a new look correct |
| --- | --- | --- | --- | --- |
| Kagi Extract (<https://help.kagi.com/kagi/api/overview.html>), as a route to a page | The tools | It reads only the pages that a call names, and users report that Reddit refuses it | 2026-12-23 | A test shows that it reads a site that refuses the agent |
| Google Cloud Vision (<https://docs.cloud.google.com/vision/docs/detecting-web>), as a command for reverse image search | The tools | For 14 images, it gave only 2 hits that eyes and a text search did not give. It finds the same picture, and no other picture of the same work | 2026-12-23 | A test gives a new hit for 3 of 14 images or more, with at most 3 false leads. A similar picture that an agent compares by eye is no hit |
| puremagic (<https://pypi.org/project/puremagic/>), as the tool that names the type of a file | The tools | It is a small project, and principle 4 permits only one. `ffmpeg -i` names the format of a video, a sound or a picture | 2026-12-23 | A very large community maintains it |
