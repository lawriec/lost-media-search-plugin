"""The configuration of the toolkit: the version, the environment and the `.env` file.

No output shows a secret of these two: `redact` changes each one to ***.
"""

import os
import re
from importlib.metadata import version
from urllib.parse import quote, unquote

from lost_media_toolkit.models import env_file
from lost_media_toolkit.models.errors import SetupMissingError

VERSION = version("lost-media-toolkit")

GEMINI_KEY_VARIABLE = "GEMINI_API_KEY"
KAGI_KEY_VARIABLE = "KAGI_API_KEY"
GOOGLE_KEY_VARIABLE = "GOOGLE_API_KEY"
KEY_VARIABLES = (GEMINI_KEY_VARIABLE, GOOGLE_KEY_VARIABLE, KAGI_KEY_VARIABLE)
MODEL_VARIABLE = "LMT_GEMINI_MODEL"
HOME_VARIABLE = "LMT_HOME"
# Another program does not read the file, so a variable for all programs, such as a
# proxy, does not work there.
FILE_VARIABLES = (
    KAGI_KEY_VARIABLE,
    GEMINI_KEY_VARIABLE,
    MODEL_VARIABLE,
    HOME_VARIABLE,
)
PROXY_VARIABLES = tuple(
    name
    for scheme in ("HTTP", "HTTPS", "ALL")
    for name in (f"{scheme}_PROXY", f"{scheme.lower()}_proxy")
)
CA_FILE_VARIABLE = "SSL_CERT_FILE"
CA_FOLDER_VARIABLE = "SSL_CERT_DIR"
HIDDEN = "***"
DEFAULT_MODEL = "gemini-helium"


def _mark(char: str, code: str) -> str:
    """Give the pattern of a mark of an address, also with percent encoding."""
    return rf"(?:{char}|%(?:25)*{code})"


_SLASH, _COLON, _AT = _mark("/", "2F"), _mark(":", "3A"), _mark("@", "40")
_END = rf"(?:{_mark('[/?#]', '(?:2F|3F|23)')}|$)"
_NO_PORT = rf"(?!\d{{1,5}}{_END})"
# The user name and the password of an address, up to the last @ before its path. The
# second form is a password with a character such as `#` or `/`, but no port. Each part
# has a limit, so that the time for a long text stays short.
SIGN_IN = re.compile(
    rf"((?:(?:https?|ftp){_COLON}|{_COLON}{_SLASH}|(?<![^\s\"'(]){_SLASH}){_SLASH}+)"
    rf"(?:(?:(?!{_END})\S){{0,300}}{_AT}"
    rf"|(?:(?!{_END}|{_COLON})\S){{1,100}}{_COLON}{_NO_PORT}(?:(?!{_AT})\S){{0,200}}"
    rf"{_AT}(?:(?:(?!{_END}|{_AT})\S){{0,200}}{_AT})*)",
    re.IGNORECASE,
)
# The same, for an address with no scheme, which `lmt archive` takes. A search operator
# or a name of a wiki page can have the same form.
BARE_SIGN_IN = re.compile(
    r"(?:(?<![^\s\"'(,|])|(?<=[\d_]/))"
    r"(?!-?(?:acct|author|category|cc|email|file|from|image|intext|intitle|inurl"
    r"|mailto|media|site|sip|talk|template|to|xmpp):)"
    rf"[\w.+~-]{{1,100}}{_COLON}{_NO_PORT}[^\s/?]{{0,200}}{_AT}(?=\w|\[)",
    re.IGNORECASE,
)
_PRIVATE_FIELDS = (
    r"(?:x[_-])?api[_-]?key|(?:access|auth|id|refresh)[_-]?token|client[_-]?secret"
    r"|passw(?:or)?d|pwd|passkey|auth[_-]?key|rss[_-]?key|torrent[_-]?pass"
)
_FIELD_MARK = _mark("[?&;#]", "(?:3F|26|3B|23)")
# A word such as `key` is the name of a secret only in an address.
SECRET_FIELD = re.compile(
    rf"((?:(?<!\w)(?:{_PRIVATE_FIELDS})"
    rf"|{_FIELD_MARK}(?:{_PRIVATE_FIELDS}|key|secret|sig|signature|token))"
    rf"{_mark('=', '3D')})(?:(?!{_FIELD_MARK})[^\s\"'])+",
    re.IGNORECASE,
)
# A private torrent tracker has the key of its user in the path.
TRACKER_KEY = re.compile(
    rf"({_SLASH})[0-9a-z]{{16,64}}(?={_SLASH}announce)", re.IGNORECASE
)
YT_DLP = ("uvx", "--from", "yt-dlp[default,deno,curl-cffi]", "yt-dlp")


def _key_remedy(steps: str, name: str) -> str:
    found = env_file.read()
    problem = f"The toolkit cannot read it now: {found.problem}. "
    return (
        f"{steps} "
        "Do not give the key in the conversation. "
        f"Add the line `{name}=<key>` to the file {found.path}. "
        f"{problem if found.problem else 'The next command reads it. '}"
        f"Or set {name} as an environment variable, then start the session again."
    )


def gemini_remedy() -> str:
    """Tell how to get the key of the model service, and where to put it."""
    return _key_remedy(
        "get a key at https://aistudio.google.com/apikey.", GEMINI_KEY_VARIABLE
    )


def kagi_remedy() -> str:
    """Tell how to get the key of the search service, and where to put it."""
    return _key_remedy(
        "make an account at https://kagi.com. Add a payment method and a spending cap "
        "at https://kagi.com/api/billing. Copy the key from "
        "https://kagi.com/api/keys.",
        KAGI_KEY_VARIABLE,
    )


def variable(name: str) -> str | None:
    """Give the value of an environment variable, or None when it is empty.

    For a variable of the toolkit, the `.env` file is the second place.
    """
    return os.environ.get(name, "").strip() or _in_file(name)


def _in_file(name: str) -> str | None:
    if name not in FILE_VARIABLES:
        return None
    return env_file.read().values.get(name) or None


def source(name: str) -> str:
    """Tell where the value of a variable of the toolkit comes from."""
    if os.environ.get(name, "").strip():
        return "the environment"
    return str(env_file.path())


def gemini_key() -> str | None:
    """Give GEMINI_API_KEY, or None when it is not set."""
    return variable(GEMINI_KEY_VARIABLE)


def require_gemini_key() -> str:
    """Give GEMINI_API_KEY, or stop with exit code 3 and the remedy."""
    key = gemini_key()
    if key is None:
        message = "GEMINI_API_KEY is not set."
        raise SetupMissingError(
            message,
            not_done="nothing went to the model service.",
            next_step=gemini_remedy(),
            code="no_key",
        )
    return _usable(key, GEMINI_KEY_VARIABLE, "nothing went to the model service.")


def _usable(key: str, name: str, not_done: str) -> str:
    """Give the key, or stop when a header of a request cannot hold it."""
    if key.isascii() and key.isprintable() and " " not in key:
        return key
    message = f"{name} has a character that no key has, such as a line break."
    raise SetupMissingError(
        message,
        not_done=not_done,
        next_step="tell the user to copy the key again, with no other character. "
        f"It comes from {source(name)}.",
        code="bad_key",
    )


def kagi_key() -> str | None:
    """Give KAGI_API_KEY, or None when it is not set."""
    return variable(KAGI_KEY_VARIABLE)


def require_kagi_key() -> str:
    """Give KAGI_API_KEY, or stop with exit code 3 and the other route."""
    key = kagi_key()
    if key is None:
        message = "KAGI_API_KEY is not set."
        raise SetupMissingError(
            message,
            not_done="nothing went to the search service.",
            next_step="use the web search of the harness for this query. The key is "
            "optional, and `lmt doctor` tells how to get one.",
            code="no_key",
        )
    return _usable(key, KAGI_KEY_VARIABLE, "nothing went to the search service.")


def google_key_is_set() -> bool:
    """Tell if GOOGLE_API_KEY is set. The toolkit does not use it as its key."""
    return variable(GOOGLE_KEY_VARIABLE) is not None


def model() -> str:
    """Give the model for `ask` and `transcribe`: LMT_GEMINI_MODEL, or the default."""
    return variable(MODEL_VARIABLE) or DEFAULT_MODEL


def _password(url: str) -> str:
    # A password with a character such as `#` makes the address wrong. A URL parser
    # then finds no password, and the output would show it.
    user = (url.partition("://")[2] or url).rpartition("@")[0]
    return user.partition(":")[2]


def mask(url: str) -> str:
    """Give the address of a proxy with its password as ***."""
    password = _password(url)
    return url.replace(f":{password}@", f":{HIDDEN}@") if password else url


def _secrets() -> list[str]:
    # The longest value comes first, so that a value inside another goes last.
    # It is private, so that no caller can print the values.
    # The file can hold another key than the environment, and the two stay secret.
    values = {variable(name) for name in KEY_VARIABLES}
    values |= {_in_file(name) for name in KEY_VARIABLES}
    for url in map(variable, PROXY_VARIABLES):
        password = _password(url or "")
        if password:
            values |= {password, unquote(password)}
    found = {value for value in values if value}
    # An error of a library can show a line break in a value as `\n`.
    # An address has a value with percent encoding.
    found |= {
        form
        for value in found
        for form in (
            value.encode("unicode_escape").decode(),
            quote(value, safe="", errors="replace"),
        )
    }
    return sorted(found, key=len, reverse=True)


def redact(text: str) -> str:
    """Give the text with each secret of the environment as ***."""
    for secret in _secrets():
        text = text.replace(secret, HIDDEN)
    return text


def clean(text: str) -> str:
    """Give a word of a command line as text that a file can hold.

    Each secret of the environment is ***, and so is a key or a password in an address.
    An address has no user name and no password. An address inside another one can have
    percent encoding.
    """
    text = BARE_SIGN_IN.sub("", SIGN_IN.sub(r"\1", redact(text)))
    return TRACKER_KEY.sub(rf"\1{HIDDEN}", SECRET_FIELD.sub(rf"\1{HIDDEN}", text))


def redact_data(data: object) -> object:
    """Give the data with each secret in each text value as ***."""
    if isinstance(data, str):
        return redact(data)
    if isinstance(data, dict):
        return {key: redact_data(value) for key, value in data.items()}
    if isinstance(data, list | tuple):
        return [redact_data(value) for value in data]
    return data
