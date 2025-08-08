import time

def send_single_email(recipient_email, subject, body):
    """
    Simulates sending a single email via an external service like SendGrid.
    In a real application, this would contain the API call logic.
    """
    print(f"--- Sending email ---")
    print(f"To: {recipient_email}")
    print(f"Subject: {subject}")
    print(f"Body: {body[:50]}...") # Print first 50 chars of body
    print(f"---------------------")
    time.sleep(0.2) # Simulate network latency of an API call
    return True # Simulate successful sending

def send_batch_emails(recipients, subject, body_template):
    """
    Simulates sending emails in a batch. This is more efficient.
    Most ESPs have a batch sending endpoint.
    """
    print(f"--- Sending BATCH of {len(recipients)} emails ---")
    print(f"Subject: {subject}")
    # In a real app, you would format a single API call with all recipient data
    for recipient in recipients:
        # Personalize the body for each recipient
        personalized_body = body_template.replace('{{first_name}}', recipient.get('first_name', ''))
        print(f"  - Queuing for: {recipient['email']}")
    
    print(f"------------------------------------")
    time.sleep(1) # Simulate a single, larger API call
    return True