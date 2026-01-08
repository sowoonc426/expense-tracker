from flask import Flask

from .config import Config
from .extensions import db, login_manager
from .models import User
from .routes import register_blueprints


def create_app(config_class=Config):
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    app.config.from_object(config_class)

    db.init_app(app)

    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    @login_manager.user_loader
    def load_user(user_id: str):
        return db.session.get(User, int(user_id))

    register_blueprints(app)

    with app.app_context():
        db.create_all()

    return app