"""The configuration of the toolkit: the version and the region table."""

from dataclasses import dataclass
from importlib.metadata import version

VERSION = version("lost-media-toolkit")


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
