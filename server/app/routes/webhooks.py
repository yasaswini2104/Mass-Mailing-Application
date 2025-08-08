from flask import request, jsonify, Blueprint, current_app
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadTimeSignature
from app.models import Contact, User
from app.extensions import db

webhooks_bp = Blueprint('webhooks', __name__)

# --- Unsubscribe Logic ---
def get_unsubscribe_serializer():
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'])

@webhooks_bp.route('/unsubscribe/<token>', methods=['GET'])
def unsubscribe(token):
    s = get_unsubscribe_serializer()
    try:
        # The token is valid for 1 year
        contact_id = s.loads(token, salt='email-unsubscribe', max_age=31536000)
    except SignatureExpired:
        return "<h1>Unsubscribe link has expired.</h1>", 400
    except BadTimeSignature:
        return "<h1>Invalid unsubscribe link.</h1>", 400
    
    contact = Contact.query.get(contact_id)
    if contact:
        contact.is_subscribed = False
        db.session.commit()
    
    return "<h1>You have been successfully unsubscribed.</h1>", 200

# --- ESP Webhook Handler ---
@webhooks_bp.route('/esp-webhook', methods=['POST'])
def esp_webhook():
    # In a real app, you would verify a signature or secret key from the ESP
    # For example:
    # esp_signature = request.headers.get('X-SendGrid-Signature')
    # if not verify_signature(esp_signature, request.get_data()):
    #     return jsonify({"status": "unauthorized"}), 401
    
    events = request.get_json()
    print(f"Received webhook with {len(events)} events.")

    for event in events:
        event_type = event.get('event')
        email = event.get('email')

        if not email:
            continue

        contact = Contact.query.filter_by(email=email).first()
        if not contact:
            continue

        if event_type in ['bounce', 'spamreport', 'unsubscribe']:
            contact.is_subscribed = False
            print(f"Unsubscribing {email} due to '{event_type}' event.")
        
    db.session.commit()
    
    return jsonify({"status": "received"}), 200
