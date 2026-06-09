import os
import json
import logging
from datetime import datetime
from src.config import config
from src.delivery.client import DeliveryClient
from src.delivery.templates import ReportTemplates

logger = logging.getLogger(__name__)

class RunPipeline:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.audit_log_path = os.path.join(self.data_dir, "audit_log.json")
        self.client = DeliveryClient()

    def get_iso_week(self) -> str:
        now = datetime.now()
        year, week, _ = now.isocalendar()
        return f"{year}-W{week:02d}"

    def has_run_for_week(self, week: str) -> bool:
        if not os.path.exists(self.audit_log_path):
            return False
        with open(self.audit_log_path, "r", encoding="utf-8") as f:
            try:
                log = json.load(f)
                return week in log
            except:
                return False

    def mark_run_for_week(self, week: str):
        log = []
        if os.path.exists(self.audit_log_path):
            with open(self.audit_log_path, "r", encoding="utf-8") as f:
                try:
                    log = json.load(f)
                except:
                    log = []
        if week not in log:
            log.append(week)
        with open(self.audit_log_path, "w", encoding="utf-8") as f:
            json.dump(log, f, indent=4)

    def run_phase4(self):
        week = self.get_iso_week()
        logger.info(f"Starting Phase 4 for {week}")
        
        if self.has_run_for_week(week):
            logger.info(f"Pipeline has already run for {week}. Skipping to ensure idempotency.")
            return

        insights_path = os.path.join(self.data_dir, "weekly_insights.json")
        if not os.path.exists(insights_path):
            logger.error("weekly_insights.json not found. Run Phase 2 first.")
            return
            
        with open(insights_path, "r", encoding="utf-8") as f:
            insights = json.load(f)

        if not insights:
            logger.warning("No insights found.")
            return

        week_heading = f"Weekly Review Insights: {week}"
        plain_text_report = ReportTemplates.render_plain_text_report(insights)
        
        doc_id = config.GOOGLE_DOC_ID
        email = config.STAKEHOLDER_EMAIL
        
        doc_success = self.client.append_to_doc(doc_id, week_heading, plain_text_report)
        if not doc_success:
            logger.error("Failed to append to doc. Stopping pipeline.")
            return
            
        doc_link = f"https://docs.google.com/document/d/{doc_id}/edit"
        html_email = ReportTemplates.render_html_email(insights, week_heading, doc_link)
        
        email_success = self.client.create_email_draft(email, f"Play Store Insights for {week}", html_email)
        
        if doc_success and email_success:
            self.mark_run_for_week(week)
            logger.info(f"Phase 4 completed successfully for {week}.")
        else:
            logger.error("Phase 4 completed with errors.")
