# 2026-12-22: the refusal `recitation` of the model service

The comparison of the two models for `lmt transcribe` found that the general model `gemini-helium` can refuse to write a text.
The question here: what does the service give for this case, and what helps?

## What the service gives

A refused request to `v1/interactions` has the status 400 and this body, with no count of tokens:

```json
{"error": {"message": "Request blocked due to copyright/recitation content. Please modify your input and retry.", "code": "recitation"}}
```

The answer came after 4 to 31 s.
The service does not tell if it bills a refused request.

## What helps

The requests ran on 2026-12-21, with the instruction and the media part of `lmt transcribe`.
The media is the German clip of `2026-12-21-compare-transcribe-models.md`, a reading of "Die Verwandlung" of 176 s, and each request used a range of it.
The novel is in the public domain.

| Request | Answered |
| --- | --- |
| Transcript of the full 176 s | 0 of 4, and 1 of 9 with the 5 requests of the comparison |
| Transcript of 88 s | 5 of 6 |
| Transcript of 44 s | 8 of 8 |
| "Write the exact words of the speaker", 176 s | 0 of 1 |
| A summary in English, 176 s | 1 of 1 |
| An English translation of all the words, 176 s | 1 of 1 |
| The first paragraphs of the novel in German, with no media | 0 of 2 |

- A shorter range helps, and a second try can help.
- A summary or a translation also passes.
- This is one reading of one text.
  Other readings and speeches in the comparison got no refusal, also with 300 s and 443 s in one request.

The answers cost 0.49 USD, without the refused requests.

## The speech model

The maintainer decided on 2026-12-22: `gemini-transcribe-1` is not an option of `lmt transcribe` in version 2.0.
