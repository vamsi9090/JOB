"""
Application Tracker V2 - Enhanced tracking with history intelligence
"""
import pandas as pd
import os
from datetime import datetime
from typing import Dict, List, Optional

class ApplicationTracker:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.csv_path = os.path.join(data_dir, "applications.csv")
        self.excel_path = os.path.join(data_dir, "applications.xlsx")
        self.seen_jobs_path = os.path.join(data_dir, "seen_jobs.txt")
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        """Create tracking files if they don't exist"""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

        if not os.path.exists(self.csv_path):
            df = pd.DataFrame(columns=[
                'Date Applied',
                'Company',
                'Job Title',
                'Location',
                'Job URL',
                'Match Score',
                'ATS Score',
                'Status',
                'Tailored Resume Path',
                'Notes',
                'Source',
                'Applied Via',
                'Follow Up Date',
                'H1B Sponsorship'
            ])
            df.to_csv(self.csv_path, index=False)

        if not os.path.exists(self.seen_jobs_path):
            with open(self.seen_jobs_path, 'w') as f:
                f.write("# Previously seen jobs (title|company|location)\n")

    def add_application(self, job: Dict, match_score: float, ats_score: float, 
                       resume_path: str, status: str = "Ready to Apply",
                       h1b_status: str = "Unknown"):
        """Add a new job application to tracking"""
        new_entry = {
            'Date Applied': datetime.now().strftime('%Y-%m-%d %H:%M'),
            'Company': job.get('company', 'Unknown'),
            'Job Title': job.get('title', 'Unknown'),
            'Location': job.get('location', 'Unknown'),
            'Job URL': job.get('url', ''),
            'Match Score': f"{match_score}%",
            'ATS Score': f"{ats_score}%",
            'Status': status,
            'Tailored Resume Path': resume_path,
            'Notes': '',
            'Source': job.get('source', 'Unknown'),
            'Applied Via': '',
            'Follow Up Date': '',
            'H1B Sponsorship': h1b_status
        }

        df = pd.read_csv(self.csv_path)

        # Check for duplicates
        existing = df[(df['Company'] == new_entry['Company']) & 
                     (df['Job Title'] == new_entry['Job Title'])]

        if not existing.empty:
            return None  # Already tracked

        df = pd.concat([df, pd.DataFrame([new_entry])], ignore_index=True)
        df.to_csv(self.csv_path, index=False)

        # Update Excel
        self._update_excel(df)

        # Mark as seen
        self._mark_seen(job)

        return new_entry

    def _update_excel(self, df):
        """Update Excel file with formatting"""
        try:
            with pd.ExcelWriter(self.excel_path, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Applications')

                workbook = writer.book
                worksheet = writer.sheets['Applications']

                # Adjust column widths
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if cell.value:
                                max_length = max(max_length, len(str(cell.value)))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width

        except Exception as e:
            print(f"Excel update warning: {e}")

    def _mark_seen(self, job: Dict):
        """Mark job as seen to avoid duplicates in future runs"""
        signature = f"{job.get('title', '')}|{job.get('company', '')}|{job.get('location', '')}\n"
        with open(self.seen_jobs_path, 'a') as f:
            f.write(signature)

    def is_seen(self, job: Dict) -> bool:
        """Check if job was seen in previous runs"""
        if not os.path.exists(self.seen_jobs_path):
            return False

        signature = f"{job.get('title', '')}|{job.get('company', '')}|{job.get('location', '')}"

        with open(self.seen_jobs_path, 'r') as f:
            seen = f.read()

        return signature in seen

    def get_applications(self, status: str = None) -> pd.DataFrame:
        """Get all applications or filter by status"""
        df = pd.read_csv(self.csv_path)
        if status:
            df = df[df['Status'] == status]
        return df

    def update_status(self, company: str, job_title: str, new_status: str, notes: str = ""):
        """Update application status"""
        df = pd.read_csv(self.csv_path)
        mask = (df['Company'] == company) & (df['Job Title'] == job_title)

        if mask.any():
            df.loc[mask, 'Status'] = new_status
            if notes:
                current_notes = df.loc[mask, 'Notes'].iloc[0]
                df.loc[mask, 'Notes'] = f"{current_notes} | {notes}" if current_notes else notes
            df.to_csv(self.csv_path, index=False)
            self._update_excel(df)
            return True
        return False

    def get_stats(self) -> Dict:
        """Get application statistics"""
        df = pd.read_csv(self.csv_path)

        if df.empty:
            return {
                'total': 0,
                'applied': 0,
                'interviewing': 0,
                'offers': 0,
                'rejected': 0,
                'avg_match_score': 0,
                'ready_to_apply': 0
            }

        return {
            'total': len(df),
            'applied': len(df[df['Status'] == 'Applied']),
            'interviewing': len(df[df['Status'].str.contains('Interview', na=False)]),
            'offers': len(df[df['Status'].str.contains('Offer', na=False)]),
            'rejected': len(df[df['Status'].str.contains('Reject', na=False)]),
            'ready_to_apply': len(df[df['Status'] == 'Ready to Apply']),
            'avg_match_score': df['Match Score'].str.replace('%', '').astype(float).mean()
        }

    def get_rejection_history(self) -> List[Dict]:
        """Get list of companies that previously rejected"""
        df = pd.read_csv(self.csv_path)
        rejected = df[df['Status'].str.contains('Reject', na=False)]
        return rejected[['Company', 'Job Title', 'Date Applied']].to_dict('records')
