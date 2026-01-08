from expense_tracker.extensions import db
from expense_tracker.models import Rule

def test_rule_unique_constraint(app, user):
    # Insert first rule
    r1 = Rule(user_id=user.id, pattern="SPOTIFY", category="Entertainment", priority=0)
    db.session.add(r1)
    db.session.commit()

    # Insert duplicate (same user_id, pattern, category)
    r2 = Rule(user_id=user.id, pattern="SPOTIFY", category="Entertainment", priority=0)
    db.session.add(r2)

    # Should fail on commit because of UniqueConstraint
    import sqlalchemy.exc
    try:
        db.session.commit()
        assert False, "Expected IntegrityError"
    except sqlalchemy.exc.IntegrityError:
        db.session.rollback()
