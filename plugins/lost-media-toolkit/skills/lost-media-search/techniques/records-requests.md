# Records requests

This file tells how to ask a public body for a recording or a file under a freedom of information law, and how to read court files.

- Which body can hold a recording
- Find the law and the address
- Before the request
- The request
- After the answer
- Finished requests of other people
- Court files

You write each request as a draft, and the user approves the exact text and sends it.
Keep a contact record for each body, with the date of the request and the next follow-up date.
Before the request, tell the user that a request site shows the request and the name of its sender to the public.

## Which body can hold a recording

- **Police and prosecutors**: interviews, evidence tapes, surveillance recordings and body cameras.
- **Government agencies and the armed forces**: training films, lectures, press conferences, and films that they paid for.
- **Public universities, schools and city councils**: lectures, student television, local channels and meetings.
- **Public museums, film boards, censorship boards and broadcasting regulators**: the files about a film or a programme, with scripts, cuts, complaints and letters.
- **National and state archives**: the old records of all of these bodies.
- **Courts**: exhibits and case files.
  Trap: the federal law of the United States does not cover the courts or Congress, so ask the clerk of the court.

## Find the law and the address

| Place | Where to find the law and the address | Trap |
| --- | --- | --- |
| United States, federal | `https://www.foia.gov/` lists the office of each agency. | Each agency answers only for its own records, so send the request to the office that has the recording. |
| United States, state and local | `https://www.nfoic.org/state-freedom-of-information-laws/` gives the law of each state, and `https://reporterscommittee.org/open-government-guide` explains it. | A state can refuse a person who does not live there, for example Virginia. |
| United Kingdom | `https://www.gov.uk/make-a-freedom-of-information-request`, and for Scotland `https://www.foi.scot/`. | See the BBC below. |
| European Union bodies | `https://www.asktheeu.org/` sends and shows requests. | It covers the EU bodies, and not the bodies of a country. |
| Another country | `https://www.rti-rating.org/country-data/` links the law of each country, and `https://alaveteli.org/deployments/` lists request sites by country. | Write in the language of the country. |

These pages answered a script on 2026-12-22.

- **The BBC, Channel 4, S4C and the Gaelic Media Service**: the UK law covers only what they do not hold for journalism, art or literature.
  So do not use it to ask for a programme or a programme file: write to their archives as a normal contact.
- **A private company** is not covered, but the public body that paid it, licensed it or examined it can have a copy.

## Before the request

- **The catalogue of the body.**
  Look for a published list of its tapes or films, and for its register of records.
  A line in its own list proves that the body has the recording when its first answer is "no records".
- **An earlier release.**
  Search the request sites and the reading room of the body for the same recording, and ask for the same release.
- **The transfer.**
  For an old recording, ask the national or state archive too, because bodies send old records there.

## The request

Give the draft these parts:

1. The law, by its name.
2. The recording: the title, the date, the place, the people, the case or tape number, and the unit that made it.
3. The words "recording in any format, with any transcript, log, label and catalogue entry".
4. The form of the copy: a digital file, or a copy of the tape.
5. A limit for the cost, for example "tell me before the cost is more than 25 USD".
6. A question for the case that they do not have it: which body received it, or when it was destroyed.

- **Ask for the list first** when you do not know the exact recording: "the list or index of audio and video recordings about <subject>, <years>".
  Then ask for one item of the list.
- **Ask for a record that exists.**
  A body does not have to do research or to answer questions.
- **Keep it small.**
  A request for one recording is faster than a request for "all files".
- **Ask for a cut version.**
  Add "if a part is exempt, release the remainder", so that one face or one name does not stop the full recording.
- **Sensitive recordings.**
  When the recording shows a crime, a death or a victim, tell the user first.
  Ask for the transcript or the log when the user does not want the recording.

## After the answer

- **"No records."**
  Ask which files they searched, and send the line of the catalogue that names the recording.
- **"We cannot play it."**
  Do not stop there.
  Ask the body to send the tape to the national archive or to a transfer company, or ask the national archive to make the copy.
- **A refusal.**
  Ask for the exact section of the law.
  Ask how to appeal and by which date, and put that date in the contact record.
- **A high cost.**
  Ask for one part, for a lower quality, or to see the recording on site.
- **No answer.**
  When the time limit of the law ends, send one reminder, then use the appeal.
- **A released recording.**
  Keep the file and the letter in `files/`, because the letter proves the source.

## Finished requests of other people

Find a release that somebody else got, and ask the body for the same release by its number.

| Place | Where | Access (checked 2026-12-22) |
| --- | --- | --- |
| United States | `https://www.muckrock.com/` | It refuses a script (HTTP 403, checked 2026-12-21): search with `site:muckrock.com`. |
| United Kingdom | `https://www.whatdotheyknow.com/` | It refuses a script (HTTP 403, checked 2026-12-21): search with `site:whatdotheyknow.com`. |
| Australia | `https://www.righttoknow.org.au/` | It refuses a script (HTTP 403, checked 2026-12-21): search with `site:righttoknow.org.au`. |
| New Zealand | `https://fyi.org.nz/search/<words>` | It answers a script. |
| European Union | `https://www.asktheeu.org/search/<words>` | It answers a script. |
| Germany | `https://fragdenstaat.de/anfragen/?q=<words>` | It answers a script. Its API at `/api/v1/request/` ignores the words, so do not use it. |
| Canada, federal | The list below | It answers a script. |

Canada publishes a list of all completed federal requests.
Search it for a word, in English and in French, and then ask the body for that release by its request number:

```bash
curl -sL -A "lost-media-toolkit" "https://open.canada.ca/data/dataset/0797e893-751e-4695-8229-a5066e4fe43c/resource/19383ca2-b01a-487d-88f7-e1ffbc7d39c2/download/ati-all.csv" | grep -i "videotape\|vidéocassette"
```

- The file has 119 MB, so give the command some minutes, and search for all your words in one run.
- The first three columns are the year, the month and the request number, and the last column is the body.

## Court files

A suit about a film, a song, a game or a studio can give contracts, run times, titles, owners and the names of the staff.

- **Federal courts of the United States, free**: search the Internet Archive collection `usfederalcourts` for a party.

```bash
uvx --from internetarchive ia search 'collection:usfederalcourts AND nickelodeon' -f title
uvx --from internetarchive ia list gov.uscourts.cacd.952945
```

- The title often gives only a case number, so also search for the names of the people.
- Document 1 is usually the complaint, and the exhibits are often missing.
- **The same files with a full-text search**: `https://www.courtlistener.com/` refuses a script (HTTP 403, checked 2026-12-21), and its API needs a free token.
  Give the link to the user.
- **PACER, for the documents that these do not have**: `https://pacer.uscourts.gov/` needs an account of the user.
  It costs 0.10 USD for each page and at most 3 USD for each document, and nothing below 30 USD in a quarter (checked 2026-12-22).
  An audio file of a hearing costs 2.40 USD.
  Trap: each search costs money, also with no result, so give the user the court and the case number.
- **State courts and courts of other countries**: search for the site of the court, or ask the clerk by the case number.
- **Exhibits**: ask the clerk of the court, then the lawyers of the two sides.
  A court often returns or destroys the exhibits after the case.
