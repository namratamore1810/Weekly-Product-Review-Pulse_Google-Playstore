from googleapiclient.discovery import build
import logging

logger = logging.getLogger(__name__)

def append_to_doc(creds, document_id: str, week_heading: str, report_content: str) -> str:
    """
    Appends a new dated section to the target Google Doc.
    Checks for idempotency to avoid duplicate sections.
    """
    service = build('docs', 'v1', credentials=creds)
    
    # 1. Fetch current document to check idempotency
    document = service.documents().get(documentId=document_id).execute()
    doc_content = document.get('body').get('content')
    
    # Simple check: if week_heading is already in the document, don't append
    for element in doc_content:
        if 'paragraph' in element:
            elements = element.get('paragraph').get('elements')
            for el in elements:
                if 'textRun' in el:
                    text = el.get('textRun').get('content')
                    if week_heading in text:
                        logger.info(f"Heading '{week_heading}' already exists. Skipping append.")
                        return f"Section '{week_heading}' already exists in the document."

    # 2. Append new section
    # Insert text at the end of the document
    requests = [
        {
            'insertText': {
                'location': {
                    'index': _get_end_index(document)
                },
                'text': f"\n{week_heading}\n{report_content}\n"
            }
        }
    ]
    
    result = service.documents().batchUpdate(
        documentId=document_id, body={'requests': requests}).execute()
    
    logger.info(f"Successfully appended '{week_heading}' to document.")
    return f"Successfully appended report to Google Doc."

def _get_end_index(document):
    # Find the end of the document
    content = document.get('body').get('content')
    return content[-1].get('endIndex') - 1 if content else 1
