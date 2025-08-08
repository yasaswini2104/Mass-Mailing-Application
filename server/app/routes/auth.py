from flask import request, jsonify, Blueprint
from flask.views import MethodView
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt, get_jwt_identity
import re

from app.extensions import db, limiter
from app.models import User
from app.blocklist import add_to_blocklist
from app.config import Config

auth_bp = Blueprint('auth', __name__)

def validate_password(password):
    """Validates password complexity."""
    if len(password) < 12:
        return False, "Password must be at least 12 characters long."
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain an uppercase letter."
    if not re.search(r"[a-z]", password):
        return False, "Password must contain a lowercase letter."
    if not re.search(r"[0-9]", password):
        return False, "Password must contain a number."
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False, "Password must contain a special character."
    return True, ""

class RegisterAPI(MethodView):
    decorators = [limiter.limit("10 per hour")]
    def post(self):
        data = request.get_json()
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')

        if not all([username, email, password]):
            return jsonify({"msg": "Missing username, email, or password"}), 400

        if User.query.filter((User.username == username) | (User.email == email)).first():
            return jsonify({"msg": "Username or email already exists"}), 409

        is_valid, msg = validate_password(password)
        if not is_valid:
            return jsonify({"msg": msg}), 400

        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        return jsonify({"msg": "User created successfully. Please verify your email."}), 201

class LoginAPI(MethodView):
    decorators = [limiter.limit("5 per minute")]

    def post(self):
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')

        if not email or not password:
            return jsonify({"msg": "Missing email or password"}), 400

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            access_token = create_access_token(identity=user.id, fresh=True)
            refresh_token = create_refresh_token(identity=user.id)
            return jsonify(access_token=access_token, refresh_token=refresh_token), 200
        
        return jsonify({"msg": "Invalid credentials"}), 401

class LogoutAPI(MethodView):
    @jwt_required()
    def post(self):
        jti = get_jwt()["jti"]
        add_to_blocklist(jti, Config.JWT_ACCESS_TOKEN_EXPIRES)
        return jsonify(msg="Access token has been revoked"), 200

class RefreshTokenAPI(MethodView):
    @jwt_required(refresh=True)
    def post(self):
        identity = get_jwt_identity()
        access_token = create_access_token(identity=identity, fresh=False)
        return jsonify(access_token=access_token), 200

auth_bp.add_url_rule('/register', view_func=RegisterAPI.as_view('register_api'))
auth_bp.add_url_rule('/login', view_func=LoginAPI.as_view('login_api'))
auth_bp.add_url_rule('/logout', view_func=LogoutAPI.as_view('logout_api'))
auth_bp.add_url_rule('/refresh', view_func=RefreshTokenAPI.as_view('refresh_api'))
