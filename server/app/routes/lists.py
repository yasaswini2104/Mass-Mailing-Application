from flask import request, jsonify, Blueprint
from flask.views import MethodView
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError

from app.models import ContactList
from app.schemas.list_schema import ListSchema
from app.extensions import db

lists_bp = Blueprint('lists', __name__)
list_schema = ListSchema()
lists_schema = ListSchema(many=True)

class ListAPI(MethodView):
    decorators = [jwt_required()]

    def get(self, list_id=None):
        current_user_id = get_jwt_identity()
        if list_id is None:
            # Get all lists for the current user
            lists = ContactList.query.filter_by(user_id=current_user_id).all()
            return jsonify(lists_schema.dump(lists)), 200
        else:
            # Get a single list
            contact_list = ContactList.query.get_or_404(list_id)
            # CRITICAL: Ownership Check
            if contact_list.user_id != current_user_id:
                return jsonify({"msg": "Permission denied"}), 403
            return jsonify(list_schema.dump(contact_list)), 200

    def post(self):
        current_user_id = get_jwt_identity()
        json_data = request.get_json()
        if not json_data:
            return jsonify({"msg": "No input data provided"}), 400
        
        try:
            # Validate and deserialize input
            data = list_schema.load(json_data)
        except ValidationError as err:
            return jsonify(err.messages), 422
        
        new_list = ContactList(name=data.name, user_id=current_user_id)
        db.session.add(new_list)
        db.session.commit()
        
        return jsonify(list_schema.dump(new_list)), 201

    def delete(self, list_id):
        current_user_id = get_jwt_identity()
        contact_list = ContactList.query.get_or_404(list_id)
        # CRITICAL: Ownership Check
        if contact_list.user_id != current_user_id:
            return jsonify({"msg": "Permission denied"}), 403
        
        db.session.delete(contact_list)
        db.session.commit()
        return jsonify({"msg": "Contact list deleted successfully"}), 200

# Registering the routes
list_view = ListAPI.as_view('list_api')
lists_bp.add_url_rule('/lists', view_func=list_view, methods=['GET', 'POST'])
lists_bp.add_url_rule('/lists/<int:list_id>', view_func=list_view, methods=['GET', 'DELETE'])
