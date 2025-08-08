from flask import request, jsonify, Blueprint
from flask.views import MethodView
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError

from app.models import Template
from app.schemas.template_schema import TemplateSchema
from app.extensions import db

templates_bp = Blueprint('templates', __name__)
template_schema = TemplateSchema()
templates_schema = TemplateSchema(many=True)

class TemplateAPI(MethodView):
    decorators = [jwt_required()]

    def get(self, template_id=None):
        current_user_id = get_jwt_identity()
        if template_id is None:
            templates = Template.query.filter_by(user_id=current_user_id).all()
            return jsonify(templates_schema.dump(templates)), 200
        else:
            template = Template.query.get_or_404(template_id)
            if template.user_id != current_user_id:
                return jsonify({"msg": "Permission denied"}), 403
            return jsonify(template_schema.dump(template)), 200

    def post(self):
        current_user_id = get_jwt_identity()
        json_data = request.get_json()
        try:
            data = template_schema.load(json_data)
        except ValidationError as err:
            return jsonify(err.messages), 422
        
        new_template = Template(name=data.name, html_content=data.html_content, user_id=current_user_id)
        db.session.add(new_template)
        db.session.commit()
        return jsonify(template_schema.dump(new_template)), 201

template_view = TemplateAPI.as_view('template_api')
templates_bp.add_url_rule('/templates', view_func=template_view, methods=['GET', 'POST'])
templates_bp.add_url_rule('/templates/<int:template_id>', view_func=template_view, methods=['GET'])
