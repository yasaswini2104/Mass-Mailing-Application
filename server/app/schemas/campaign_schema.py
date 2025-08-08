from app.extensions import ma
from app.models import Campaign

class CampaignSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Campaign
        load_instance = True
        include_fk = True
    
    id = ma.auto_field(dump_only=True)
    created_at = ma.auto_field(dump_only=True)
    status = ma.auto_field(dump_only=True) # Status is managed by the system
    user_id = ma.auto_field(load_only=True)
    name = ma.auto_field(required=True)
    subject = ma.auto_field(required=True)
    template_id = ma.auto_field(required=True)
    list_id = ma.auto_field(required=True)
