from celery_worker import celery
from app.models import Campaign, Contact, ContactList, User
from app.extensions import db
from app.services import email_sender
from app.routes.webhooks import get_unsubscribe_serializer
from flask import current_app
import pandas as pd
import os
import html

@celery.task(bind=True)
def send_bulk_emails_task(self, campaign_id):
    """
    Celery task to send a campaign with robust error handling and compliance.
    """
    campaign = Campaign.query.get(campaign_id)
    if not campaign:
        print(f"[ERROR] Campaign {campaign_id} not found.")
        return

    campaign.status = 'Sending'
    db.session.commit()

    try:
        contacts = campaign.contact_list.contacts.filter_by(is_subscribed=True).all()
        template_html = campaign.template.html_content
        campaign_owner = User.query.get(campaign.user_id)
        total_contacts = len(contacts)

        if total_contacts == 0:
            print(f"[INFO] Campaign '{campaign.name}' has no subscribed contacts to send to.")
            campaign.status = 'Sent'
            db.session.commit()
            return {'status': 'Completed', 'message': 'No contacts to send.'}

        print(f"[INFO] Starting campaign '{campaign.name}' for {total_contacts} contacts.")

        s = get_unsubscribe_serializer()
        base_url = current_app.config.get('SERVER_NAME', 'http://localhost:5001')
        if not base_url.startswith("http"):
            base_url = "http://" + base_url

        for contact in contacts:
            unsubscribe_token = s.dumps(contact.id, salt='email-unsubscribe')
            unsubscribe_url = f"{base_url}/webhooks/unsubscribe/{unsubscribe_token}"
            physical_address = html.escape(campaign_owner.physical_address or "Address not provided.")

            compliance_footer = f"""
            <div style="text-align:center; font-size:12px; color:#aaa; margin-top:20px;">
                <p>{physical_address}</p>
                <p><a href="{unsubscribe_url}">Unsubscribe</a></p>
            </div>
            """

            # Replace placeholders with safe values
            first_name = html.escape(contact.first_name or '')
            personalized_body = template_html.replace('{{first_name}}', first_name)

            final_html = personalized_body + compliance_footer

            email_sender.send_single_email(
                recipient_email=contact.email,
                subject=campaign.subject,
                body=final_html
            )

        db.session.flush()
        campaign.status = 'Sent'
        db.session.commit()
        print(f"[SUCCESS] Campaign '{campaign.name}' sent successfully.")
        return {'status': 'Completed'}

    except Exception as e:
        campaign.status = 'Failed'
        db.session.commit()
        print(f"[ERROR] Failed to send campaign {campaign_id}: {e}")
        raise self.retry(exc=e, countdown=60)


@celery.task()
def process_csv_import_task(file_path, list_id):
    """
    Celery task to process a CSV file and import contacts.
    """
    print(f"[INFO] Starting CSV import for list {list_id} from file {file_path}")
    try:
        contact_list = db.session.get(ContactList, list_id)
        if not contact_list:
            print(f"[ERROR] Contact list with ID {list_id} not found. Aborting import.")
            return

        df = pd.read_csv(file_path)
        df.columns = [col.strip().lower() for col in df.columns]

        if 'email' not in df.columns:
            raise ValueError("CSV must contain an 'email' column.")

        imported_count = 0
        for _, row in df.iterrows():
            email = row['email'].strip().lower()
            if not email:
                continue

            existing = Contact.query.filter_by(email=email, list_id=list_id).first()
            if existing:
                continue  # Skip duplicates

            contact = Contact(
                email=email,
                first_name=row.get('first_name', '').strip(),
                last_name=row.get('last_name', '').strip(),
                list_id=list_id
            )
            db.session.add(contact)
            imported_count += 1

        db.session.commit()
        print(f"[SUCCESS] Imported {imported_count} contacts to list {list_id}.")

    except Exception as e:
        print(f"[ERROR] Failed to process CSV file {file_path}. Error: {e}")
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)
            print(f"[CLEANUP] Removed temporary file: {file_path}")
