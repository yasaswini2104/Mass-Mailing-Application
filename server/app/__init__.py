from flask import Flask, jsonify
from .config import Config
from .extensions import db, migrate, cors, jwt, ma, limiter
from .blocklist import init_blocklist, is_blocklisted
from .middleware.rate_limiter import init_rate_limiter

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}, r"/auth/*": {"origins": "*"}})
    jwt.init_app(app)
    ma.init_app(app)
    limiter.init_app(app)
    init_blocklist(app)
    init_rate_limiter(app)

    @jwt.token_in_blocklist_loader
    def check_if_token_in_blocklist(jwt_header, jwt_payload):
        jti = jwt_payload["jti"]
        return is_blocklisted(jti)

    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        return jsonify({"description": "The token has been revoked.", "error": "token_revoked"}), 401

    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.lists import lists_bp
    from app.routes.contacts import contacts_bp
    from app.routes.templates import templates_bp
    from app.routes.campaigns import campaigns_bp
    from app.routes.webhooks import webhooks_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(webhooks_bp, url_prefix='/webhooks')
    app.register_blueprint(lists_bp, url_prefix='/api/v1')
    app.register_blueprint(contacts_bp, url_prefix='/api/v1')
    app.register_blueprint(templates_bp, url_prefix='/api/v1')
    app.register_blueprint(campaigns_bp, url_prefix='/api/v1')
    
    # Import models to ensure they are registered with SQLAlchemy
    from app.models import User, ContactList, Contact, Template, Campaign

    return app