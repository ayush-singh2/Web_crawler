import hashlib
import json


def compute_structured_hash(structured_sections):
    normalized = []

    for sec in structured_sections:
        normalized.append({
            "section_id": sec.get("section_id"),
            "content": sec.get("content")
        })

    serialized = json.dumps(
        normalized,
        sort_keys=True,
        ensure_ascii=False
    )

    return hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()