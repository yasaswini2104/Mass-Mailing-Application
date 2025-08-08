from app.extensions import ma
from app.models import ContactList

class ListSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = ContactList
        load_instance = True
        include_fk = True # Include foreign keys in the schema

    # Make id and created_at read-only (dump_only)
    id = ma.auto_field(dump_only=True)
    created_at = ma.auto_field(dump_only=True)
    # user_id is set from the JWT, not from user input, so it's load_only
    user_id = ma.auto_field(load_only=True)
