import json
import logging
import pandas as pd

# pyrefly: ignore [missing-import]
from groq import Groq
import time
from src.config import config

logger = logging.getLogger(__name__)

class GroqSummarizer:
    def __init__(self):
        if not config.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is not set in the environment variables.")
        self.client = Groq(api_key=config.GROQ_API_KEY)
        self.model = "llama-3.3-70b-versatile" # Powerful, versatile model
        
    def _validate_quote(self, quote: str, original_texts: list[str]) -> bool:
        """
        STRICT EXACT-MATCH VALIDATION:
        Checks if the exact quote string exists as a substring in ANY of the original review texts.
        """
        # Clean up common LLM quoting artifacts
        clean_quote = quote.strip('"\' ')
        
        for text in original_texts:
            if clean_quote in text:
                return True
        return False

    def summarize_cluster(self, cluster_id: int, texts: list[str]) -> dict:
        """
        Sends the reviews of a single cluster to Groq to extract themes, quotes, and ideas.
        """
        logger.info(f"Summarizing cluster {cluster_id} ({len(texts)} reviews)...")
        
        # Combine reviews into a single text block
        # We cap it to avoid exceeding token limits (approx 1 token per 4 chars)
        # 12K TPM limit means we shouldn't send massive blobs.
        combined_text = "\n---\n".join(texts)
        if len(combined_text) > 25000:
            combined_text = combined_text[:25000] + "\n...[TRUNCATED]"
            
        prompt = f"""
You are an expert Product Manager analyzing a cluster of user reviews for a mobile application.
Read the following reviews and extract:
1. A concise 'Theme Name' summarizing the core issue or praise.
2. A list of exactly 1-3 'Verbatim Quotes' that best represent the theme. The quotes MUST be exact substrings from the provided text. Do not fix grammar or spelling.
3. A list of 1-3 'Actionable Ideas' for the engineering or product team to address this theme.

Respond ONLY in the following JSON format:
{{
    "theme": "string",
    "quotes": ["string", "string"],
    "actionable_ideas": ["string"]
}}

Reviews:
{combined_text}
"""
        try:
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                model=self.model,
                response_format={"type": "json_object"},
                temperature=0.1,
            )
            
            # Estimate tokens used for this request (Prompt + Completion)
            # Groq returns usage stats in the completion object
            tokens_used = 0
            if hasattr(chat_completion, 'usage') and chat_completion.usage:
                tokens_used = chat_completion.usage.total_tokens
            else:
                # Fallback estimation if usage missing: ~1 token per 4 chars
                tokens_used = len(prompt) // 4 + 200 
                
            response_content = chat_completion.choices[0].message.content
            data = json.loads(response_content)
            
            # Sometimes the LLM returns a list containing the dict
            if isinstance(data, list) and len(data) > 0:
                data = data[0]
            if not isinstance(data, dict):
                data = {}
            
            # Apply Strict Quote Validation
            validated_quotes = []
            for quote in data.get("quotes", []):
                if self._validate_quote(quote, texts):
                    validated_quotes.append(quote)
                else:
                    logger.warning(f"Discarding hallucinated quote: '{quote}'")
                    
            data["quotes"] = validated_quotes
            return data, tokens_used
            
        except Exception as e:
            logger.error(f"Error summarizing cluster {cluster_id}: {e}")
            return {"theme": f"Error Cluster {cluster_id}", "quotes": [], "actionable_ideas": []}, 0

    def process_all_clusters(self, df: pd.DataFrame) -> list[dict]:
        """
        Iterates over all clusters (ignoring noise) and summarizes them.
        """
        insights = []
        # Filter out noise cluster (-1)
        valid_clusters = df[df['cluster'] != -1]
        
        # Rate Limiting State
        requests_this_minute = 0
        tokens_this_minute = 0
        minute_start_time = time.time()
        
        for cluster_id, group in valid_clusters.groupby('cluster'):
            # 1. Enforce 30 Requests Per Minute limit (max 1 req every 2.1s)
            time.sleep(2.1)
            
            # 2. Reset minute tracker if a full minute has passed
            current_time = time.time()
            if current_time - minute_start_time >= 60:
                logger.info("Rate limit window reset.")
                requests_this_minute = 0
                tokens_this_minute = 0
                minute_start_time = current_time
                
            # 3. Check Token Limit (12K TPM) before sending
            # Leave a 2K token buffer to be safe
            if tokens_this_minute >= 10000:
                sleep_time = 60 - (current_time - minute_start_time)
                if sleep_time > 0:
                    logger.warning(f"Approaching 12K TPM limit. Sleeping for {sleep_time:.1f} seconds...")
                    time.sleep(sleep_time)
                    requests_this_minute = 0
                    tokens_this_minute = 0
                    minute_start_time = time.time()
                    
            texts = group['content'].dropna().tolist()
            if len(texts) == 0:
                continue
                
            summary, tokens_used = self.summarize_cluster(cluster_id, texts)
            
            # Update limits
            requests_this_minute += 1
            tokens_this_minute += tokens_used
            
            summary["cluster_id"] = int(cluster_id)
            summary["review_count"] = len(texts)
            insights.append(summary)
            
        return insights
