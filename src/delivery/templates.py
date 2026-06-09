from typing import List, Dict

class ReportTemplates:
    @staticmethod
    def render_plain_text_report(insights: List[Dict]) -> str:
        lines = []
        for insight in insights:
            lines.append(f"Theme: {insight.get('theme', 'Unknown')} (Based on {insight.get('review_count', 0)} reviews)")
            lines.append("-" * 40)
            lines.append("Quotes:")
            for quote in insight.get('quotes', []):
                lines.append(f"  - \"{quote}\"")
            lines.append("\nActionable Ideas:")
            for idea in insight.get('actionable_ideas', []):
                lines.append(f"  * {idea}")
            lines.append("\n" + "="*50 + "\n")
        return "\n".join(lines)

    @staticmethod
    def render_html_email(insights: List[Dict], week_heading: str, doc_link: str) -> str:
        html = f"<h2>{week_heading} Summary</h2>"
        html += "<p>Here are the top themes from this week's Play Store reviews:</p>"
        html += "<ul>"
        for insight in insights:
            html += f"<li><b>{insight.get('theme', 'Unknown')}</b> ({insight.get('review_count', 0)} reviews)</li>"
        html += "</ul>"
        html += f"<p><a href='{doc_link}'>Click here to view the full report with quotes and actionable ideas.</a></p>"
        html += "<p>Best,<br>Review Pulse Bot</p>"
        return html
