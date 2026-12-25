# The recorded answers for the toolkit tests

`docs/toolkit.md` tells how the tests of the toolkit `lmt` run.
This file tells how the recorder gets the answers of the real services, and how a test uses one.
The recorder is `tests/toolkit/record.py`, and `tests/toolkit/recorded.py` reads its files.

- A fake answer of a service is a recorded answer of the real service.
  The tests of the Wayback Machine, of Common Crawl, of the search service, of the wikis, of the community sites, of the model service, of the torrent indexes, of the items of the Internet Archive and of the web services of `lmt doctor` use recorded answers.
  The good answer of the Reddit archive is made by hand, because the service is often down.
  The index of a crawl for the edges of the search is made by hand in `tests/toolkit/fake_crawls.py`, because no real answer has each edge.
  Each key of it is in the test, so the key function does not test itself.
  The tests of `lmt sheet` also make items and zip files by hand, in the form of the recorded ones, so that a test selects the names, the times and the pictures.
  The tests of `lmt archive changes` also make small pages by hand, so that a test can name each difference.
  `tests/toolkit/services/url_keys.json` holds real pairs of an address and its key from five crawls, and no recorder makes it.
  The torrent tests use the local swarm of `tests/toolkit/swarm.py`, and the tests of `client/http.py` make their answers by hand.
  `uv run task record -- <module>` sends the requests of one module of `tests/toolkit/recorders/`, and with no module it does each module.
  It writes each answer to `tests/toolkit/recordings/<folder>/<name>.json`, with its service, its request and its date.
  CI and `uv run task test` do not run it, and a service that costs money gets one module at a time.
  The task does not follow a redirect of a GET, so a redirect and its target are two requests.
  It keeps only the headers in `recorded.KEPT_HEADERS`, and writes `~` for the home folder and `***` for each secret that `config.redact` hides, for each one of `recorded.SECRET_PARAMS`, and for the ID of a request in `meta.trace`.
  A recorder can also give patterns in `hidden`, for example for the name of the person who uploaded a torrent, or of a user in the history of a wiki.
  A new secret goes into one of these lists, and you read each new file for personal details before you commit it.
- A recorder module gives `RECORDER = Recorder(service, folder, requests)`, where the folder is the service name in lower case with hyphens.
  Its requests use subjects that do not change, and its docstring names them.
  `policy` gives the pace of a host that is not in `POLICIES`, such as a wiki.
  A `Request` with a `body` is a POST, and another one is a GET.
  A parameter with a list of values goes out one time for each value.
  `trim` of a `Request` keeps only a part of the answer.
  The pages of a community site hold much text of other people, so each recorder of such a site uses a function of `tests/toolkit/trimmed.py`, or of `trimmed_reddit.py` for a capture of Reddit.
  It keeps the rows that a test reads, gives each person an invented name, and removes the profile and the signature.
  It also removes the address of an uploaded picture, the ID of a shared link, and the words of a person who deleted the account.
  Read the text of each new file, and leave out a row that tells something bad about a person.
  A step can also be a function that makes the request from the answers before it, for example for the address of an upload.
- A test gets a recorded answer with `recorded.answer("<folder>/<name>")`, also for a request with other parameters when it does not check the parts that are different.
  A test reads a value that a new recording can change, such as the newest capture, with `recorded.json_of`.
  A test of a damaged or rare answer, for example a time-out, a 429, a 504 page, a cut body or a form that the service does not give, can make its answer by hand, and its docstring says so.
