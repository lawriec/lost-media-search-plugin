"""The sets of sites that a search can use as its limit.

One request takes a set as a list of hosts, and a host covers its subdomains.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class SiteSet:
    """A set of sites, with one line on its use."""

    description: str
    hosts: tuple[str, ...]


SITE_SETS = {
    "wikis": SiteSet(
        "the wikis on lost media, television, logos and unreleased games",
        (
            "lostmediawiki.com",
            "lostmediaarchive.fandom.com",
            "lostmedia.fandom.com",
            "lostmedia.wikidot.com",
            "lostmediawiki.ru",
            "tvtropes.org",
            "avid.wiki",
            "tcrf.net",
            "hiddenpalace.org",
            "unseen64.net",
        ),
    ),
    "forums": SiteSet(
        "the forums of collectors and of people who search for old media",
        (
            "forums.lostmediawiki.com",
            "proboards.com",
            "tapatalk.com",
            "originaltrilogy.com",
            "tvforum.co.uk",
            "tvforen.de",
            "animesuperhero.com",
            "forum.arjlover.net",
        ),
    ),
    "old-hosts": SiteSet(
        "the free hosts of old personal pages, and the copies of GeoCities",
        (
            "oocities.org",
            "geocities.ws",
            "geocities.restorativland.org",
            "neocities.org",
            "angelfire.com",
            "tripod.com",
            "homestead.com",
            "free.fr",
            "web.fc2.com",
            "biglobe.ne.jp",
        ),
    ),
}
