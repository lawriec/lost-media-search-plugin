"""The text of a command line with no secret, for a file that other people can read."""

import json
import re
from dataclasses import dataclass

from lost_media_toolkit.models.config import HIDDEN, redact

# Names of a field that holds a secret in each text, and in an address only.
_PRIVATE_FIELDS = (
    r"(?:x[_-])?api[_-]?key|(?:access|api|auth|id|oauth|refresh)[_-]?token"
    r"|client[_-]?secret|passw(?:or)?d|pwd|passkey|auth[_-]?key|rss[_-]?key"
    r"|torrent[_-]?pass"
)
_ADDRESS_FIELDS = (
    r"(?:[\w-]{1,40}[_-])?(?:secret|sig|signature|token)"
    r"|(?:(?:access|consumer|private|secret|subscription)[_-]?)?key"
)
_TIME = r"\d{1,6}(?::\d\d?){0,2}(?:\.\d{1,6})?"
# A search operator, the name of a wiki page, a time, a drive of Windows and a file with
# a range such as film.mp4@0:10-0:40 are no user name, although an address with no
# scheme can have the same form.
_OPERATORS = (
    r"-?(?:acct|allin\w+|author|bcc|category|cc|creator|e-?mail|file|from|image"
    r"|inanchor|intext|intitle|inurl|mailto|media|news|sender|site|sip|talk|template"
    r"|to|uploader|xmpp)"
)
_NO_USER = (
    r"\d{1,2}:\d\d@|[a-z]:\\"
    rf"|[\w.+~%@-]{{1,100}}@{_TIME}-{_TIME}(?=[\s\"',]|$)"
)
# The range of a file in seconds, such as 1.5-2.5, is no host.
_HOST = (
    r"(?!\d+(?:\.\d+)?-\d+(?:\.\d+)?(?:[\s\"',]|$))(?:[\w-]+(?:\.[\w-]+)+|localhost|\[)"
)


@dataclass(frozen=True)
class _Marks:
    """The patterns of the marks of an address.

    `end` ends the host. `field` comes before a field, and `stop` comes after its value.
    """

    slash: str
    colon: str
    at: str
    end: str
    field: str
    stop: str
    equals: str


def _private_parts(marks: _Marks) -> tuple[tuple[re.Pattern[str], str], ...]:
    """Give each pattern of a secret in an address, with the text that replaces it."""
    slash, colon, at, end = marks.slash, marks.colon, marks.at, marks.end
    no_port = rf"(?!\d{{1,5}}(?:{end}|$))"
    # The second form is a password with a character such as `#` or `/`, but no port.
    sign_in = (
        rf"((?:(?:https?|ftp){colon}|{colon}{slash}|(?<![^\s\"'(]){slash})(?:{slash})+)"
        rf"(?:(?:(?!{end})\S)*{at}"
        rf"|(?!\[)(?:(?!{end}|{colon})\S)+{colon}{no_port}(?!{slash}{slash})"
        rf"(?:(?!{at}|{colon}{slash}{slash})\S){{0,200}}{at}(?:(?:(?!{end}|{at})\S)*{at})*)"
    )
    bare_sign_in = (
        rf"(?:(?<![^\s\"'(,|=])|(?<=[\d_*]/))(?!{_OPERATORS}{colon}|{_NO_USER})"
        rf"[\w.+~%@-]{{1,100}}?{colon}{no_port}(?!{at})"
        rf"(?:(?!{slash})[^\s/?&]){{1,200}}{at}(?={_HOST})"
    )
    secret_field = (
        rf"((?:(?<!\w)(?:{_PRIVATE_FIELDS})"
        rf"|{marks.field}(?:{_PRIVATE_FIELDS}|{_ADDRESS_FIELDS})){marks.equals})"
        rf"(?:(?!{marks.stop})[^\s\"&])+"
    )
    # A private torrent tracker has the key of its user in the path.
    key = r"(?=[a-z]*\d)[0-9a-z]{16,64}"
    page = "(?:announce|scrape)"
    key_before = rf"({slash}){key}(?={slash}{page}(?![a-z]))"
    key_after = rf"({slash}{page}{slash}){key}(?![0-9a-z])"
    return (
        (re.compile(sign_in, re.IGNORECASE), r"\1"),
        (re.compile(bare_sign_in, re.IGNORECASE), ""),
        (re.compile(secret_field, re.IGNORECASE), rf"\1{HIDDEN}"),
        (re.compile(key_before, re.IGNORECASE), rf"\1{HIDDEN}"),
        (re.compile(key_after, re.IGNORECASE), rf"\1{HIDDEN}"),
    )


# An address inside another one has its marks in percent encoding, one time or more.
_PRIVATE_PARTS = (
    *_private_parts(_Marks("/", ":", "@", "[/?#]", "[?&;#]", "[;#]", "=")),
    *_private_parts(
        _Marks(
            slash="%(?:25)*2F",
            colon="%(?:25)*3A",
            at="%(?:25)*40",
            end="(?:%(?:25)*(?:2F|3F|23)|&)",
            field="%(?:25)*(?:3F|26|3B|23)",
            stop="%(?:25)*(?:26|3B|23)",
            equals="%(?:25)*3D",
        )
    ),
)


# A terminal and some editors read a control character as a command. The others turn the
# direction of the text around them.
UNSAFE = re.compile(r"[\x00-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]")
_UNSAFE_IN_LINES = re.compile(rf"(?![\t\n]){UNSAFE.pattern}")


def safe(text: str) -> str:
    """Give a text of a site with its lines and tabs, and no other control character."""
    return _UNSAFE_IN_LINES.sub("", text)


def file_text(text: str) -> bytes:
    """Give a text as the bytes of a file in UTF-8.

    A site can give half of a character, which UTF-8 cannot write.
    """
    return safe(text).encode(errors="backslashreplace")


def json_text(data: object, *, indent: int | None = None) -> str:
    """Give data as JSON. A character that a terminal obeys is an escape sequence."""
    text = json.dumps(data, ensure_ascii=False, indent=indent)
    return _UNSAFE_IN_LINES.sub(lambda found: f"\\u{ord(found[0]):04x}", text)


def clean(text: str) -> str:
    """Give a word of a command line as text that a file can hold.

    Each secret of the environment is ***, and so is a key or a password in an address.
    An address has no user name and no password. An address inside another one can have
    percent encoding.
    """
    text = redact(text)
    for pattern, replacement in _PRIVATE_PARTS:
        text = pattern.sub(replacement, text)
    return text
