import os
import base64
import email
from datetime import datetime
from google.auth.transport.requests import Request
import ssl
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import re

class GmailClient:
    SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
    
    def __init__(self, credentials_file, token_file):
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Gmail API"""
        # Fix SSL context for older Python versions
        try:
            ssl_context = ssl.create_default_context()
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE
        except:
            pass
            
        creds = None
        
        # Load existing token
        if os.path.exists(self.token_file):
            creds = Credentials.from_authorized_user_file(self.token_file, self.SCOPES)
        
        # If no valid credentials, get new ones
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, self.SCOPES)
                creds = flow.run_local_server(port=0)
            
            # Save credentials for next run
            with open(self.token_file, 'w') as token:
                token.write(creds.to_json())
        
        self.service = build('gmail', 'v1', credentials=creds)
    
    def search_emails(self, query='', max_results=100):
        """Search for emails matching the query"""
        try:
            results = self.service.users().messages().list(
                userId='me', 
                q=query, 
                maxResults=max_results
            ).execute()
            
            messages = results.get('messages', [])
            return messages
        except HttpError as error:
            print(f'An error occurred: {error}')
            return []
    
    def get_email_content(self, message_id):
        """Get the full content of an email"""
        try:
            message = self.service.users().messages().get(
                userId='me', 
                id=message_id,
                format='full'
            ).execute()
            
            return self._parse_email(message)
        except HttpError as error:
            print(f'An error occurred: {error}')
            return None
    
    def _parse_email(self, message):
        """Parse email content and extract relevant information"""
        payload = message['payload']
        headers = payload.get('headers', [])
        
        # Extract basic info
        subject = next((h['value'] for h in headers if h['name'] == 'Subject'), '')
        sender = next((h['value'] for h in headers if h['name'] == 'From'), '')
        date = next((h['value'] for h in headers if h['name'] == 'Date'), '')
        
        # Parse date
        try:
            # Parse RFC 2822 date format
            from email.utils import parsedate_to_datetime
            parsed_date = parsedate_to_datetime(date)
        except:
            parsed_date = datetime.now()
        
        # Extract attachments (PDFs)
        attachments = self._extract_attachments(payload)
        
        return {
            'id': message['id'],
            'subject': subject,
            'sender': sender,
            'date': parsed_date,
            'attachments': attachments,
            'raw_message': message
        }
    
    def _extract_attachments(self, payload):
        """Extract PDF attachments from email"""
        attachments = []
        
        if 'parts' in payload:
            for part in payload['parts']:
                if part.get('filename', '').lower().endswith('.pdf'):
                    attachment_id = part['body'].get('attachmentId')
                    if attachment_id:
                        attachments.append({
                            'filename': part['filename'],
                            'attachment_id': attachment_id,
                            'mime_type': part['mimeType']
                        })
        
        return attachments
    
    def download_attachment(self, message_id, attachment_id):
        """Download a specific attachment"""
        try:
            attachment = self.service.users().messages().attachments().get(
                userId='me',
                messageId=message_id,
                id=attachment_id
            ).execute()
            
            file_data = base64.urlsafe_b64decode(attachment['data'])
            return file_data
        except HttpError as error:
            print(f'An error occurred downloading attachment: {error}')
            return None
    
    def get_mercadona_tickets(self, days_back=30):
        """Get Mercadona ticket emails from the last N days"""
        # Search for emails from Mercadona (broader search)
        query = f'from:mercadona newer_than:{days_back}d'
        
        messages = self.search_emails(query, max_results=50)
        tickets = []
        
        for message in messages:
            email_content = self.get_email_content(message['id'])
            if email_content and email_content['attachments']:
                tickets.append(email_content)
        
        return tickets

