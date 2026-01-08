import io
from werkzeug.datastructures import FileStorage

from expense_tracker.services.import_csv import import_simple_csv
from expense_tracker.models import Transaction

def test_import_adds_transactions(app, user):
    csv_content = """Date,Description,Amount
2026-01-01,SPOTIFY,-10.99
2026-01-02,UBER,-12.34
"""
    f = FileStorage(
        stream=io.BytesIO(csv_content.encode("utf-8")),
        filename="test.csv",
        content_type="text/csv",
    )

    added, skipped = import_simple_csv(f, user.id)
    assert added == 2
    assert skipped == 0

    txs = Transaction.query.filter_by(user_id=user.id).all()
    assert len(txs) == 2
