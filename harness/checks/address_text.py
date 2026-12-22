"""Find the web addresses in a piece of text, and which ones a request can check."""

import re

from harness.models.address import Address

ADDRESS = re.compile(
    r"\b(?:https?|ftp)://"
    r"(?:<[^<>]*>|\[[\w-]+\]|\([^\s()]*\)|[^\s`\"'<>()\[\]|“”。、])+",
    re.IGNORECASE,
)
HOST_NAME = re.compile(
    r"(?:(?:<[^<>]+>|[a-z0-9-]+)\.)*[a-z0-9-]+\.(?P<ending>[a-z]{2,})(?::\d+)?"
    r"(?:[/?#](?:<[^<>]*>|\S)*)?",
    re.IGNORECASE,
)
PLACEHOLDER = re.compile(
    r"<[^<>]*>|\[[\w-]+\]|\{[\w-]+\}|\$[\w{(]|%[s(]|\.\.\.|…|://[^/]*\*"
)
EXAMPLE = re.compile(r"\bexample\.(?:com|net|org)\b")
NEWSGROUP = re.compile(r"(?:alt|comp|rec|sci|soc)\.")
FINAL_MARKS = re.compile(r"(?:[,;:!?*~]|(?<!\.)\.(?!\.))+$")

# Two letters are the ending of a country. A name with an ending that is in none of
# the two lists is in the report, so a short list of hosts hides no address.
HOST_ENDING = re.compile(
    "[a-z]{2}|app|archive|art|biz|blog|cat|club|com|dev|digital|edu|film|foundation"
    "|gov|info|int|library|live|media|mil|mobi|moe|museum|music|name|net|online|org"
    "|pro|site|space|today|video|wiki|world|xyz"
)
FILE_ENDING = re.compile(
    "asp|aspx|avi|cfg|cgi|csv|exe|flv|gif|htm|html|ini|iso|jpeg|jpg|js|json|jsp|log"
    "|md|mkv|mov|mp3|mp4|ogg|ogv|pdf|php|png|py|rar|srt|swf|tar|toml|torrent|txt|vtt"
    "|warc|wav|webm|xml|yaml|zip"
)

NO_VALUE = "it has a placeholder"
ONLY_EXAMPLE = "it is only an example"
NOT_HTTP = "it is not HTTP"


def has_placeholder(text: str) -> bool:
    """Tell if `text` has a part that the reader replaces with a value."""
    return PLACEHOLDER.search(text) is not None


def address(url: str, skip: str = "") -> Address:
    """Make the address of `url`, with the reason why no request can check it."""
    if has_placeholder(url):
        return Address(url, NO_VALUE)
    if EXAMPLE.search(url):
        return Address(url, ONLY_EXAMPLE)
    if url.lower().startswith("ftp:"):
        return Address(url, NOT_HTTP)
    return Address(url, skip)


def addresses_in(text: str, skip: str = "") -> list[Address]:
    """Return each address with a scheme in `text`."""
    return [
        address(FINAL_MARKS.sub("", match[0]), skip) for match in ADDRESS.finditer(text)
    ]


def named_addresses(text: str) -> list[Address]:
    """Return the addresses in `text`, which can also be only a host name and a path."""
    match = HOST_NAME.fullmatch(text)
    if not match:
        return addresses_in(text)
    ending = match["ending"].lower()
    if FILE_ENDING.fullmatch(ending) or NEWSGROUP.match(text):
        return []
    unknown = f"`.{ending}` is not an ending of a host name that the check knows"
    skip = "" if HOST_ENDING.fullmatch(ending) else unknown
    return [address(f"http://{text}", skip)]
