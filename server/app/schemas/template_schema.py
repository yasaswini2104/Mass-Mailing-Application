from app.extensions import ma
from app.models import Template

class TemplateSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Template
        load_instance = True
        include_fk = True

    id = ma.auto_field(dump_only=True)
    created_at = ma.auto_field(dump_only=True)
    user_id = ma.auto_field(load_only=True)
    name = ma.auto_field(required=True)
    html_content = ma.auto_field(required=True)