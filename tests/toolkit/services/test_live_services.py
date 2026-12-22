"""The checks of the services for `lmt doctor`, with the real services.

A service can refuse this network address or be down, so a test accepts each state
of a service. The state `fail` is a defect of the set-up or of the check.
"""

import pytest
from lost_media_toolkit.services import video_sites, web_services

pytestmark = pytest.mark.live


def test_no_check_of_a_video_site_fails() -> None:
    """yt-dlp gives a message that the check can read, for each site."""
    for run in video_sites.doctor_checks():
        found = run()
        for check in found if isinstance(found, list) else [found]:
            assert check.state in {"ok", "refused", "down"}, check


def test_no_check_of_a_web_service_fails() -> None:
    """Each service gives a result, a refusal or an error."""
    for run in web_services.doctor_checks():
        check = run()
        assert check.state in {"ok", "refused", "down"}, check
