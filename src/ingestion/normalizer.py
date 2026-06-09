import logging
import emoji
from langdetect import detect, DetectorFactory

# Set seed for deterministic language detection
DetectorFactory.seed = 0

logger = logging.getLogger(__name__)

class ReviewNormalizer:
    KEYS_TO_REMOVE = [
        "reviewId", "userName", "userImage", 
        "reviewCreatedVersion", "at", "replyContent", "repliedAt"
    ]

    @staticmethod
    def normalize(reviews: list[dict]) -> list[dict]:
        normalized = []
        for review in reviews:
            content = review.get("content", "")
            if not content:
                continue

            # 1. Check length (must be >= 8 words)
            words = content.split()
            if len(words) < 8:
                continue

            # 2. Check for emojis
            if emoji.emoji_count(content) > 0:
                continue

            # 3. Check for language (must be English)
            try:
                if detect(content) != 'en':
                    continue
            except Exception:
                # If langdetect fails (e.g., no text), we skip
                continue

            # 4. Remove unnecessary keys
            norm_review = dict(review)
            for key in ReviewNormalizer.KEYS_TO_REMOVE:
                norm_review.pop(key, None)

            normalized.append(norm_review)

        logger.info(f"Normalized {len(reviews)} reviews down to {len(normalized)} reviews.")
        return normalized
