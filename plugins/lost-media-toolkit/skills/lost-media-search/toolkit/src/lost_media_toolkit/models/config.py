"""The configuration of the toolkit: the version, the environment and the regions.

No output shows a secret of the environment: `redact` changes each one to ***.
"""

import os
from dataclasses import dataclass
from importlib.metadata import version
from urllib.parse import unquote

from lost_media_toolkit.models.errors import SetupMissingError

VERSION = version("lost-media-toolkit")

GEMINI_KEY_VARIABLE = "GEMINI_API_KEY"
GOOGLE_KEY_VARIABLE = "GOOGLE_API_KEY"
MODEL_VARIABLE = "LMT_GEMINI_MODEL"
HOME_VARIABLE = "LMT_HOME"
CONTACT_VARIABLE = "LMT_CONTACT"
PROXY_PREFIX = "LMT_PROXY_"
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
KEY_REMEDY = (
    "get a key at https://aistudio.google.com/apikey. "
    "Do not give the key in the conversation. "
    "Add the line `export GEMINI_API_KEY=<key>` to ~/.bashrc or ~/.zshrc, "
    'or add `"env": {"GEMINI_API_KEY": "<key>"}` to ~/.claude/settings.json. '
    "On Windows, you can also add GEMINI_API_KEY in "
    "'Edit environment variables for your account'. "
    "Then start the session again."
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
            next_step=KEY_REMEDY,
            code="no_key",
        )
    return key


def google_key_is_set() -> bool:
    """Tell if GOOGLE_API_KEY is set. The toolkit does not use it as its key."""
    return variable(GOOGLE_KEY_VARIABLE) is not None


def model() -> str:
    """Give the model for `ask` and `transcribe`: LMT_GEMINI_MODEL, or the default."""
    return variable(MODEL_VARIABLE) or DEFAULT_MODEL


def contact() -> str | None:
    """Give the contact address of the user, which some search engines need."""
    return variable(CONTACT_VARIABLE)


def proxies() -> dict[str, str]:
    """Give the proxy of each region that has a variable LMT_PROXY_<REGION>.

    A socks5 proxy becomes socks5h, so that the host names also resolve through it.
    """
    found = {}
    for name in os.environ:
        url = variable(name) if name.startswith(PROXY_PREFIX) else None
        if url is not None:
            if url.startswith("socks5://"):
                url = "socks5h://" + url.removeprefix("socks5://")
            found[name.removeprefix(PROXY_PREFIX).lower()] = url
    return dict(sorted(found.items()))


def proxy(region: str) -> str | None:
    """Give the proxy for one region, or None."""
    return proxies().get(region)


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
    values = {variable(GEMINI_KEY_VARIABLE), variable(GOOGLE_KEY_VARIABLE)}
    for url in [*proxies().values(), *map(variable, PROXY_VARIABLES)]:
        password = _password(url or "")
        if password:
            values |= {password, unquote(password)}
    return sorted((value for value in values if value), key=len, reverse=True)


def secret_variables() -> list[str]:
    """Give the name of each variable of the environment that can hold a secret."""
    keys = (GEMINI_KEY_VARIABLE, GOOGLE_KEY_VARIABLE, PROXY_PREFIX)
    return sorted(name for name in os.environ if name.startswith(keys))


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


@dataclass(frozen=True)
class Region:
    """A region that a search can target, with the language that its engines get."""

    name: str
    language: str


REGIONS = {
    "ar": Region("Argentina", "es-AR"),
    "at": Region("Austria", "de-AT"),
    "au": Region("Australia", "en-AU"),
    "br": Region("Brazil", "pt-BR"),
    "ca": Region("Canada", "en-CA"),
    "ch": Region("Switzerland", "de-CH"),
    "cl": Region("Chile", "es-CL"),
    "cn": Region("China", "zh-CN"),
    "co": Region("Colombia", "es-CO"),
    "cz": Region("Czechia", "cs-CZ"),
    "de": Region("Germany", "de-DE"),
    "dk": Region("Denmark", "da-DK"),
    "es": Region("Spain", "es-ES"),
    "fi": Region("Finland", "fi-FI"),
    "fr": Region("France", "fr-FR"),
    "gb": Region("United Kingdom", "en-GB"),
    "gr": Region("Greece", "el-GR"),
    "hk": Region("Hong Kong", "zh-HK"),
    "hu": Region("Hungary", "hu-HU"),
    "id": Region("Indonesia", "id-ID"),
    "ie": Region("Ireland", "en-IE"),
    "in": Region("India", "en-IN"),
    "it": Region("Italy", "it-IT"),
    "jp": Region("Japan", "ja-JP"),
    "kr": Region("South Korea", "ko-KR"),
    "mx": Region("Mexico", "es-MX"),
    "nl": Region("Netherlands", "nl-NL"),
    "no": Region("Norway", "nb-NO"),
    "nz": Region("New Zealand", "en-NZ"),
    "pl": Region("Poland", "pl-PL"),
    "pt": Region("Portugal", "pt-PT"),
    "ro": Region("Romania", "ro-RO"),
    "ru": Region("Russia", "ru-RU"),
    "se": Region("Sweden", "sv-SE"),
    "th": Region("Thailand", "th-TH"),
    "tr": Region("Turkey", "tr-TR"),
    "tw": Region("Taiwan", "zh-TW"),
    "ua": Region("Ukraine", "uk-UA"),
    "us": Region("United States", "en-US"),
    "vn": Region("Vietnam", "vi-VN"),
    "za": Region("South Africa", "en-ZA"),
}
