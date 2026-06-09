import os
import logging
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

# If modifying these scopes, delete the file token.json.
SCOPES = [
    'https://www.googleapis.com/auth/documents',
    'https://www.googleapis.com/auth/gmail.send'
]

logger = logging.getLogger(__name__)

def get_credentials(credentials_path: str = 'credentials.json', token_path: str = 'token.json') -> Credentials:
    """
    Gets valid user credentials from storage.
    If nothing is available, it initiates the OAuth2 flow to prompt the user.
    """
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first time.
    if os.path.exists(token_path):
        try:
            creds = Credentials.from_authorized_user_file(token_path, SCOPES)
        except Exception as e:
            logger.warning(f"Error loading credentials from {token_path}: {e}")

    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:
                logger.warning(f"Error refreshing credentials: {e}")
                creds = None
        
        if not creds:
            if not os.path.exists(credentials_path):
                raise FileNotFoundError(
                    f"OAuth 2.0 credentials file '{credentials_path}' not found. "
                    "Please download it from the Google Cloud Console and place it in the project root."
                )
            logger.info("Initiating OAuth 2.0 interactive login flow...")
            flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
            # Use run_local_server for interactive login
            creds = flow.run_local_server(port=0)

        # Save the credentials for the next run
        with open(token_path, 'w') as token_file:
            token_file.write(creds.to_json())
            logger.info(f"Saved new token to {token_path}")

    return creds
