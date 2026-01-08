import re
from typing import Optional, Tuple
from ..models import Rule

def infer_pattern(description: str) -> str:
    """
    Extract a stable merchant-like token.
    e.g. "SPOTIFY AB123" -> "SPOTIFY"
    """
    if not description:
        return ""

    desc = description.upper()
    desc = re.sub(r"[^A-Z\s]", "", desc)
    tokens = [t for t in desc.split() if len(t) >= 3]
    return tokens[0] if tokens else ""

def apply_rules_to_description(user_id: int, description: str) -> Tuple[Optional[str], Optional[str]]:
    rules = (
        Rule.query
        .filter_by(user_id=user_id)
        .order_by(Rule.priority.desc(), Rule.id.desc())
        .all()
    )

    desc = description or ""
    for r in rules:
        try:
            if re.search(r.pattern, desc, re.IGNORECASE):
                return r.merchant, r.category
        except re.error:
            continue

    return None, None