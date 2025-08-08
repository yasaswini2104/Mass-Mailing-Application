from flask import request, jsonify, Blueprint
from flask.views import MethodView
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError
import os
from werkzeug.utils import secure_filename

from app.models import Contact, ContactList
from app.schemas.contact_schema import ContactSchema
from app.extensions import db

contacts_bp = Blueprint('contacts', __name__)
# ... (schema definitions remain the same) ...
contact_schema = ContactSchema()
contacts_schema = ContactSchema(many=True)

class ContactImportAPI(MethodView):
    decorators = [jwt_required()]

    def post(self, list_id):
        current_user_id = get_jwt_identity()
        contact_list = ContactList.query.get_or_404(list_id)
        # CRITICAL: Ownership Check
        if contact_list.user_id != current_user_id:
            return jsonify({"msg": "Permission denied"}), 403

        if 'file' not in request.files:
            return jsonify({"msg": "No file part"}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"msg": "No selected file"}), 400

        if file and file.filename.endswith('.csv'):
            filename = secure_filename(file.filename)
            # Create a temporary directory to store uploaded files
            upload_folder = os.path.join(os.getcwd(), 'tmp_uploads')
            os.makedirs(upload_folder, exist_ok=True)
            file_path = os.path.join(upload_folder, filename)
            file.save(file_path)

            # Import here to avoid circular import
            from app.tasks.email_tasks import process_csv_import_task
            process_csv_import_task.delay(file_path, list_id)

            return jsonify({"msg": "File uploaded and is being processed."}), 202
        
        return jsonify({"msg": "Invalid file type. Please upload a CSV."}), 400

class ContactAPI(MethodView):
    # ... (GET and POST methods for single contact remain the same) ...
    decorators = [jwt_required()]

    def get(self, list_id):
        current_user_id = get_jwt_identity()
        contact_list = ContactList.query.get_or_404(list_id)
        if contact_list.user_id != current_user_id:
            return jsonify({"msg": "Permission denied"}), 403
        
        contacts = contact_list.contacts.all()
        return jsonify(contacts_schema.dump(contacts)), 200

    def post(self, list_id):
        current_user_id = get_jwt_identity()
        contact_list = ContactList.query.get_or_404(list_id)
        if contact_list.user_id != current_user_id:
            return jsonify({"msg": "Permission denied"}), 403

        json_data = request.get_json()
        if not json_data:
            return jsonify({"msg": "No input data provided"}), 400
            
        try:
            data = contact_schema.load(json_data)
        except ValidationError as err:
            return jsonify(err.messages), 422
        
        new_contact = Contact(
            email=data.email,
            first_name=data.first_name,
            last_name=data.last_name,
            list_id=list_id
        )
        db.session.add(new_contact)
        db.session.commit()
        
        return jsonify(contact_schema.dump(new_contact)), 201

# Registering the routes
contact_view = ContactAPI.as_view('contact_api')
contacts_bp.add_url_rule('/lists/<int:list_id>/contacts', view_func=contact_view, methods=['GET', 'POST'])
# Add the new import route
contacts_bp.add_url_rule('/lists/<int:list_id>/contacts/import', view_func=ContactImportAPI.as_view('contact_import_api'), methods=['POST'])

