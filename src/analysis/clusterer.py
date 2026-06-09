import logging
import pandas as pd
import numpy as np

# pyrefly: ignore [missing-import]
from sentence_transformers import SentenceTransformer
# pyrefly: ignore [missing-import]
import umap.umap_ as umap
# pyrefly: ignore [missing-import]
from sklearn.cluster import HDBSCAN

logger = logging.getLogger(__name__)

class ReviewClusterer:
    def __init__(self, model_name='all-MiniLM-L6-v2'):
        """
        Initializes the clustering engine. Uses a small, fast local embedding model by default.
        """
        logger.info(f"Loading sentence transformer model: {model_name}")
        self.embedding_model = SentenceTransformer(model_name)
        
    def cluster_reviews(self, reviews: list[dict]) -> pd.DataFrame:
        """
        Generates embeddings for a list of reviews and clusters them using UMAP and HDBSCAN.
        Returns a DataFrame with the original reviews and their assigned cluster ID.
        """
        if not reviews:
            logger.warning("No reviews provided for clustering.")
            return pd.DataFrame()
            
        df = pd.DataFrame(reviews)
        # Handle empty content
        df['content'] = df['content'].fillna("")
        
        texts = df['content'].tolist()
        logger.info(f"Generating embeddings for {len(texts)} reviews...")
        embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
        
        # We need a reasonable minimum number of samples for UMAP/HDBSCAN
        if len(texts) < 15:
            logger.warning("Very few reviews, putting them all in a single cluster.")
            df['cluster'] = 0
            return df

        # Dimensionality Reduction (UMAP)
        logger.info("Reducing dimensionality with UMAP...")
        n_neighbors = min(15, len(texts) - 1)
        umap_model = umap.UMAP(
            n_neighbors=n_neighbors,
            n_components=5,
            metric='cosine',
            random_state=42
        )
        reduced_embeddings = umap_model.fit_transform(embeddings)
        
        # Density-based Clustering (HDBSCAN from scikit-learn)
        logger.info("Clustering with HDBSCAN...")
        hdbscan_model = HDBSCAN(
            min_cluster_size=max(5, len(texts) // 50), # Adaptive min cluster size
            metric='euclidean',
            cluster_selection_method='eom'
        )
        cluster_labels = hdbscan_model.fit_predict(reduced_embeddings)
        
        df['cluster'] = cluster_labels
        
        num_clusters = len(set(cluster_labels)) - (1 if -1 in cluster_labels else 0)
        num_noise = list(cluster_labels).count(-1)
        logger.info(f"Discovered {num_clusters} clusters. {num_noise} reviews classified as noise (-1).")
        
        return df
