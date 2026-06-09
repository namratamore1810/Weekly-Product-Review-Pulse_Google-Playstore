import base64
from email.message import EmailMessage
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import logging

logger = logging.getLogger(__name__)

def send_email(creds, recipient: str, subject: str, html_content: str) -> str:
    """
    Sends an email using the Gmail API.
    
    Args:
        creds: Valid Google API credentials with Gmail send scope.
        recipient: Email address of the recipient.
        subject: Subject of the email.
        html_content: HTML body of the email.
        
    Returns:
        str: Result message.
    """
    try:
        service = build('gmail', 'v1', credentials=creds)
        
        message = EmailMessage()
        message.set_content(html_content, subtype='html')
        message['To'] = recipient
        # message['From'] is automatically derived from the authenticated user
        message['Subject'] = subject
        
        # Base64url encode the message
        encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        create_message = {
            'raw': encoded_message
        }
        
        send_message = service.users().messages().send(
            userId="me", body=create_message).execute()
            
        message_id = send_message.get('id')
        logger.info(f"Successfully sent email to {recipient} (Message ID: {message_id})")
        return f"Successfully sent email. Message ID: {message_id}"
        
    except HttpError as error:
        logger.error(f"An error occurred while sending email: {error}")
        return f"Failed to send email: {error}"
