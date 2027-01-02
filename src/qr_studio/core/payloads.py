"""What each content type puts inside the code, in the formats phone cameras understand."""
from __future__ import annotations

import re
from datetime import datetime
from urllib.parse import quote

TYPES = ("link", "text", "wifi", "contact", "phone", "sms", "email", "location", "event", "social")

SOCIAL_NETWORKS = {
    "instagram": "https://instagram.com/{handle}",
    "tiktok": "https://www.tiktok.com/@{handle}",
    "x": "https://x.com/{handle}",
    "youtube": "https://youtube.com/@{handle}",
    "facebook": "https://facebook.com/{handle}",
    "linkedin": "https://linkedin.com/in/{handle}",
    "github": "https://github.com/{handle}",
}

# The field the user must fill for each type, with the label the error names.
MAIN_FIELDS = {
    "link": ("url", "the link"),
    "text": ("text", "the text"),
    "wifi": ("ssid", "the network name"),
    "contact": ("name", "the name"),
    "phone": ("number", "the phone number"),
    "sms": ("number", "the phone number"),
    "email": ("address", "the email address"),
    "location": ("coordinates", "the location"),
    "event": ("title", "the event title"),
    "social": ("handle", "the profile name"),
}

WIFI_SECURITIES = {"WPA": "WPA", "WEP": "WEP", "none": "nopass"}
WIFI_SPECIAL = '\\;,:"'
VCARD_SPECIAL = "\\;,"
MIN_PHONE_DIGITS = 3
MAX_LATITUDE = 90.0
MAX_LONGITUDE = 180.0
EVENT_INPUT_FORMAT = "%Y-%m-%d %H:%M"
EVENT_OUTPUT_FORMAT = "%Y%m%dT%H%M%S"
CRLF = "\r\n"
SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
HOST_AND_PORT = re.compile(r"^(?:localhost|[\w-]+(?:\.[\w-]+)+):\d{1,5}(?:[/?#]|$)")  # its colon is no scheme
LINK_WITHOUT_SCHEME = re.compile(r"^[\w-]+(?:\.[\w-]+)+/")
NOT_IN_A_PROFILE_NAME = re.compile(r"[\s/]")
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
NUMBER = r"[-+]?\d{1,3}(?:\.\d+)?"
COORDINATES = re.compile(rf"({NUMBER})\s*,\s*({NUMBER})")
MAP_LINK_COORDINATES = re.compile(rf"[@=]({NUMBER}),\s*({NUMBER})")


class PayloadError(ValueError):
    pass


def main_field(kind: str) -> str:
    return MAIN_FIELDS[kind][0]


def suggested_caption(kind: str, fields: dict) -> str:
    ssid = _text(fields, "ssid")
    return f"Wi-Fi: {ssid}" if kind == "wifi" and ssid else ""


def payload(kind: str, fields: dict) -> str:
    if kind not in _FORMATTERS:
        raise PayloadError(f"Unknown content type: {kind}.")
    name, label = MAIN_FIELDS[kind]
    if not _text(fields, name):
        raise PayloadError(f"Fill in {label}.")
    return _FORMATTERS[kind](fields)


def _text(fields: dict, name: str) -> str:
    return str(fields.get(name) or "").strip()


def _escape(value: str, special: str) -> str:
    return "".join("\\" + letter if letter in special else letter for letter in value)


def _has_scheme(link: str) -> bool:
    return bool(SCHEME.match(link)) and not HOST_AND_PORT.match(link)


def _link(fields: dict) -> str:
    url = _text(fields, "url")
    return url if _has_scheme(url) else "https://" + url


def _plain_text(fields: dict) -> str:
    return str(fields.get("text"))


def _wifi(fields: dict) -> str:
    security = WIFI_SECURITIES.get(str(fields.get("security") or "WPA"))
    if security is None:
        raise PayloadError("Pick WPA, WEP or no password for the Wi-Fi security.")
    parts = [f"T:{security}", f"S:{_escape(str(fields.get('ssid')), WIFI_SPECIAL)}"]
    if security != "nopass":
        password = str(fields.get("password") or "")
        if not password:
            raise PayloadError("Fill in the Wi-Fi password, or pick no password.")
        parts.append(f"P:{_escape(password, WIFI_SPECIAL)}")
    if fields.get("hidden"):
        parts.append("H:true")
    return "WIFI:" + ";".join(parts) + ";;"


def _phone_number(value: str) -> str:
    number = ("+" if value.strip().startswith("+") else "") + re.sub(r"\D", "", value)
    if sum(letter.isdigit() for letter in number) < MIN_PHONE_DIGITS:
        raise PayloadError("The phone number needs at least 3 digits.")
    return number


def _phone(fields: dict) -> str:
    return "tel:" + _phone_number(_text(fields, "number"))


def _sms(fields: dict) -> str:
    return f"SMSTO:{_phone_number(_text(fields, 'number'))}:{fields.get('message') or ''}"


def _email(fields: dict) -> str:
    address = _text(fields, "address")
    if not EMAIL.match(address):
        raise PayloadError("The email address does not look right.")
    query = [f"{key}={quote(str(fields[key]), safe='')}" for key in ("subject", "body") if fields.get(key)]
    return f"mailto:{address}" + ("?" + "&".join(query) if query else "")


def _location(fields: dict) -> str:
    text = _text(fields, "coordinates")
    found = MAP_LINK_COORDINATES.search(text) if "/" in text else COORDINATES.fullmatch(text)
    if not found:
        raise PayloadError("Type the location as latitude, longitude, for example 41.0082, 28.9784.")
    latitude, longitude = found.group(1), found.group(2)
    if abs(float(latitude)) > MAX_LATITUDE or abs(float(longitude)) > MAX_LONGITUDE:
        raise PayloadError("The latitude must be -90 to 90 and the longitude -180 to 180.")
    return f"https://maps.google.com/?q={latitude},{longitude}"


def _vcard_name(full_name: str) -> str:
    """N wants last name first. A single word is treated as the last name."""
    words = full_name.split()
    last, first = words[-1], " ".join(words[:-1])
    return f"N:{_escape(last, VCARD_SPECIAL)};{_escape(first, VCARD_SPECIAL)};;;"


def _contact(fields: dict) -> str:
    name = _text(fields, "name")
    lines = ["BEGIN:VCARD", "VERSION:3.0", _vcard_name(name), f"FN:{_escape(name, VCARD_SPECIAL)}"]
    if _text(fields, "phone"):
        lines.append("TEL:" + _phone_number(_text(fields, "phone")))
    for key, tag in (("email", "EMAIL"), ("org", "ORG"), ("website", "URL")):
        if _text(fields, key):
            lines.append(f"{tag}:{_escape(_text(fields, key), VCARD_SPECIAL)}")
    lines.append("END:VCARD")
    return CRLF.join(lines)


def _event_time(value: str) -> datetime:
    try:
        return datetime.strptime(value, EVENT_INPUT_FORMAT)
    except ValueError:
        raise PayloadError("Type dates as YYYY-MM-DD HH:MM, for example 2026-12-31 20:00.") from None


def _event(fields: dict) -> str:
    lines = ["BEGIN:VEVENT", f"SUMMARY:{_escape(_text(fields, 'title'), VCARD_SPECIAL)}"]
    start = _event_time(_text(fields, "start")) if _text(fields, "start") else None
    end = _event_time(_text(fields, "end")) if _text(fields, "end") else None
    if start is None:
        raise PayloadError("Fill in the start time.")
    if end is not None and end < start:
        raise PayloadError("The event ends before it starts.")
    lines.append("DTSTART:" + start.strftime(EVENT_OUTPUT_FORMAT))
    if end is not None:
        lines.append("DTEND:" + end.strftime(EVENT_OUTPUT_FORMAT))
    if _text(fields, "place"):
        lines.append(f"LOCATION:{_escape(_text(fields, 'place'), VCARD_SPECIAL)}")
    lines.append("END:VEVENT")
    return CRLF.join(lines)


def _social(fields: dict) -> str:
    handle = _text(fields, "handle")
    if _has_scheme(handle):
        return handle
    if LINK_WITHOUT_SCHEME.match(handle):
        return "https://" + handle
    template = SOCIAL_NETWORKS.get(str(fields.get("network") or ""))
    if template is None:
        raise PayloadError("Pick a social network.")
    name = handle.lstrip("@")
    if not name or NOT_IN_A_PROFILE_NAME.search(name):
        raise PayloadError("Type the profile name alone, without spaces or slashes, or paste the whole link to the profile.")
    return template.format(handle=quote(name, safe="._-"))


_FORMATTERS = {
    "link": _link,
    "text": _plain_text,
    "wifi": _wifi,
    "contact": _contact,
    "phone": _phone,
    "sms": _sms,
    "email": _email,
    "location": _location,
    "event": _event,
    "social": _social,
}
