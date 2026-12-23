"""The configuration of the toolkit: the version and the environment.

No output shows a secret of the environment: `redact` changes each one to ***.
"""

import os
from importlib.metadata import version
from urllib.parse import unquote

from lost_media_toolkit.models.errors import SetupMissingError

VERSION = version("lost-media-toolkit")

GEMINI_KEY_VARIABLE = "GEMINI_API_KEY"
KAGI_KEY_VARIABLE = "KAGI_API_KEY"
GOOGLE_KEY_VARIABLE = "GOOGLE_API_KEY"
KEY_VARIABLES = (GEMINI_KEY_VARIABLE, GOOGLE_KEY_VARIABLE, KAGI_KEY_VARIABLE)
MODEL_VARIABLE = "LMT_GEMINI_MODEL"
HOME_VARIABLE = "LMT_HOME"
PROXY_VARIABLES = tuple(
    name
    for scheme in ("HTTP", "HTTPS", "ALL")
    for name in (f"{scheme}_PROXY", f"{scheme.lower()}_proxy")
)
CA_FILE_VARIABLE = "SSL_CERT_FILE"
CA_FOLDER_VARIABLE = "SSL_CERT_DIR"
HIDDEN = "***"
DEFAULT_MODEL = "gemini-helium"
YT_DLP = ("uvx", "--from", "yt-dlp[default,deno,curl-cffi]", "yt-dlp")


def _key_remedy(steps: str, name: str) -> str:
    return (
        f"{steps} "
        "Do not give the key in the conversation. "
        f"Add the line `export {name}=<key>` to ~/.bashrc or ~/.zshrc, "
        f'or add `"env": {{"{name}": "<key>"}}` to ~/.claude/settings.json. '
        f"On Windows, you can also add {name} in "
        "'Edit environment variables for your account'. "
        "Then start the session again."
    )


GEMINI_REMEDY = _key_remedy(
    "get a key at https://aistudio.google.com/apikey.", GEMINI_KEY_VARIABLE
)
KAGI_REMEDY = _key_remedy(
    "make an account at https://kagi.com. Add a payment method and a spending cap at "
    "https://kagi.com/api/billing. Copy the key from https://kagi.com/api/keys.",
    KAGI_KEY_VARIABLE,
)


def variable(name: str) -> str | None:
    """Give the value of an environment variable, or None when it is empty."""
    return os.environ.get(name, "").strip() or None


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
            next_step=GEMINI_REMEDY,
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
        "Then start the session again.",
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
    values = {variable(name) for name in KEY_VARIABLES}
    for url in map(variable, PROXY_VARIABLES):
        password = _password(url or "")
        if password:
            values |= {password, unquote(password)}
    found = {value for value in values if value}
    # An error of a library can show a line break in a value as `\n`.
    found |= {value.encode("unicode_escape").decode() for value in found}
    return sorted(found, key=len, reverse=True)


def redact(text: str) -> str:
    """Give the text with each secret of the environment as ***."""
    for secret in _secrets():
        text = text.replace(secret, HIDDEN)
    return text


def redact_data(data: object) -> object:
    """Give the data with each secret in each text value as ***."""
    if isinstance(data, str):
        return redact(data)
    if isinstance(data, dict):
        return {key: redact_data(value) for key, value in data.items()}
    if isinstance(data, list | tuple):
        return [redact_data(value) for value in data]
    return data
