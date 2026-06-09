# pyrefly: ignore [missing-import]
from google_play_scraper import reviews, Sort
from datetime import datetime, timedelta
import logging

from src.config import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PlayStoreIngestor:
    def __init__(self):
        self.app_id = config.APP_ID
        self.lang = config.PLAY_STORE_LANG
        self.country = config.PLAY_STORE_COUNTRY
        self.window_weeks = config.REVIEW_WINDOW_WEEKS

    def fetch_recent_reviews(self):
        """
        Fetches reviews from the Play Store and filters them based on the
        configured time window.
        """
        logger.info(f"Fetching reviews for {self.app_id} (last {self.window_weeks} weeks)")
        
        cutoff_date = datetime.now() - timedelta(weeks=self.window_weeks)
        all_fetched_reviews = []
        continuation_token = None
        
        # We fetch in batches until we hit reviews older than our cutoff date
        while True:
            result, continuation_token = reviews(
                self.app_id,
                lang=self.lang,
                country=self.country,
                sort=Sort.NEWEST,
                count=1000, # Fetch in large batches
                continuation_token=continuation_token
            )
            
            if not result:
                break
                
            for review in result:
                review_date = review.get('at')
                if review_date and review_date >= cutoff_date:
                    all_fetched_reviews.append(review)
                else:
                    # Since reviews are sorted by NEWEST, once we hit an older review, we can stop
                    logger.info(f"Hit cutoff date ({cutoff_date}). Stopping fetch.")
                    return all_fetched_reviews
            
            if not continuation_token:
                break
                
        return all_fetched_reviews
