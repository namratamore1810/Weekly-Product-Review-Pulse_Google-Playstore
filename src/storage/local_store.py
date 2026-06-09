# pyrefly: ignore [missing-import]
import pandas as pd
import os
import logging

logger = logging.getLogger(__name__)

class LocalStore:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

    def save_reviews_to_json(self, reviews_list: list, filename: str):
        """
        Saves a list of review dictionaries to a JSON file.
        """
        if not reviews_list:
            logger.warning("No reviews to save.")
            return
            
        filepath = os.path.join(self.data_dir, filename)
        df = pd.DataFrame(reviews_list)
        df.to_json(filepath, orient="records", indent=4)
        logger.info(f"Saved {len(reviews_list)} reviews to {filepath}")

    def load_reviews_from_json(self, filename: str) -> list:
        """
        Loads reviews from a JSON file into a list of dictionaries.
        """
        filepath = os.path.join(self.data_dir, filename)
        if not os.path.exists(filepath):
            logger.warning(f"File {filepath} does not exist.")
            return []
            
        df = pd.read_json(filepath, orient="records")
        return df.to_dict('records')
