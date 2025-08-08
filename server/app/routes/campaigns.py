from flask import request, jsonify, Blueprint
from flask.views import MethodView
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError

from app.models import Campaign, ContactList, Template
from app.schemas.campaign_schema import CampaignSchema
from app.extensions import db

campaigns_bp = Blueprint('campaigns', __name__)
# ... (schema definitions remain the same) ...
campaign_schema = CampaignSchema()
campaigns_schema = CampaignSchema(many=True)

class CampaignSendAPI(MethodView):
    decorators = [jwt_required()]

    def post(self, campaign_id):
        current_user_id = get_jwt_identity()
        campaign = Campaign.query.get_or_404(campaign_id)

        # CRITICAL: Ownership Check
        if campaign.user_id != current_user_id:
            return jsonify({"msg": "Permission denied"}), 403
        
        if campaign.status not in ['Draft', 'Sent']: # Prevent re-sending a queued/sending campaign
             return jsonify({"msg": f"Campaign is already in '{campaign.status}' state."}), 409

        # Import here to avoid circular import
        from app.tasks.email_tasks import send_bulk_emails_task
        send_bulk_emails_task.delay(campaign.id)
        # -----------------------

        # Update status to 'Queued'
        campaign.status = 'Queued'
        db.session.commit()

        return jsonify({"msg": "Campaign has been queued for sending."}), 202

class CampaignAPI(MethodView):
    # ... (GET and POST methods remain exactly the same) ...
    decorators = [jwt_required()]

    def get(self, campaign_id=None):
        current_user_id = get_jwt_identity()
        if campaign_id is None:
            campaigns = Campaign.query.filter_by(user_id=current_user_id).all()
            return jsonify(campaigns_schema.dump(campaigns)), 200
        else:
            campaign = Campaign.query.get_or_404(campaign_id)
            if campaign.user_id != current_user_id:
                return jsonify({"msg": "Permission denied"}), 403
            return jsonify(campaign_schema.dump(campaign)), 200

    def post(self):
        current_user_id = get_jwt_identity()
        json_data = request.get_json()
        try:
            data = campaign_schema.load(json_data)
        except ValidationError as err:
            return jsonify(err.messages), 422

        list_to_use = ContactList.query.get(data.list_id)
        template_to_use = Template.query.get(data.template_id)

        if not list_to_use or list_to_use.user_id != current_user_id:
            return jsonify({"msg": "Contact list not found or permission denied"}), 404
        
        if not template_to_use or template_to_use.user_id != current_user_id:
            return jsonify({"msg": "Template not found or permission denied"}), 404

        new_campaign = Campaign(
            name=data.name,
            subject=data.subject,
            user_id=current_user_id,
            list_id=data.list_id,
            template_id=data.template_id
        )
        db.session.add(new_campaign)
        db.session.commit()
        return jsonify(campaign_schema.dump(new_campaign)), 201

campaign_view = CampaignAPI.as_view('campaign_api')
campaigns_bp.add_url_rule('/campaigns', view_func=campaign_view, methods=['GET', 'POST'])
campaigns_bp.add_url_rule('/campaigns/<int:campaign_id>', view_func=campaign_view, methods=['GET'])
campaigns_bp.add_url_rule('/campaigns/<int:campaign_id>/send', view_func=CampaignSendAPI.as_view('campaign_send_api'), methods=['POST'])
