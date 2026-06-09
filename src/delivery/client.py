import requests
import logging
from src.config import config

logger = logging.getLogger(__name__)

class DeliveryClient:
    def __init__(self):
        self.base_url = config.DELIVERY_SERVER_URL.rstrip('/')
        
    def append_to_doc(self, document_id: str, week_heading: str, report_content: str) -> bool:
        url = f"{self.base_url}/append_to_doc"
        payload = {
            "doc_id": document_id,
            "content": f"\n{week_heading}\n{report_content}\n"
        }
        try:
            logger.info(f"Calling Delivery Server to append to doc {document_id}")
            response = requests.post(url, json=payload, timeout=30)
            response.raise_for_status()
            logger.info("Successfully appended to doc.")
            return True
        except Exception as e:
            logger.error(f"Failed to append to doc: {e}")
            return False

    def create_email_draft(self, recipient: str, subject: str, html_content: str) -> bool:
        url = f"{self.base_url}/create_email_draft"
        payload = {
            "to": recipient,
            "subject": subject,
            "body": html_content
        }
        try:
            logger.info(f"Calling Delivery Server to create email draft for {recipient}")
            response = requests.post(url, json=payload, timeout=30)
            response.raise_for_status()
            logger.info("Successfully created email draft.")
            return True
        except Exception as e:
            logger.error(f"Failed to create email draft: {e}")
            return False
