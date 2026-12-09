"""Lightweight rule-based natural language command parser.

This module intentionally avoids any external NLP/ML dependency so the
feature works fully offline, with no API keys required. Sentences are
understood using a combination of:

- Regex extraction for unambiguous entities (emails, URLs, phone numbers,
  dates in several common formats).
- Controlled-vocabulary matching for enum-like fields (status, priority).
- Keyword/trigger based "slot filling" for everything else (name,
  category, technology stack, role, skills, project references, ...).

It is not a full NLU engine, but it comfortably understands sentences
that describe the same information a user would otherwise type into the
regular forms, for example:

    "Create a project called Smart Campus App to automate parking
    allocation, category AI, technology stack Python and OpenCV,
    deadline 2026-09-01, status Active, priority High"
"""

import re
from datetime import datetime


EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
URL_PATTERN = re.compile(r"https?://\S+")
PHONE_PATTERN = re.compile(r"(?<!\d)(\+?\d[\d\-\s()]{6,}\d)(?!\d)")

MONTH_NAMES = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11,
    "december": 12,
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "jun": 6, "jul": 7, "aug": 8,
    "sep": 9, "sept": 9, "oct": 10, "nov": 11, "dec": 12,
}

_MONTH_ALTERNATION = "|".join(sorted(MONTH_NAMES, key=len, reverse=True))

DATE_PATTERNS = [
    re.compile(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b"),  # 2026-09-01
    re.compile(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b"),  # 09/01/2026 (month/day/year)
    re.compile(
        r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(" + _MONTH_ALTERNATION + r")\s+(\d{4})\b",
        re.IGNORECASE,
    ),  # 1 September 2026
    re.compile(
        r"\b(" + _MONTH_ALTERNATION + r")\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})\b",
        re.IGNORECASE,
    ),  # September 1, 2026 / September 1 2026
]


def _to_iso(year, month, day):
    try:
        return datetime(int(year), int(month), int(day)).strftime("%Y-%m-%d")
    except ValueError:
        return None


def find_dates(text):
    """Return a list of (start, end, iso_date, matched_text) tuples, sorted."""
    results = []
    for pattern in DATE_PATTERNS:
        for match in pattern.finditer(text):
            groups = match.groups()
            iso = None
            if pattern is DATE_PATTERNS[0]:
                iso = _to_iso(groups[0], groups[1], groups[2])
            elif pattern is DATE_PATTERNS[1]:
                iso = _to_iso(groups[2], groups[0], groups[1])
            elif pattern is DATE_PATTERNS[2]:
                month = MONTH_NAMES.get(groups[1].lower())
                iso = _to_iso(groups[2], month, groups[0]) if month else None
            elif pattern is DATE_PATTERNS[3]:
                month = MONTH_NAMES.get(groups[0].lower())
                iso = _to_iso(groups[2], month, groups[1]) if month else None
            if iso:
                results.append((match.start(), match.end(), iso, match.group(0)))

    results.sort(key=lambda item: item[0])
    filtered = []
    last_end = -1
    for item in results:
        if item[0] >= last_end:
            filtered.append(item)
            last_end = item[1]
    return filtered


def _blank(text, spans):
    chars = list(text)
    for start, end in spans:
        for i in range(start, end):
            chars[i] = " "
    return "".join(chars)


def extract_email(text):
    match = EMAIL_PATTERN.search(text)
    if not match:
        return None, text
    return match.group(0), _blank(text, [match.span()])


def extract_url(text):
    match = URL_PATTERN.search(text)
    if not match:
        return None, text
    value = match.group(0).rstrip(").,;\"'")
    return value, _blank(text, [match.span()])


def extract_phone(text):
    match = PHONE_PATTERN.search(text)
    if not match:
        return None, text
    return match.group(0).strip(), _blank(text, [match.span()])


def extract_enum(text, choices):
    """Find the first whole-word match from `choices` (case-insensitive)."""
    for choice in choices:
        pattern = re.compile(r"\b" + re.escape(choice) + r"\b", re.IGNORECASE)
        match = pattern.search(text)
        if match:
            return choice, _blank(text, [match.span()])
    return None, text


def blank_labels(text, labels):
    """Blank remnant label keywords (deadline, status, ...) so they do not
    get captured inside a neighbouring field's extracted value."""
    for label in labels:
        text = re.sub(
            r"\b" + re.escape(label) + r"\b",
            lambda match: " " * len(match.group(0)),
            text,
            flags=re.IGNORECASE,
        )
    return text


_LEADING_STRIP = re.compile(
    r"^(?:\s*(?:is|as|of|for|on|to|that)\b|\s*[:\-=])+\s*", re.IGNORECASE
)
_TRAILING_STRIP = re.compile(
    r"(?:\s*[,.;:]|\s+(?:and|with|for|on|in|of|to|under|at|the|a|an)\b)+\s*$",
    re.IGNORECASE,
)


def _clean_value(value):
    value = value.strip()
    value = _LEADING_STRIP.sub("", value)
    while True:
        new_value = _TRAILING_STRIP.sub("", value).strip()
        if new_value == value:
            break
        value = new_value
    return value.strip(" \t\"'").strip()


def extract_fields(text, field_triggers):
    """Slot-fill fields from `text` using ordered (field, [patterns]) triggers.

    Returns (fields_dict, leading_text) where leading_text is whatever
    text preceded the first recognised trigger (useful as a fallback for
    "name"-like fields that are rarely explicitly labelled).
    """
    candidates = []
    for field, patterns in field_triggers:
        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                candidates.append((match.start(), match.end(), field))

    candidates.sort(key=lambda item: (item[0], -item[1]))

    selected = []
    seen_fields = set()
    occupied_until = -1
    for start, end, field in candidates:
        if field in seen_fields or start < occupied_until:
            continue
        seen_fields.add(field)
        occupied_until = end
        selected.append((start, end, field))

    selected.sort(key=lambda item: item[0])

    fields = {}
    for index, (start, end, field) in enumerate(selected):
        next_start = selected[index + 1][0] if index + 1 < len(selected) else len(text)
        fields[field] = _clean_value(text[end:next_start])

    leading_text = text[: selected[0][0]] if selected else text
    return fields, _clean_value(leading_text)


def strip_prefixes(text, prefixes):
    working = text.strip()
    lowered = working.lower()
    for prefix in sorted(prefixes, key=len, reverse=True):
        if lowered.startswith(prefix):
            working = working[len(prefix):].strip()
            lowered = working.lower()
    return working.strip(" \t\"'")


# ---------------------------------------------------------------------------
# Project
# ---------------------------------------------------------------------------

_PROJECT_NAME_PREFIXES = [
    "create a project called",
    "create a project titled",
    "create a project named",
    "create the project",
    "add a project called",
    "add a project named",
    "create a new project",
    "create project",
    "start a project",
    "add project",
    "new project",
]

_PROJECT_FIELD_TRIGGERS = [
    ("name", [
        r"\bcalled\b",
        r"\bnamed\b",
        r"\btitled\b",
        r"\bproject name is\b",
        r"\bname is\b",
    ]),
    ("problem_statement", [
        r"\bproblem statement is\b",
        r"\bto solve\b",
        r"\bthat solves\b",
        r"\bfor solving\b",
        r"\bthat\b",
        r"\bto (?:automate|build|create|design|develop|solve|make|help|improve|"
        r"manage|track|analyze|predict|reduce|optimize|connect|streamline|"
        r"organize|plan|digitize|monitor|detect|classify)\b",
    ]),
    ("category", [
        r"\bcategory is\b",
        r"\bcategory\b",
    ]),
    ("technology_stack", [
        r"\btechnology stack is\b",
        r"\btechnology stack\b",
        r"\btech stack\b",
        r"\bstack is\b",
        r"\busing\b",
        r"\bbuilt with\b",
    ]),
]


def parse_project_command(sentence):
    """Parse a Project sentence into (payload, warnings, name_fallback)."""
    warnings = []
    text = sentence.strip()

    dates = find_dates(text)
    deadline = None
    start_date = None
    for start, end, iso, matched in dates:
        window = text[max(0, start - 14):end + 14].lower()
        if "start" in window or "begin" in window:
            start_date = iso
        else:
            deadline = iso
    date_spans = [(start, end) for start, end, _, _ in dates]
    text = _blank(text, date_spans)

    github_link, text = extract_url(text)
    status, text = extract_enum(text, ["Planning", "Active", "Pending", "Completed"])
    priority, text = extract_enum(text, ["Low", "Medium", "High"])
    text = blank_labels(
        text,
        ["github link", "github", "deadline", "due", "start date", "start at",
         "starts", "start", "status", "priority", "beginning", "launch"],
    )

    fields, leading = extract_fields(text, _PROJECT_FIELD_TRIGGERS)

    if "name" not in fields:
        fields["name"] = strip_prefixes(leading, _PROJECT_NAME_PREFIXES)

    if not fields.get("name", "").strip():
        warnings.append("Project name could not be recognised; specify it as "
                        "'create a project named ...' or put it first, e.g. "
                        "'Create a project Smart Campus App ...'")
    if not fields.get("problem_statement", "").strip():
        warnings.append("No problem statement found; used a default value.")

    payload = {
        "name": (fields.get("name") or "").strip(),
        "problem_statement": (fields.get("problem_statement")
                              or "No problem statement provided").strip(),
        "category": (fields.get("category") or "").strip(),
        "technology_stack": (fields.get("technology_stack") or "").strip(),
        "github_link": github_link or "",
        "start_date": start_date,
        "deadline": deadline,
        "status": status or "Planning",
        "priority": priority or "Medium",
        "created_by": None,
    }

    owner_match = re.search(
        r"\b(?:created by|project owner|owner)\s+([A-Z][A-Za-z .'-]{2,})",
        sentence,
    )
    if owner_match:
        payload["created_by_name"] = owner_match.group(1).strip().rstrip(".,;")

    return payload, warnings, fields.get("name") or ""


# ---------------------------------------------------------------------------
# Team Member
# ---------------------------------------------------------------------------

_TEAM_NAME_PREFIXES = [
    "add a team member",
    "add team member",
    "create a team member",
    "create team member",
    "add a member",
    "add member",
]

_TEAM_FIELD_TRIGGERS = [
    ("name", [r"\bnamed\b", r"\bcalled\b"]),
    ("skills", [r"\bskills\b", r"\bskilled in\b"]),
    ("role", [r"\bas a\b", r"\bas the\b", r"\brole is\b", r"\brole of\b", r"\brole\b"]),
    ("project", [r"\bfor project\b", r"\bon project\b", r"\bproject\b"]),
]


def parse_team_member_command(sentence):
    """Parse a Team Member sentence into (payload, warnings, name_fallback)."""
    warnings = []
    original = sentence.strip()
    text = original

    email, text = extract_email(text)
    phone, text = extract_phone(text)
    # Remove label words so they cannot bleed into neighbouring field values.
    text = blank_labels(text, ["email", "phone"])

    fields, leading = extract_fields(text, _TEAM_FIELD_TRIGGERS)

    if "name" not in fields:
        fields["name"] = strip_prefixes(leading, _TEAM_NAME_PREFIXES)

    if not email:
        warnings.append("No email found; add one like 'email tom@example.com'.")

    payload = {
        "name": (fields.get("name") or "").strip(),
        "email": email or "",
        "phone": phone or "",
        "role": (fields.get("role") or "").strip() or "Member",
        "skills": (fields.get("skills") or "").strip(),
        "project": (fields.get("project") or "").strip(),
        "project_id": None,
    }

    # Trim connector words that tie the role/project value to what follows.
    for key in ("role", "project"):
        value = payload.get(key, "")
        if value:
            value = re.split(
                r"\s+(?:for|under|at|on|in|with|and|to|of)\b",
                value,
                maxsplit=1,
            )[0].strip()
            payload[key] = value

    # Fallback: pick an email-looking token right after an "email" keyword.
    if not payload["email"] and "email" in original.lower():
        email_after = _clean_value(original.split("email", 1)[1])
        candidate = email_after.split()[0] if email_after.split() else ""
        if "@" in candidate:
            payload["email"] = candidate.rstrip(".,;")

    if not fields.get("name", "").strip():
        warnings.append("Member name could not be recognised; use "
                        "'Add a team member named Tom Smith, email ...' "
                        "or put the name first.")

    return payload, warnings, fields.get("name") or ""


# ---------------------------------------------------------------------------
# Task
# ---------------------------------------------------------------------------

_TASK_NAME_PREFIXES = [
    "add a task titled",
    "add a task called",
    "add a task named",
    "create a task titled",
    "create a task called",
    "create a task named",
    "add task titled",
    "add task called",
    "create task titled",
    "create task called",
    "create a task",
    "add a task",
    "create task",
    "add task",
]

_TASK_FIELD_TRIGGERS = [
    ("name", [r"\btitled\b", r"\bcalled\b", r"\bnamed\b", r"\btask title is\b", r"\btitle is\b"]),
    ("project", [r"\bproject is\b", r"\bproject\b"]),
    ("description", [r"\blike\b", r"\bdescription\b"]),
    ("assigned_to", [r"\bassigned to\b", r"\bto\b"]),
]

_STATUS_CHOICES = ["Pending", "In Progress", "Completed"]
_PRIORITY_CHOICES = ["Low", "Medium", "High"]


def parse_task_command(sentence):
    """Parse a Task sentence into (payload_fields, warnings, name_fallback)."""
    warnings = []
    text = sentence.strip()

    dates = find_dates(text)
    deadline = dates[0][2] if dates else None
    text = _blank(text, [(start, end) for start, end, _, _ in dates])

    status, text = extract_enum(text, _STATUS_CHOICES)
    priority, text = extract_enum(text, _PRIORITY_CHOICES)
    text = blank_labels(text, ["deadline", "due", "status", "priority"])

    fields, leading = extract_fields(text, _TASK_FIELD_TRIGGERS)

    if "name" not in fields:
        fields["name"] = strip_prefixes(leading, _TASK_NAME_PREFIXES)

    assigned_name = ""
    if fields.get("assigned_to"):
        assigned_name = _clean_value(fields["assigned_to"])
        # Stop at connectors that usually begin the next attribute.
        assigned_name = re.split(
            r"\s+(?:for|under|at|on|in|with|and|to|of)\b",
            assigned_name,
            maxsplit=1,
        )[0].strip()
        words = assigned_name.split()
        if words:
            first, last = words[0], (words[-1] if len(words) > 1 else words[0])
            if not (last[0].isupper() or first[0].isupper()):
                assigned_name = ""

    if not fields.get("name", "").strip():
        warnings.append("Task title could not be recognised; use "
                        "'Create a task titled ...' or put the title first.")

    payload = {
        "name": (fields.get("name") or "").strip(),
        "title": (fields.get("name") or "").strip(),
        "description": (fields.get("description") or "").strip(),
        "assigned_to": assigned_name,
        "project": (fields.get("project") or "").strip(),
        "deadline": deadline,
        "status": status or "Pending",
        "priority": priority or "Medium",
    }
    return payload, warnings, fields.get("name") or ""


# ---------------------------------------------------------------------------
# Resource
# ---------------------------------------------------------------------------

_RESOURCE_NAME_PREFIXES = [
    "add a resource called",
    "add a resource named",
    "add a resource titled",
    "create a resource called",
    "create a resource named",
    "create a resource titled",
    "add resource called",
    "add resource named",
    "create a resource",
    "add a resource",
    "create resource",
    "add resource",
]

_RESOURCE_FIELD_TRIGGERS = [
    ("name", [r"\bcalled\b", r"\bnamed\b", r"\btitled\b"]),
    ("type", [r"\btype is\b", r"\btype\b"]),
    ("project", [r"\bproject\b"]),
]


def parse_resource_command(sentence):
    """Parse a Resource sentence into (payload_fields, warnings, name_fallback)."""
    warnings = []
    text = sentence.strip()

    link, text = extract_url(text)
    text = blank_labels(text, ["link"])

    fields, leading = extract_fields(text, _RESOURCE_FIELD_TRIGGERS)

    if "name" not in fields:
        fields["name"] = strip_prefixes(leading, _RESOURCE_NAME_PREFIXES)

    if not fields.get("name", "").strip():
        warnings.append("Resource name could not be recognised; use "
                        "'Add a resource named ...' or put the name first.")

    payload = {
        "name": (fields.get("name") or "").strip(),
        "type": (fields.get("type") or "").strip() or "Link",
        "link": link or "",
        "project": (fields.get("project") or "").strip(),
    }

    for key in ("name", "type", "project"):
        value = payload.get(key, "")
        if value:
            value = re.split(
                r"\s+(?:for|under|at|on|in|with|and|to|of)\b",
                value,
                maxsplit=1,
            )[0].strip()
            payload[key] = value

    return payload, warnings, fields.get("name") or ""


# ---------------------------------------------------------------------------
# Dispatcher
# ---------------------------------------------------------------------------

def detect_entity(sentence):
    """Return the entity kind a sentence refers to, or None."""
    lowered = (" " + sentence + " ").lower()

    entity_phrases = [
        ("project", [
            "create a project", "add a project", "project called",
            "project named", "project titled", "create project",
            "add project", "start a project", "new project",
            "project name is", " project ",
        ]),
        ("team", [
            "team member", "add a member", "add member",
            "member called", "member named", " member ",
        ]),
        ("task", [
            "task titled", "task called", "task named", "create a task",
            "add a task", "create task", "add task", "task title is",
            " task ",
        ]),
        ("resource", [
            "resource called", "resource named", "add a resource",
            "create a resource", "create resource", "add resource",
            " resource ",
        ]),
    ]

    best_kind = None
    best_index = None
    for kind, phrases in entity_phrases:
        for phrase in phrases:
            index = lowered.find(phrase)
            if index != -1 and (best_index is None or index < best_index):
                best_index = index
                best_kind = kind
    return best_kind


_PARSERS = {
    "project": parse_project_command,
    "team": parse_team_member_command,
    "task": parse_task_command,
    "resource": parse_resource_command,
}


def parse_command(sentence):
    """Identify the entity type from a sentence and parse it.

    Returns (payload, warnings, name_fallback)."""
    kind = detect_entity(sentence)
    if kind is None:
        raise ValueError(
            "Could not detect the entity type. Start your sentence with one of "
            "'project', 'team member', 'task' or 'resource'."
        )
    return _PARSERS[kind](sentence)