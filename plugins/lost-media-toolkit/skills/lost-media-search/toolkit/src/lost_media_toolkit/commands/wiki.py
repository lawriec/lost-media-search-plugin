"""The commands `lmt wiki`: the pages, the lists and the Wikidata items of wikis."""

from pathlib import Path
from typing import Unpack

import click

from lost_media_toolkit.client import files, http, terminal
from lost_media_toolkit.commands import output, wiki_text
from lost_media_toolkit.commands.params import PATH, period_options, refuse
from lost_media_toolkit.commands.wiki_comments import comments
from lost_media_toolkit.commands.wiki_options import (
    RESUME,
    TEXT,
    HistoryOptions,
    LogOptions,
    PageOptions,
    SearchOptions,
    limit_option,
    period_of,
    titles_of,
    wanted_of,
)
from lost_media_toolkit.models.clean_text import file_text
from lost_media_toolkit.models.errors import ToolkitError
from lost_media_toolkit.models.results import Result, count_text
from lost_media_toolkit.services import wiki, wiki_api, wiki_pages, wikidata
from lost_media_toolkit.services.wiki_api import Found, Part, Wiki
from lost_media_toolkit.services.wiki_pages import Texts

DEFAULT_LIMIT = 50
DEFAULT_MEMBERS = 500
NOT_READ = "give the command only the titles in not_read, also with --titles-file"
DELETED = (
    "lmt wiki log gives the date and the reason when somebody deleted or moved it."
)


@click.group("wiki", short_help="Read the pages and the lists of a wiki.")
def group() -> None:
    """Read a wiki through its API, also when its pages refuse a program.

    It reads each MediaWiki site: Wikipedia, the Lost Media Wiki, Fandom and others.
    WIKI is the host, with a language part when it has one, such as lostmediawiki.com
    or lostmedia.fandom.com/es, or the full address of its api.php.

    In the result, wiki is the host that answered. A text is wikitext, and it goes to
    the file in path. resume_key continues a list, and it is null at the end.

    Error codes: no_wiki_api (give the full address of api.php), title_search_off (use
    --prefix), wiki_error (the message has the error of the wiki), rate_limited (wait,
    then use resume_key, or give page the titles in not_read) and resume_not_found.
    """


def _write(command: str, subject: str, texts: Texts, site: Wiki) -> Path:
    data = file_text(texts.joined(site))
    return files.write_result(command, subject, "txt", data)


def _finish(command: str, result: Result, failure: ToolkitError | None) -> Result:
    """Give the result, or stop with the error of the wiki and the partial result."""
    if failure is None:
        return result
    failure.partial = output.partial(command, result)
    raise failure


def _list_result(
    command: str,
    subject: str,
    found: Found,
    result: Result,
    texts: tuple[Texts, Wiki] | None,
) -> Result:
    """Add the next part and the file with the texts to the result of a list."""
    data = result.data or {}
    lines = [f"{result.summary}{':' if found.rows else '.'}"]
    if texts is not None:
        path = _write(command, subject, *texts) if texts[0].of else None
        data["path"] = path and str(path)
        if path is not None:
            result.files = [path]
            lines.append(f"The text of {count_text(len(texts[0].of), 'page')}: {path}")
    if found.resume_key is not None:
        lines.append(
            "There is more. For the next part, give the same command with "
            f"--resume {found.resume_key}"
        )
    data["resume_key"] = found.resume_key
    result.text = "\n".join(lines)
    result.subject = subject
    if found.failure is not None and found.resume_key is not None:
        found.failure.continue_with(
            f"give the same command with --resume {found.resume_key}"
        )
    return _finish(command, result, found.failure)


@output.command("wiki search")
@click.argument("wiki")
@click.argument("words")
@click.option(
    "--titles",
    "kind",
    flag_value="titles",
    default="text",
    help="Search only the titles.",
)
@click.option(
    "--prefix",
    "kind",
    flag_value="prefix",
    help="Give each title that starts with the words. Capital and small letters are "
    "different.",
)
@click.option(
    "--namespace",
    type=click.IntRange(min=0),
    default=0,
    show_default=True,
    metavar="N",
    help="The kind of page: 0 is an article, 1 a talk page, 4 a page about the wiki, "
    "6 a file and 14 a category.",
)
@TEXT
@limit_option(str(DEFAULT_LIMIT))
@RESUME
def search(**options: Unpack[SearchOptions]) -> Result:
    """Search the text of the articles of a wiki.

    Put WORDS in single quotation marks, because the double ones are a part of the
    search. A wiki of Wikimedia, such as Wikipedia, also takes intitle:word and
    insource:word in WORDS. The Lost Media Wiki and Fandom do not, and they give an
    empty list for them.

    pages has title, url, found_as, snippet, size and timestamp. found_as is an old
    title that the search found, and title is then the current one, because a wiki
    renames an article when its status changes. total is the number of all pages that
    fit, when the wiki gives it. Fandom gives no snippets and no total.
    """
    kind = options["kind"]
    if kind == "prefix" and options["namespace"] == wiki_api.CATEGORIES:
        refuse(["text"], "does not go with a list of categories")
    wanted = Part(options["limit"] or DEFAULT_LIMIT, options["resume"])
    asked = wiki.Search(options["words"], kind, options["namespace"], options["text"])
    if asked.text:
        files.check_out(None)
    with http.Client() as client:
        site = wiki_api.open_wiki(client, options["wiki"])
        found, texts = wiki.search(client, site, asked, wanted)
    info = found.first["query"].get("searchinfo", {})
    total = info.get("totalhits")
    place = "the text" if kind == "text" else "the titles"
    count = count_text(len(found.rows), "page")
    if total:
        count = f"{len(found.rows)} of {count_text(total, 'page')}"
    result = Result(
        f"{count} for '{asked.words}' in {place} of {site.name}"
        f"{wiki_text.unknown_operator(site.name, asked.words, found)}",
        data={
            "wiki": site.name,
            "query": asked.words,
            "searched": kind,
            "total": total,
            "pages": found.rows,
        },
        items=[wiki_text.found_line(row) for row in found.rows],
        items_field="pages",
    )
    return _list_result("wiki search", asked.words, found, result, (texts, site))


@output.command("wiki page")
@click.argument("wiki")
@click.argument("titles", metavar="[TITLE...]", nargs=-1)
@click.option(
    "--titles-file",
    type=PATH,
    metavar="PATH",
    help="Also read the titles in this file, with one title on each line. - reads the "
    "standard input.",
)
@click.option(
    "--section",
    type=click.IntRange(min=0),
    metavar="N",
    help="Only the section with this number. 0 is the text before the first heading.",
)
@click.option(
    "--revision",
    type=click.IntRange(min=1),
    metavar="ID",
    help="An old revision, by its number from lmt wiki history.",
)
@click.option(
    "--plain",
    is_flag=True,
    help="Give text with no markup. Fandom does not have it and gives wikitext.",
)
@click.option(
    "--out",
    type=PATH,
    metavar="PATH",
    help="Write the text to this file and not to files/.",
)
def page(**options: Unpack[PageOptions]) -> Result:
    """Write the text of one page or of many pages to a file.

    One page also gives sections, external_links and languages, which has its titles
    in the wikis of other languages. Several pages, also from a file, give only their
    texts, in one file with a line '===== <title> | <address> =====' above each page.

    One request reads 50 titles, with 5 seconds between two requests, so 1,000 titles
    need about 2 minutes. The command writes the file at its end: run a long list in the
    background, or give it in parts.

    After an error, it continues with the next titles. It stops at a limit or a refusal
    of the wiki, at an error of the network set-up, and after three errors in a row.
    not_read has title and code for each title with no answer, and error the last error.

    The command follows a redirect, and redirected_from has the old title. missing is
    true for a page that does not exist. A talk page has the title 'Talk:<title>'.

    For all pages of a category, use lmt wiki category --text. The last example reads
    only the pages whose titles have a word, from the list that lmt wiki category gave
    for "Existence unconfirmed". Then search in the file of the texts.
    """
    titles = titles_of(options)
    wanted = wanted_of(options, titles)
    files.check_out(options["out"])
    with http.Client() as client:
        site = wiki_api.open_wiki(client, options["wiki"])
        found = (
            wiki_pages.pages(client, site, titles)
            if len(titles) > 1
            else wiki_pages.page(client, site, wanted)
        )
    missing = [row["title"] for row in found.rows if row["missing"]]
    if missing:
        terminal.warn(f"{site.name} does not have {wiki_text.some(missing)}. {DELETED}")
    if not found.has_plain:
        terminal.warn(f"{site.name} gives no plain text, so the file has wikitext.")
    data = {"wiki": site.name, "not_read": found.not_read}
    title = found.rows[0]["title"]
    asked = titles[0].replace("_", " ").casefold()
    if wanted.revision is not None and title.casefold() != asked:
        terminal.warn(f"revision {wanted.revision} is a text of the page {title}.")
    if len(titles) == 1 and not missing:
        result = wiki_text.one_page(found.rows[0], data)
        text = next(iter(found.texts.of.values()))
    else:
        result = wiki_text.many_pages(found, data)
        result.subject = titles[0]
        text = found.texts.joined(site)
    path = None
    if found.texts.of:
        path = files.write_result(
            "wiki page", titles[0], "txt", file_text(text), out=options["out"]
        )
    wiki_text.add_path(result, path)
    if found.failure is not None:
        found.failure.continue_with(NOT_READ)
        if NOT_READ not in found.failure.next_step:
            found.failure.next_step += f" Then {NOT_READ}."
    return _finish("wiki page", result, found.failure)


@output.command("wiki history")
@click.argument("wiki")
@click.argument("title")
@click.option(
    "--newest", is_flag=True, help="Start with the newest revision and not the first."
)
@period_options
@limit_option(str(DEFAULT_LIMIT))
@RESUME
def history(**options: Unpack[HistoryOptions]) -> Result:
    """List the revisions of a page, the first one first.

    revisions has revision, timestamp, user, comment, size and change. change is the
    difference in bytes to the revision before, and it is null when the list does not
    have that revision.

    --from and --to take a year, a month, a day or a time, such as 2005, 2005-06,
    2005-06-01 or 2005-06-01T12:00:00Z, in UTC. The list includes the full year, month
    or day, and one of the two options is enough.

    The command does not follow a redirect: is_redirect tells that the title is one
    now, and its history still has the old text of a merged article.
    """
    title = options["title"]
    asked = wiki.History(title, period_of(options), options["newest"])
    wanted = Part(options["limit"] or DEFAULT_LIMIT, options["resume"])
    with http.Client() as client:
        site = wiki_api.open_wiki(client, options["wiki"])
        found = wiki.history(client, site, asked, wanted)
    if "pageid" not in wiki.facts_of(found.first):
        terminal.warn(f"{site.name} does not have {title}. {DELETED}")
    result = wiki_text.history_result(site.name, asked, found)
    return _list_result("wiki history", title, found, result, None)


@output.command("wiki log")
@click.argument("wiki")
@click.argument("title")
@click.option(
    "--type",
    "kind",
    metavar="TYPE",
    help="Only one log, such as delete, move or create.",
)
@period_options
@limit_option(str(DEFAULT_LIMIT))
@RESUME
def log(**options: Unpack[LogOptions]) -> Result:
    """List the entries of the logs for a title, the newest first.

    entries has type, action, timestamp, user, comment and moved_to, the new title in
    an entry of a move. The comment of a deletion gives its reason, and often the title
    of the discussion.

    --from and --to take a year, a month, a day or a time, such as 2005, 2005-06,
    2005-06-01 or 2005-06-01T12:00:00Z, in UTC. The list includes the full year, month
    or day, and one of the two options is enough.
    """
    title = options["title"]
    asked = wiki.Logs(title, period_of(options), options["kind"])
    wanted = Part(options["limit"] or DEFAULT_LIMIT, options["resume"])
    with http.Client() as client:
        site = wiki_api.open_wiki(client, options["wiki"])
        found = wiki.log(client, site, asked, wanted)
    result = wiki_text.log_result(site.name, asked, found)
    return _list_result("wiki log", title, found, result, None)


@output.command("wiki category")
@click.argument("wiki")
@click.argument("name")
@TEXT
@limit_option(f"{DEFAULT_MEMBERS}, or {DEFAULT_LIMIT} with --text")
@RESUME
def category(
    name: str, *, text: bool, limit: int | None, resume: str | None, **names: str
) -> Result:
    """List the pages of a category.

    NAME can have "Category:" before it, or not. pages has title, url and namespace,
    where 14 is a category in this category. With --text, the list has only pages.
    """
    default = DEFAULT_LIMIT if text else DEFAULT_MEMBERS
    wanted = Part(limit or default, resume)
    if text:
        files.check_out(None)
    with http.Client() as client:
        site = wiki_api.open_wiki(client, names["wiki"])
        found, texts = wiki.category(client, site, name, wanted, text=text)
    if not found.rows:
        terminal.warn(
            "a wiki gives an empty list also for a category that does not exist. "
            "lmt wiki search with --prefix --namespace 14 gives the names."
        )
    count = count_text(len(found.rows), "page")
    result = Result(
        f"{count} in the category {name} of {site.name}",
        data={"wiki": site.name, "category": name, "pages": found.rows},
        items=[f"{row['title']} | {row['url']}" for row in found.rows],
        items_field="pages",
    )
    return _list_result("wiki category", name, found, result, (texts, site))


@output.command("wiki item")
@click.argument("name")
@click.option(
    "--wiki",
    "host",
    default="en.wikipedia.org",
    show_default=True,
    metavar="WIKI",
    help="The Wikipedia, or another wiki of Wikimedia, that has the article.",
)
def item(name: str, host: str) -> Result:
    """Give the Wikidata item of a person or a work.

    NAME is the title of an article, or a Q number. names has the original title or
    name first, then the labels and the other names in each language. external_ids has
    the records of libraries and databases, such as VIAF, IMDb and MusicBrainz, with
    property, name and value.

    With no item for the title, id is null, and matches has at most 5 items that have
    the name.
    """
    with http.Client() as client:
        found = wikidata.item(client, name, host)
    return wiki_text.item_result(name, found)


for each in (search, page, comments, history, log, category, item):
    group.add_command(each)
