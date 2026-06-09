import re

class PIIScrubber:
    """
    A basic regex-based PII scrubber to mask sensitive information
    from raw review text before further processing.
    """
    
    # Regex patterns for common PII
    EMAIL_REGEX = re.compile(r'[\w\.-]+@[\w\.-]+\.\w+')
    # Matches basic phone number formats (with or without country code)
    PHONE_REGEX = re.compile(r'(\+\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}')
    
    @classmethod
    def sanitize(cls, text: str) -> str:
        if not text:
            return text
            
        # Mask emails
        sanitized_text = cls.EMAIL_REGEX.sub('[EMAIL_REMOVED]', text)
        
        # Mask phone numbers
        sanitized_text = cls.PHONE_REGEX.sub('[PHONE_REMOVED]', sanitized_text)
        
        return sanitized_text
