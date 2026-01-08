import hashlib
from datetime import datetime, date
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from .extensions import db

class User(db.Model, UserMixin):
    __tablename__ = "user"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    transactions = db.relationship("Transaction", backref="user", lazy=True, cascade="all, delete-orphan")
    imports = db.relationship("Import", backref="user", lazy=True, cascade="all, delete-orphan")
    rules = db.relationship("Rule", backref="user", lazy=True, cascade="all, delete-orphan")

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

class Import(db.Model):
    """One CSV upload event."""
    __tablename__ = "imports"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)

    source = db.Column(db.String(50), nullable=False, default="csv")
    filename = db.Column(db.String(255), nullable=True)
    imported_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    transactions = db.relationship("Transaction", backref="import_", lazy=True, cascade="all, delete-orphan")

class Transaction(db.Model):
    __tablename__ = "transactions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    import_id = db.Column(db.Integer, db.ForeignKey("imports.id"), nullable=True, index=True)

    posted_date = db.Column(db.Date, nullable=False, index=True)
    description_raw = db.Column(db.String(500), nullable=False)

    amount = db.Column(db.Numeric(12, 2), nullable=False)
    currency = db.Column(db.String(10), nullable=False, default="USD")

    merchant = db.Column(db.String(255), nullable=True, index=True)
    category = db.Column(db.String(100), nullable=True, index=True)

    dedupe_hash = db.Column(db.String(64), nullable=False, unique=True, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    @staticmethod
    def make_dedupe_hash(user_id: int, posted_date: date, amount, description_raw: str, account: str = "") -> str:
        normalized_desc = " ".join((description_raw or "").strip().lower().split())
        base = f"{user_id}|{posted_date.isoformat()}|{amount}|{normalized_desc}|{account}"
        return hashlib.sha256(base.encode("utf-8")).hexdigest()

class Rule(db.Model):
    __tablename__ = "rules"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)

    pattern = db.Column(db.String(100), nullable=False)   # substring or regex
    category = db.Column(db.String(100), nullable=False)
    merchant = db.Column(db.String(255), nullable=True)

    priority = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint("user_id", "pattern", "category", name="uq_rule_user_pattern_category"),
    )