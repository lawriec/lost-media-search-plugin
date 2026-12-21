"""The command `lmt doctor`: one real call for each tool and service."""

from lost_media_toolkit import output
from lost_media_toolkit.errors import NotBuiltError


@output.command("doctor")
def doctor() -> output.Result:
    """Check each tool and service with one real call, and give each remedy."""
    raise NotBuiltError(command="doctor")
