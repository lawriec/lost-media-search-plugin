# The benchmark

These files test how well a model answers questions about audio and video.
`uv run task bench` runs them, and `docs/model-service.md` tells how.

| File | Content |
| --- | --- |
| `audio/questions.json` | 7 clips of 30 to 45 seconds from public sources, with 4 questions and the correct answers for each. `url`, `start` and `end` give the source and the seconds of the clip |
| `audio/false-questions.json` | 6 questions about things that are not in the clip. A correct answer says that the thing is not there |
| `video/questions.json` | 12 questions about the film "Duck and Cover" of 1951. Two of them are about things that the film does not show |
| `required.json` | The number of correct answers that a model must reach, and the model that marks the answers |
| `run.py` | The runner |

The benchmark is small, and its recordings are clean.
It does not show how well a model works on a bad recording.
