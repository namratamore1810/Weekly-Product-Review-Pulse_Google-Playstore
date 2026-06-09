import os
import json
import logging
from src.storage.local_store import LocalStore
from src.analysis.clusterer import ReviewClusterer
from src.analysis.summarizer import GroqSummarizer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_phase_2():
    logger.info("--- Starting Phase 2: Reasoning & Analysis ---")
    
    # 1. Load Normalized Reviews
    store = LocalStore(data_dir="data")
    sanitized_reviews = store.load_reviews_from_json("normalized_reviews.json")
    
    if not sanitized_reviews:
        logger.error("No sanitized reviews found! Please run phase 1 first.")
        return
        
    logger.info(f"Loaded {len(sanitized_reviews)} sanitized reviews.")
    
    # 2. Cluster Reviews
    clusterer = ReviewClusterer()
    clustered_df = clusterer.cluster_reviews(sanitized_reviews)
    
    if clustered_df.empty:
        logger.error("Clustering failed or returned empty.")
        return
        
    # Save the clustered dataframe just in case we need to debug
    clustered_df.to_json("data/clustered_reviews.json", orient="records", indent=4)
    
    # 3. Summarize with Groq LLM
    summarizer = GroqSummarizer()
    insights = summarizer.process_all_clusters(clustered_df)
    
    # 4. Output final JSON
    output_path = os.path.join("data", "weekly_insights.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(insights, f, indent=4, ensure_ascii=False)
        
    logger.info(f"Phase 2 complete! Generated {len(insights)} themes. Insights saved to {output_path}")

if __name__ == "__main__":
    run_phase_2()
