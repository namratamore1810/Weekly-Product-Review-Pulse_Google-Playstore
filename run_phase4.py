import logging
from src.orchestration.pipeline import RunPipeline

logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    pipeline = RunPipeline()
    pipeline.run_phase4()
