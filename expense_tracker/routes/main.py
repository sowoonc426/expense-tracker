from decimal import Decimal
from datetime import date

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from ..extensions import db
from ..models import Transaction, Rule
from ..services.rules import infer_pattern
from ..services.import_csv import import_simple_csv

bp = Blueprint("main", __name__)

@bp.route("/")
def home():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    return redirect(url_for("auth.login"))

@bp.route("/dashboard")
@login_required
def dashboard():
    return """
    <h1>Dashboard</h1>
    <ul>
      <li><a href="/transactions">Transactions</a></li>
      <li><a href="/upload">Upload CSV</a></li>
      <li><a href="/rules">Rules</a></li>
      <li><a href="/logout">Logout</a></li>
    </ul>
    """

@bp.route("/transactions")
@login_required
def transactions():
    txs = (
        Transaction.query
        .filter_by(user_id=current_user.id)
        .order_by(Transaction.posted_date.desc())
        .all()
    )
    return render_template("transactions.html", transactions=txs)

@bp.route("/transactions/<int:tx_id>/update-category", methods=["POST"])
@login_required
def update_category(tx_id):
    tx = Transaction.query.filter_by(id=tx_id, user_id=current_user.id).first_or_404()

    new_category = request.form.get("category", "").strip()
    create_rule = request.form.get("create_rule") == "on"

    if new_category:
        tx.category = new_category

        if create_rule:
            pattern = infer_pattern(tx.description_raw)

            existing = Rule.query.filter_by(
                user_id=current_user.id,
                pattern=pattern,
                category=new_category
            ).first()

            if not existing:
                db.session.add(Rule(
                    user_id=current_user.id,
                    pattern=pattern,
                    category=new_category,
                    priority=0
                ))

        db.session.commit()

    return redirect(url_for("main.transactions"))

@bp.route("/upload", methods=["GET", "POST"])
@login_required
def upload():
    if request.method == "POST":
        file = request.files.get("file")
        if not file:
            flash("No file uploaded.")
            return redirect(url_for("main.upload"))

        added, skipped = import_simple_csv(file, current_user.id)
        flash(f"Upload complete: {added} added, {skipped} skipped.")
        return redirect(url_for("main.transactions"))

    return render_template("upload.html")

@bp.route("/rules", methods=["GET", "POST"])
@login_required
def rules():
    if request.method == "POST":
        pattern = request.form.get("pattern", "").strip()
        category = request.form.get("category", "").strip()
        merchant = request.form.get("merchant", "").strip()
        priority = request.form.get("priority", "0").strip()

        if not pattern or not category:
            flash("Pattern and category are required.")
            return redirect(url_for("main.rules"))

        try:
            priority_int = int(priority)
        except ValueError:
            priority_int = 0

        existing = Rule.query.filter_by(
            user_id=current_user.id,
            pattern=pattern,
            category=category
        ).first()

        if existing:
            flash("That rule already exists.")
            return redirect(url_for("main.rules"))

        db.session.add(Rule(
            user_id=current_user.id,
            pattern=pattern,
            category=category,
            merchant=merchant if merchant else None,
            priority=priority_int
        ))
        db.session.commit()

        flash("Rule added.")
        return redirect(url_for("main.rules"))

    rules_list = (
        Rule.query
        .filter_by(user_id=current_user.id)
        .order_by(Rule.priority.desc(), Rule.id.desc())
        .all()
    )
    return render_template("rules.html", rules=rules_list)

@bp.route("/rules/apply-existing")
@login_required
def apply_rules_existing():
    # keep your existing feature later if you want; safe to leave as-is
    flash("Apply-existing endpoint can be re-added here if you want.")
    return redirect(url_for("main.rules"))

@bp.route("/rules/<int:rule_id>/delete", methods=["POST"])
@login_required
def delete_rule(rule_id):
    rule = Rule.query.filter_by(id=rule_id, user_id=current_user.id).first_or_404()
    db.session.delete(rule)
    db.session.commit()
    flash("Rule deleted.")
    return redirect(url_for("main.rules"))

@bp.route("/rules/<int:rule_id>/edit", methods=["POST"])
@login_required
def edit_rule(rule_id):
    rule = Rule.query.filter_by(id=rule_id, user_id=current_user.id).first_or_404()

    pattern = request.form.get("pattern", "").strip()
    category = request.form.get("category", "").strip()
    merchant = request.form.get("merchant", "").strip()
    priority = request.form.get("priority", "0")

    if not pattern or not category:
        flash("Pattern and category are required.")
        return redirect(url_for("main.rules"))

    rule.pattern = pattern
    rule.category = category
    rule.merchant = merchant if merchant else None
    rule.priority = int(priority)

    db.session.commit()
    flash("Rule updated.")
    return redirect(url_for("main.rules"))

# optional debug
@bp.route("/debug/add-one")
@login_required
def add_one():
    tx = Transaction(
        user_id=current_user.id,
        posted_date=date.today(),
        description_raw="Test transaction",
        amount=Decimal("-12.34"),
        currency="USD",
        merchant="Test",
        category="Testing",
        dedupe_hash=Transaction.make_dedupe_hash(current_user.id, date.today(), Decimal("-12.34"), "Test transaction")
    )
    db.session.add(tx)
    db.session.commit()
    return "Added 1 test transaction"