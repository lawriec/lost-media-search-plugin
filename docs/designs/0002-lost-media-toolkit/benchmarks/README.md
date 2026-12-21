# Benchmarks

These files are the tests behind the decisions of PRD 0002 about audio and video.

The folder holds the results.
The questions are in `toolkit-tests/tests/benchmark/`, beside the runner that `uv run task bench` starts.
The scripts that ran these tests were prototypes, and one is in [the record of the prototype](../records/2026-12-21-prototype-gemini-benchmark.md).

## Audio

- `audio/questions.json`, in the folder of the runner: 7 clips of 30 to 45 seconds from public domain and CC0 sources, with 4 questions and the correct answer for each.
  The `source` field of a clip gives the recording and the seconds that the clip covers.
- `audio/false-questions.json`, in the same folder: 6 questions about things that are not in the clip.
  A correct answer says that the thing is not there.
- `audio/gemini-helium-2026-12-21.json`: the answers of `gemini-helium`, with the time and the token use of each request.

| Method | Correct | Partly | Wrong | False questions |
| --- | --- | --- | --- | --- |
| `gemini-helium` | 28 | 0 | 0 | 6 of 6 |
| A local report (speech to text, a sound tagger, signal facts and two spectrograms) that the host model reads | 24 | 3 | 1 | 6 of 6 |
| LFM3-Audio-2B, the best local audio model | 22 | 3 | 3 | 1 of 6 |

The local report was marked two times, and the second time blind: a new agent got clips with neutral names and no access to the correct answers.
The two scores were the same.
All the weak answers of the local report were about the piano clip.

The full Gemini run cost 0.16 USD at the paid price, which is about half a cent for each question.

## Video

- `video/questions.json`, in the folder of the runner: 12 questions about the film "Duck and Cover" (1951, public domain, 9 minutes, item `DuckandC1951` at the Internet Archive), with the correct answers.
  Two questions are about things that the film does not show.
- `video/gemini-helium-2026-12-21.json`: the answers of `gemini-helium` at the default settings, with the token use and the estimated price of each request.

| Method | Correct of 12 |
| --- | --- |
| `gemini-helium` | 12 |
| Contact sheets with one frame each 5 seconds, read by the host model | 11 |
| Contact sheets with one frame each 10 seconds, read by the host model | 4.5 |

The agent that wrote the questions also marked the contact sheets, so that comparison has a bias.

The full Gemini run cost 0.46 USD at the paid price.
One question cost 2 to 7 cents, because the model loaded only the parts of the film that it needed.

## Limits

The benchmarks are small, and the recordings are clean.
They show that a method works, and not how well it works on a bad recording.
