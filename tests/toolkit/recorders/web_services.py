"""The requests of the doctor checks of `web_services.py`, one for each service.

Each request asks for one result: an old public-domain film of the Internet
Archive, one page of each wiki, and the newest post of r/lostmedia.
"""

from lost_media_toolkit.services.web_services import SERVICES

from tests.toolkit.recorded import Recorder, Request

RECORDER = Recorder(
    service="Web services",
    folder="web-services",
    requests=tuple(
        Request(service.name.lower().replace(" ", "-"), service.url, service.params)
        for service in SERVICES
    ),
)
