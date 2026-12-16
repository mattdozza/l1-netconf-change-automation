"""Send notifications to a Webex Teams space through the Webex REST API."""

import requests

WEBEX_MESSAGES_URL = "https://webexapis.com/v1/messages"
WEBEX_ROOMS_URL = "https://webexapis.com/v1/rooms"


class WebexError(Exception):
    """Raised when Webex returns a non-2xx response."""


def send_message(token, room_id, markdown, timeout=15):
    """POST a markdown message to a Webex room. Returns the created message id."""
    response = requests.post(
        WEBEX_MESSAGES_URL,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json={"roomId": room_id, "markdown": markdown},
        timeout=timeout,
    )
    if not response.ok:
        raise WebexError(f"Webex API returned {response.status_code}: {response.text[:200]}")
    return response.json().get("id")


def get_room_title(token, room_id, timeout=15):
    """Read the room the bot will post to (checks the token and room id; sends nothing)."""
    response = requests.get(f"{WEBEX_ROOMS_URL}/{room_id}",
                            headers={"Authorization": f"Bearer {token}"}, timeout=timeout)
    if not response.ok:
        raise WebexError(f"Webex API returned {response.status_code}: {response.text[:200]}")
    return response.json().get("title")
