import os
from src.ingestion.play_store import PlayStoreIngestor
from src.ingestion.pii_scrubber import PIIScrubber
from src.ingestion.normalizer import ReviewNormalizer
from src.storage.local_store import LocalStore
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_phase_1():
    logger.info("--- Starting Phase 1: Data Ingestion & Sanitization ---")
    
    # 1. Fetch Reviews
    ingestor = PlayStoreIngestor()
    raw_reviews = ingestor.fetch_recent_reviews()
    
    if not raw_reviews:
        logger.warning("No reviews fetched. Exiting Phase 1.")
        return
        
    logger.info(f"Fetched {len(raw_reviews)} raw reviews.")
    
    # 2. Setup Local Storage
    store = LocalStore(data_dir="data")
    
    # Save raw reviews for backup/inspection
    store.save_reviews_to_json(raw_reviews, "raw_reviews.json")
    
    # 3. Sanitize Reviews
    logger.info("Sanitizing reviews...")
    sanitized_reviews = []
    
    for review in raw_reviews:
        # Create a copy so we don't mutate the raw list if we reuse it
        safe_review = dict(review)
        
        # PII scrub the content
        original_text = safe_review.get('content', '')
        if original_text:
            safe_review['content'] = PIIScrubber.sanitize(original_text)
            
        sanitized_reviews.append(safe_review)
        
    # 4. Save Sanitized Reviews (Full, just PII scrubbed)
    store.save_reviews_to_json(sanitized_reviews, "sanitized_reviews.json")
    
    # 5. Normalize Reviews (Filter short/emoji/non-English, remove unneeded keys)
    logger.info("Normalizing reviews...")
    normalized_reviews = ReviewNormalizer.normalize(sanitized_reviews)
    store.save_reviews_to_json(normalized_reviews, "normalized_reviews.json")
    
    logger.info("--- Phase 1 Completed Successfully ---")

if __name__ == "__main__":
    run_phase_1()
