# Glossary and decision records

## Glossary

`GLOSSARY.md` at the repo root holds the words of the lost media domain.
Read it before you name a concept in an issue, a test, a skill or code.
Use the word that the glossary gives, and not the words that it tells you to avoid.

The glossary holds only domain words, with no implementation details.
If it does not exist yet, create it when the first word is settled.
If you need a concept that is not in it, agree the word with the user and add it.

## Decision records

Decision records are in `docs/history/adr/`, one file for each decision, with a number: `0001-<slug>.md`.
Write one only when the decision is hard to reverse, is surprising without its context, and comes from a real trade-off between alternatives.

`docs/living/` holds the current rule, and the decision record holds the reason.
Read a decision record only in a design discussion, or when a change goes against a rule in `docs/living/`.
If your change goes against a decision record, tell the user which one, and why it is worth a new decision.
