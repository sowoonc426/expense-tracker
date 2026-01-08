import csv
from io import TextIOWrapper
from decimal import Decimal
from datetime import datetime
from typing import Tuple

from ..extensions import db
from ..models import Import, Transaction
from .rules import apply_rules_to_description

def import_simple_csv(file_storage, user_id: int) -> Tuple[int, int]:
    """
    Expects columns: Date (YYYY-MM-DD), Description, Amount
    Returns (added, skipped)
    """
    imp = Import(user_id=user_id, source="csv", filename=getattr(file_storage, "filename", None))
    db.session.add(imp)
    db.session.flush()  # get imp.id without committing yet

    reader = csv.DictReader(TextIOWrapper(file_storage, encoding="utf-8"))

    added = 0
    skipped = 0

    for row in reader:
        try:
            posted_date = datetime.strptime(row["Date"], "%Y-%m-%d").date()
            description = row["Description"].strip()
            amount = Decimal(row["Amount"])

            dedupe_hash = Transaction.make_dedupe_hash(user_id, posted_date, amount, description)

            if Transaction.query.filter_by(dedupe_hash=dedupe_hash).first():
                skipped += 1
                continue

            merchant, category = apply_rules_to_description(user_id, description)

            tx = Transaction(
                user_id=user_id,
                import_id=imp.id,
                posted_date=posted_date,
                description_raw=description,
                amount=amount,
                currency="USD",
                merchant=merchant,
                category=category,
                dedupe_hash=dedupe_hash
            )
            db.session.add(tx)
            added += 1

        except Exception:
            skipped += 1

    db.session.commit()
    return added, skipped