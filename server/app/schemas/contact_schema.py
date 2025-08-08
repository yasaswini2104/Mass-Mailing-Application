from app.extensions import ma
from app.models import Contact
from marshmallow import fields

class ContactSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Contact
        load_instance = True
        include_fk = True

    id = ma.auto_field(dump_only=True)
    created_at = ma.auto_field(dump_only=True)
    email = fields.Email(required=True)
