
import re
from typing import Any, Literal

RecordCategory = Literal["cards", "loans", "requests"]

STATUS_FIELDS = {
    "cards": "card_status",
    "loans": "loan_status",
    "requests": "request_status",
}

ID_FIELDS = {
    "cards": "card_id",
    "loans": "loan_id",
    "requests": "request_id",
}

ORDINALS = {
    "first": 1,
    "1st": 1,
    "second": 2,
    "2nd": 2,
    "third": 3,
    "3rd": 3,
    "fourth": 4,
    "4th": 4,
    "fifth": 5,
    "5th": 5,
    "sixth": 6,
    "6th": 6,
    "seventh": 7,
    "7th": 7,
    "eighth": 8,
    "8th": 8,
    "ninth": 9,
    "9th": 9,
    "tenth": 10,
    "10th": 10,
    "last": -1,
}

STATUS_KEYWORDS = {
    "pending": {"pending"},
    "active": {"active"},
    "blocked": {"blocked"},
    "closed": {"closed"},
    "completed": {"completed"},
    "approved": {"approved"},
    "rejected": {"rejected"},
    "failed": {"failed"},
    "processing": {"processing", "in progress"},
}


def _contains_exact_id(query: str, record_id: str) -> bool:
    pattern = rf"(?<![A-Za-z0-9]){re.escape(record_id)}(?![A-Za-z0-9])"
    return re.search(pattern, query, re.IGNORECASE) is not None


def _find_ordinal(query: str) -> int | Literal["ambiguous"] | None:
    matches = [
        (match.start(), ordinal)
        for word, ordinal in ORDINALS.items()
        if (match := re.search(rf"\b{word}\b", query, re.IGNORECASE))
    ]

    if not matches:
        return None

    if len(matches) > 1:
        return "ambiguous"

    return matches[0][1]


def _find_status(query: str) -> str | None:
    matches = []

    for status, keywords in STATUS_KEYWORDS.items():
        for keyword in keywords:
            match = re.search(
                rf"\b{re.escape(keyword)}\b",
                query,
                re.IGNORECASE,
            )
            if match:
                matches.append((match.start(), status))

    if not matches:
        return None

    unique_statuses = {status for _, status in matches}

    if len(unique_statuses) > 1:
        return "ambiguous"

    return matches[0][1]


def _is_status_question(query: str) -> bool:
    patterns = [
        r"\bis it\b",
        r"\bis this\b",
        r"\bhas it\b",
        r"\bhas this\b",
        r"\bwhat is the status\b",
        r"\bstatus of\b",
        r"\bwhether\b",
        r"\bcompleted yet\b",
    ]

    return any(
        re.search(pattern, query, re.IGNORECASE)
        for pattern in patterns
    )


def resolve_record(
    category: RecordCategory,
    records: list[dict[str, Any]],
    query: str,
) -> dict[str, Any]:
    """
    Deterministically select a customer record.

    Input records must already be scoped to the authenticated
    customer and returned in the intended stable order.

    Possible results:
    - selected
    - ambiguous
    - not_found
    - invalid
    """

    if category not in STATUS_FIELDS or not isinstance(records, list):
        return {"status": "invalid", "record": None}

    if not isinstance(query, str) or not query.strip():
        return {"status": "invalid", "record": None}

    if not records:
        return {"status": "not_found", "record": None}

    if not all(isinstance(record, dict) for record in records):
        return {"status": "invalid", "record": None}

    id_field = ID_FIELDS[category]
    status_field = STATUS_FIELDS[category]
    query = query.strip()

    # 1. Exact record ID has the highest priority.
    matching_ids = [
        record
        for record in records
        if isinstance(record.get(id_field), str)
        and _contains_exact_id(query, record[id_field])
    ]

    if len(matching_ids) > 1:
        return {"status": "ambiguous", "record": None}

    if len(matching_ids) == 1:
        return {"status": "selected", "record": matching_ids[0]}

    # 2. Detect explicit status references.
    status = _find_status(query)

    if status == "ambiguous":
        return {"status": "ambiguous", "record": None}

    candidates = records

    if status:
        status_matches = [
            record
            for record in records
            if str(record.get(status_field, "")).strip().lower()
            == status
        ]

        if status_matches:
            candidates = status_matches

        elif len(records) == 1 and _is_status_question(query):
            # A question such as "Is it completed?"
            # should inspect the only available record,
            # even when its current status is different.
            candidates = records

        else:
            return {"status": "not_found", "record": None}

    # 3. Resolve explicit ordinal references.
    ordinal = _find_ordinal(query)

    if ordinal == "ambiguous":
        return {"status": "ambiguous", "record": None}

    if ordinal is not None:
        index = ordinal - 1 if ordinal > 0 else ordinal

        if abs(index) > len(candidates):
            return {"status": "not_found", "record": None}

        return {
            "status": "selected",
            "record": candidates[index],
        }

    # 4. Select only when exactly one candidate remains.
    if len(candidates) == 1:
        return {
            "status": "selected",
            "record": candidates[0],
        }

    return {"status": "ambiguous", "record": None}
