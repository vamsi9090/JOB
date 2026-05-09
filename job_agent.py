"""
Vamshi's Job Application Agent V3
Complete rebuild with strict US filtering, continuous application flow, 
human-like resumes, and smart retry logic.
"""
import os
import sys
import time
import webbrowser
import subprocess
from datetime import datetime
from typing import List, Dict

from config import *
from resume_parser import ResumeParser
from job_scraper import JobScraper
from ats_optimizer import ATSOptimizer
from resume_tailor import ResumeTailor
from application_tracker import ApplicationTracker

class JobApplicationAgent:
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.resume_path = os.path.join(self.base_dir, "resumes", "standard_resume.txt")
        self.tailored_dir = os.path.join(self.base_dir, "tailored_resumes")
        self.data_dir = os.path.join(self.base_dir, "data")

        os.makedirs(self.tailored_dir, exist_ok=True)
        os.makedirs(self.data_dir, exist_ok=True)

        self.scraper = JobScraper()
        self.tracker = ApplicationTracker(self.data_dir)

        self.resume_text = self._load_resume()
        self.parser = ResumeParser(self.resume_text)
        self.profile = self.parser.get_full_profile()
        self.ats_optimizer = ATSOptimizer(self.profile)
        self.resume_tailor = ResumeTailor(self.profile, CONTACT_INFO)

        # User selections
        self.selected_role = "all"
        self.selected_hours = 24
        self.selected_work_mode = "all"
        self.selected_h1b = "any"
        self.search_mode = "related"

        # Session state
        self.all_scored_jobs = []
        self.current_batch = 0
        self.jobs_per_batch = 15

    def _load_resume(self) -> str:
        """Load resume from file"""
        if not os.path.exists(self.resume_path):
            print("\n❌ ERROR: Standard resume not found!")
            print(f"   Please place your resume at: {self.resume_path}")
            print("   Creating sample resume for you...")
            self._create_sample_resume()
            sys.exit(1)

        with open(self.resume_path, 'r', encoding='utf-8') as f:
            return f.read()

    def show_header(self):
        """Display agent header"""
        print()
        print("=" * 70)
        print("   🚀 VAMSHI'S JOB APPLICATION AGENT V3")
        print("=" * 70)
        print(f"   📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        print(f"   👤 Candidate: {CONTACT_INFO['name']}")
        print(f"   💼 Experience: {self.profile['years_experience']}+ years")
        print(f"   🎯 Target: Data Analytics / Engineering Roles")
        print("=" * 70)

    def show_role_menu(self):
        """Show role selection menu"""
        print()
        print("─" * 70)
        print("   📋 SELECT JOB ROLE TO SEARCH")
        print("─" * 70)
        print()
        for key, (role_name, _) in SPECIFIC_ROLES.items():
            print(f"      {key}. {role_name}")
        print()

        choice = input("   Enter number (1-8) or press Enter for All Related: ").strip()

        if choice in SPECIFIC_ROLES:
            role_name, related_titles = SPECIFIC_ROLES[choice]
            self.selected_role = role_name

            # Ask exact vs related
            print()
            print("   Search mode:")
            print("      1. EXACT title only (strict)")
            print("      2. RELATED titles (broader)")
            mode_choice = input("   Select (1-2) or Enter for related: ").strip()

            if mode_choice == "1":
                self.search_mode = "exact"
                # Return only the exact title
                return [role_name] if role_name != "All Related Positions" else ALL_JOB_TITLES
            else:
                self.search_mode = "related"
                return related_titles
        else:
            self.selected_role = "All Related Positions"
            self.search_mode = "related"
            return ALL_JOB_TITLES

    def show_time_menu(self):
        """Show time frame selection"""
        print()
        print("─" * 70)
        print("   ⏰ SELECT TIME FRAME")
        print("   💡 Earlier = less competition = better chances")
        print("─" * 70)
        print()
        print("      1. Last 1 hour    (🔥 Fresh - least competition)")
        print("      2. Last 3 hours   (⚡ Very recent)")
        print("      3. Last 6 hours   (📅 Recent)")
        print("      4. Last 12 hours  (📅 Still good)")
        print("      5. Last 24 hours  (📅 Default)")
        print()

        choice = input("   Enter number (1-5) or press Enter for 24h: ").strip()
        time_map = {"1": 1, "2": 3, "3": 6, "4": 12, "5": 24}
        self.selected_hours = time_map.get(choice, 24)

        # Show time indicator
        if self.selected_hours <= 1:
            indicator = "🔥"
        elif self.selected_hours <= 3:
            indicator = "⚡"
        elif self.selected_hours <= 12:
            indicator = "⏰"
        else:
            indicator = "📅"

        print(f"   {indicator} Selected: Last {self.selected_hours} hour(s)")

    def show_work_mode_menu(self):
        """Show work mode selection"""
        print()
        print("─" * 70)
        print("   🏢 SELECT WORK MODE")
        print("─" * 70)
        print()
        print("      1. 🏠 Remote only")
        print("      2. 🏢 Onsite only")
        print("      3. 🔄 Hybrid only")
        print("      4. ✅ All modes")
        print()

        choice = input("   Enter number (1-4) or press Enter for All: ").strip()
        mode_map = {"1": "remote", "2": "onsite", "3": "hybrid", "4": "all"}
        self.selected_work_mode = mode_map.get(choice, "all")
        print(f"   ✅ Selected: {self.selected_work_mode.upper()}")

    def show_h1b_menu(self):
        """Show H1B sponsorship filter menu"""
        print()
        print("─" * 70)
        print("   🛂 H1B SPONSORSHIP FILTER")
        print("─" * 70)
        print()
        print("      1. 🟢 H1B Sponsorship ONLY")
        print("         (Jobs that explicitly mention H1B/visa sponsorship)")
        print()
        print("      2. 🔴 No Sponsorship")
        print("         (Jobs for US citizens/Green Card holders only)")
        print()
        print("      3. ✅ Any / General Search")
        print("         (All jobs regardless of sponsorship status)")
        print()

        choice = input("   Enter number (1-3) or press Enter for Any: ").strip()
        h1b_map = {"1": "h1b_only", "2": "no_sponsor", "3": "any"}
        self.selected_h1b = h1b_map.get(choice, "any")

        filter_labels = {
            "h1b_only": "🟢 H1B Sponsorship ONLY",
            "no_sponsor": "🔴 No Sponsorship",
            "any": "✅ Any / General"
        }
        print(f"   {filter_labels[self.selected_h1b]}")

    def search_and_screen(self, job_titles: List[str]) -> List[Dict]:
        """Full pipeline: Search -> Screen -> Score -> Filter -> Rank"""
        print()
        print("=" * 70)
        print("   🔍 STEP 1: SEARCHING & SCREENING")
        print("=" * 70)
        print(f"   Role: {self.selected_role} ({self.search_mode} search)")
        print(f"   Time: Last {self.selected_hours} hour(s)")
        print(f"   Work Mode: {self.selected_work_mode.upper()}")
        print(f"   H1B Filter: {self.selected_h1b.upper()}")
        print(f"   US Only: YES")
        print(f"   Experience: Up to {MAX_YEARS_REQUIRED} years")
        print(f"   Screening Threshold: {INITIAL_SCREENING_SCORE}%+")
        print("=" * 70)
        print()

        # Search all sources
        jobs = self.scraper.search_all_sources(
            job_titles, 
            LOCATIONS, 
            hours=self.selected_hours,
            us_only=True,
            work_mode=self.selected_work_mode,
            max_exp_years=MAX_YEARS_REQUIRED,
            h1b_filter=self.selected_h1b
        )

        if not jobs:
            return []

        print()
        print("=" * 70)
        print("   📊 STEP 2: ANALYZING MATCHES")
        print("=" * 70)

        scored_jobs = []
        for i, job in enumerate(jobs, 1):
            print(f"   [{i}/{len(jobs)}] {job['title'][:45]} at {job['company'][:25]}")

            # Fetch description if missing
            if not job.get('description'):
                job['description'] = self.scraper.get_job_description(job['url'], job['source'])
                time.sleep(0.5)

            if job['description']:
                analysis = self.ats_optimizer.get_ats_score(job['description'])
                job['match_score'] = analysis['match_score']
                job['ats_score'] = analysis['ats_format_score']
                job['analysis'] = analysis
                job['experience_ok'] = analysis['experience_required']['fit']
            else:
                # Use title-based scoring when description unavailable
                job['match_score'] = self._estimate_match_from_title(job['title'])
                job['ats_score'] = 90
                job['analysis'] = {
                    'missing_keywords': [], 
                    'matched_keywords': [], 
                    'suggestions': [],
                    'experience_required': {'fit': True, 'score': 100}
                }
                job['experience_ok'] = True

            scored_jobs.append(job)

        # Filter: Must pass screening score AND experience check
        passed_screening = [
            j for j in scored_jobs 
            if j['match_score'] >= INITIAL_SCREENING_SCORE and j['experience_ok']
        ]

        print()
        print(f"   📊 Total analyzed: {len(scored_jobs)}")
        print(f"   ✅ Passed screening (>{INITIAL_SCREENING_SCORE}% + experience fit): {len(passed_screening)}")

        if not passed_screening:
            return []

        # Sort by composite score: Match (60%) + Recency (25%) + ATS (15%)
        for job in passed_screening:
            hours_ago = job.get('hours_ago', 24)
            recency_score = max(0, 100 - (hours_ago * 4))
            job['composite_score'] = (
                job['match_score'] * 0.60 +
                recency_score * 0.25 +
                job['ats_score'] * 0.15
            )

        passed_screening.sort(key=lambda x: x['composite_score'], reverse=True)

        return passed_screening

    def _estimate_match_from_title(self, title: str) -> float:
        """Estimate match score from job title when description unavailable"""
        title_lower = title.lower()
        score = 50  # Base score

        # Boost for matching role keywords
        target_keywords = ['data', 'analyst', 'analytics', 'engineer', 'scientist', 
                          'machine learning', 'ml', 'ai', 'business intelligence']
        for kw in target_keywords:
            if kw in title_lower:
                score += 8

        # Penalty for senior roles
        senior_terms = ['senior', 'sr.', 'staff', 'principal', 'lead', 'director']
        for term in senior_terms:
            if term in title_lower:
                score -= 15

        return min(95, max(30, score))

    def display_ranked_jobs(self, jobs: List[Dict], show_count: int = 20):
        """Display ranked jobs in clean table format"""
        print()
        print("=" * 70)
        print(f"   🏆 TOP {min(show_count, len(jobs))} RANKED POSITIONS")
        print("=" * 70)
        print(f"   {'Rank':<6}{'Score':<8}{'Posted':<12}{'Company':<25}{'Title':<30}")
        print("   " + "─" * 68)

        for i, job in enumerate(jobs[:show_count], 1):
            hours_ago = job.get('hours_ago', 0)

            # Time indicator
            if hours_ago <= 1:
                posted = "🔥 JUST NOW"
            elif hours_ago <= 3:
                posted = f"⚡ {hours_ago}h ago"
            elif hours_ago <= 12:
                posted = f"⏰ {hours_ago}h ago"
            else:
                posted = f"📅 {hours_ago}h ago"

            company = job['company'][:23] + ".." if len(job['company']) > 25 else job['company']
            title = job['title'][:28] + ".." if len(job['title']) > 30 else job['title']

            print(f"   {i:<6}{job['match_score']:<8}{posted:<12}{company:<25}{title:<30}")

        if len(jobs) > show_count:
            print(f"\n   ... and {len(jobs) - show_count} more positions")

        print()

    def generate_tailored_resumes(self, jobs: List[Dict], start_rank: int = 1, count: int = 15) -> List[Dict]:
        """Generate tailored resumes for a batch of jobs"""
        print()
        print("=" * 70)
        print(f"   📝 STEP 3: GENERATING TAILORED RESUMES (Ranks {start_rank}-{start_rank + count - 1})")
        print("=" * 70)

        batch_jobs = jobs[start_rank - 1:start_rank - 1 + count]
        generated = []

        for i, job in enumerate(batch_jobs, start_rank):
            print(f"   [{i}/{len(jobs)}] {job['company'][:30]} - {job['title'][:35]}")

            safe_company = "".join(c if c.isalnum() else "_" for c in job['company']).lower()[:20]
            safe_title = "".join(c if c.isalnum() else "_" for c in job['title']).lower()[:25]
            filename = f"resume_{safe_company}_{safe_title}.docx"
            output_path = os.path.join(self.tailored_dir, filename)

            try:
                self.resume_tailor.create_tailored_resume(job, job['analysis'], output_path)

                # Determine H1B status
                h1b_status = "Unknown"
                desc_lower = job.get('description', '').lower()
                if any(kw in desc_lower for kw in ['h1b', 'h-1b', 'sponsor', 'sponsorship']):
                    h1b_status = "Sponsors"
                elif any(kw in desc_lower for kw in ['no sponsorship', 'us citizen', 'no visa']):
                    h1b_status = "No Sponsor"

                self.tracker.add_application(
                    job, job['match_score'], job['ats_score'], 
                    output_path, "Ready to Apply", h1b_status
                )

                generated.append({
                    'job': job, 
                    'resume_path': output_path, 
                    'rank': i,
                    'filename': filename
                })
                print(f"      ✅ Saved: {filename}")
            except Exception as e:
                print(f"      ❌ Error: {e}")

        print()
        print(f"   ✅ Generated {len(generated)} tailored resumes")
        print(f"   📁 Location: {self.tailored_dir}")
        return generated

    def apply_batch(self, generated_resumes: List[Dict], batch_num: int, total_batches: int):
        """Interactive application for a batch of jobs"""
        if not generated_resumes:
            return 0

        total_in_batch = len(generated_resumes)
        applied_count = 0

        print()
        print("=" * 70)
        print(f"   🎯 BATCH {batch_num} OF {total_batches} - APPLICATION CENTER")
        print("=" * 70)
        print(f"   📊 {total_in_batch} positions ready to apply")
        print()
        print("   Options:")
        print("      [number]  - Apply to specific count (e.g., '5' or 'all')")
        print("      'skip'    - Skip this batch, go to next")
        print("      'stop'    - End application session")
        print()

        choice = input(f"   How many to apply now? (1-{total_in_batch}, 'all', 'skip', 'stop'): ").strip().lower()

        if choice in ['stop', 'exit', 'quit', 'q']:
            return -1  # Signal to stop completely

        if choice in ['skip', 's']:
            return 0  # Skip this batch

        if choice == 'all':
            to_apply = total_in_batch
        else:
            try:
                to_apply = int(choice)
                to_apply = max(1, min(to_apply, total_in_batch))
            except:
                to_apply = min(5, total_in_batch)

        # Apply to selected jobs
        for idx in range(to_apply):
            item = generated_resumes[idx]
            job = item['job']
            resume_path = item['resume_path']
            rank = item['rank']

            print()
            print("─" * 70)
            print(f"   📝 POSITION #{rank}")
            print("─" * 70)
            print(f"   Title:    {job['title']}")
            print(f"   Company:  {job['company']}")
            print(f"   Location: {job['location']}")
            print(f"   Match:    {job['match_score']}% | ATS: {job['ats_score']}%")

            hours_ago = job.get('hours_ago', 0)
            if hours_ago <= 1:
                print(f"   Posted:   🔥 JUST NOW")
            elif hours_ago <= 3:
                print(f"   Posted:   ⚡ {hours_ago}h ago")
            else:
                print(f"   Posted:   📅 {hours_ago}h ago")

            print(f"   Resume:   {item['filename']}")
            print(f"   URL:      {job['url']}")
            print()

            # Open browser
            if job.get('url') and OPEN_BROWSER:
                try:
                    webbrowser.open(job['url'])
                    time.sleep(2)
                    print("   🌐 Opened job page in browser")
                except:
                    print("   ⚠ Could not open browser")

            # Update tracker
            self.tracker.update_status(
                job['company'], 
                job['title'], 
                "Browser Opened", 
                f"Batch {batch_num}, Rank #{rank}"
            )

            applied_count += 1

            # Ask to continue to next in batch
            if idx < to_apply - 1:
                cont = input("   Continue to next job? (y/n): ").lower().strip()
                if cont in ['n', 'no', 'stop']:
                    break

        print()
        print(f"   ✅ Applied to {applied_count} positions in this batch")
        return applied_count

    def show_no_jobs_options(self) -> bool:
        """Show smart retry options when no jobs found"""
        print()
        print("=" * 70)
        print("   😕 NO HIGH-MATCH JOBS FOUND")
        print("=" * 70)
        print()
        print("   Let's adjust your search to find more opportunities:")
        print()
        print("   1. 🕐 Try broader time frame (24h → 48h → 72h)")
        print("   2. 🏢 Change work mode to 'All'")
        print("   3. 📋 Search 'All Related Positions' instead of specific role")
        print("   4. 📉 Lower match threshold (80% → 65% → 50%)")
        print("   5. 🛂 Change H1B filter to 'Any'")
        print("   6. 🔄 Check internet connection and retry")
        print("   7. 🚪 Exit and try later")
        print()

        choice = input("   Select option (1-7): ").strip()

        if choice == "1":
            self.selected_hours = min(72, self.selected_hours * 2)
            print(f"   🕐 Extended to {self.selected_hours} hours")
            return True
        elif choice == "2":
            self.selected_work_mode = "all"
            print("   🏢 Changed to All work modes")
            return True
        elif choice == "3":
            self.selected_role = "All Related Positions"
            print("   📋 Changed to All Related Positions")
            return True
        elif choice == "4":
            global INITIAL_SCREENING_SCORE
            INITIAL_SCREENING_SCORE = max(50, INITIAL_SCREENING_SCORE - 10)
            print(f"   📉 Lowered threshold to {INITIAL_SCREENING_SCORE}%")
            return True
        elif choice == "5":
            self.selected_h1b = "any"
            print("   🛂 Changed H1B filter to Any")
            return True
        elif choice == "6":
            print("   🔄 Retrying with same settings...")
            return True
        else:
            return False

    def show_smart_threshold_adjustment(self, jobs: List[Dict]):
        """Show distribution and let user adjust threshold"""
        print()
        print("─" * 70)
        print("   📊 MATCH SCORE DISTRIBUTION")
        print("─" * 70)

        ranges = {
            '90-100%': 0, '80-89%': 0, '70-79%': 0, 
            '60-69%': 0, '50-59%': 0, 'Below 50%': 0
        }

        for job in jobs:
            score = job['match_score']
            if score >= 90: ranges['90-100%'] += 1
            elif score >= 80: ranges['80-89%'] += 1
            elif score >= 70: ranges['70-79%'] += 1
            elif score >= 60: ranges['60-69%'] += 1
            elif score >= 50: ranges['50-59%'] += 1
            else: ranges['Below 50%'] += 1

        for range_name, count in ranges.items():
            if count > 0:
                bar = "█" * min(count, 20)
                print(f"   {range_name:<12} {bar} {count}")

        print()
        high_matches = sum(1 for j in jobs if j['match_score'] >= 80)
        print(f"   🎯 Jobs above 80%: {high_matches}")
        print(f"   📈 Jobs above 65%: {len([j for j in jobs if j['match_score'] >= 65])}")
        print()

    def run(self):
        """Main execution with retry loop and continuous batches"""
        self.show_header()

        while True:
            # Get user preferences
            job_titles = self.show_role_menu()
            self.show_time_menu()
            self.show_work_mode_menu()
            self.show_h1b_menu()

            # Search and screen loop
            retry_count = 0
            max_retries = 3

            while retry_count < max_retries:
                screened_jobs = self.search_and_screen(job_titles)

                if screened_jobs:
                    break

                retry_count += 1
                if retry_count >= max_retries:
                    print()
                    print("   ❌ No jobs found after multiple attempts.")
                    print("   💡 Tips: Try during business hours (9 AM - 5 PM EST)")
                    print("      when most jobs are posted.")
                    break

                retry = self.show_no_jobs_options()
                if not retry:
                    print()
                    print("   👋 Agent paused. Run again anytime!")
                    return

            if not screened_jobs:
                again = input("\n   Search again with different settings? (y/n): ").lower().strip()
                if again == 'y':
                    continue
                else:
                    print("   👋 Good luck with your job search!")
                    return

            # Show distribution
            self.show_smart_threshold_adjustment(screened_jobs)

            # Display ranked results
            self.display_ranked_jobs(screened_jobs)

            # Continuous batch application loop
            total_jobs = len(screened_jobs)
            current_rank = 1
            batch_num = 1
            total_applied = 0

            while current_rank <= total_jobs:
                # Generate resumes for next batch
                remaining = total_jobs - current_rank + 1
                batch_size = min(self.jobs_per_batch, remaining)

                print()
                print("=" * 70)
                print(f"   📦 PREPARING BATCH {batch_num} (Ranks {current_rank}-{current_rank + batch_size - 1})")
                print("=" * 70)

                generated = self.generate_tailored_resumes(
                    screened_jobs, 
                    start_rank=current_rank, 
                    count=batch_size
                )

                if not generated:
                    print("   ❌ Error generating resumes. Skipping batch.")
                    current_rank += batch_size
                    batch_num += 1
                    continue

                # Apply to this batch
                total_batches = (total_jobs + self.jobs_per_batch - 1) // self.jobs_per_batch
                result = self.apply_batch(generated, batch_num, total_batches)

                if result == -1:  # User chose to stop
                    break

                total_applied += result
                current_rank += batch_size
                batch_num += 1

                # Ask to continue to next batch
                if current_rank <= total_jobs:
                    print()
                    remaining_jobs = total_jobs - current_rank + 1
                    print(f"   📊 Progress: {total_applied} applied, {remaining_jobs} remaining")

                    cont = input(f"   Continue to Batch {batch_num}? (y/n): ").lower().strip()
                    if cont not in ['y', 'yes', '']:
                        print("   ⏸ Paused. Run agent again to continue!")
                        break

            # Final stats
            stats = self.tracker.get_stats()
            print()
            print("=" * 70)
            print("   📊 SESSION SUMMARY")
            print("=" * 70)
            print(f"   Total Jobs Screened: {len(screened_jobs)}")
            print(f"   Total Applied This Session: {total_applied}")
            print(f"   Total Tracked: {stats['total']}")
            print(f"   Ready to Apply: {stats['ready_to_apply']}")
            print(f"   Avg Match Score: {stats['avg_match_score']:.1f}%")
            print()

            # Ask to run again
            again = input("   Search for more jobs with different settings? (y/n): ").lower().strip()
            if again not in ['y', 'yes']:
                print()
                print("   🎉 Agent complete! Good luck with your applications!")
                print(f"   📁 Your resumes are in: {self.tailored_dir}")
                print(f"   📊 Your tracker is in: {self.data_dir}")
                break


def check_dependencies():
    """Check and install required dependencies"""
    required = {
        'requests': 'requests',
        'bs4': 'beautifulsoup4',
        'pandas': 'pandas',
        'docx': 'python-docx',
        'openpyxl': 'openpyxl',
        'lxml': 'lxml'
    }
    missing = []
    for module, package in required.items():
        try:
            __import__(module)
        except ImportError:
            missing.append(package)

    if missing:
        print("📦 Installing missing dependencies...")
        for package in missing:
            print(f"   Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package, "-q"])
        print("✅ All dependencies ready")
    else:
        print("✅ All dependencies already installed")


def create_sample_resume():
    """Create sample resume if not exists"""
    resume_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resumes")
    resume_path = os.path.join(resume_dir, "standard_resume.txt")

    if not os.path.exists(resume_path):
        os.makedirs(resume_dir, exist_ok=True)
        sample = """AMRUTHA VAMSHI GOUD
Atlanta, GA | 940-843-6478 | avamshigoud123@gmail.com

SUMMARY
Analytics Engineer and Data Engineer with 4+ years building ETL/ELT pipelines, data models, and self-serve data products across supply chain, finance, and product analytics. Proficient in Python, Scala, SQL, Spark, and SparkSQL with hands-on experience on Snowflake, BigQuery, and Databricks.

TECHNICAL SKILLS
Languages: Python, Scala, SQL, R, SAS, Java
Spark & Data Processing: Apache Spark, SparkSQL, PySpark, Spark on Kubernetes
ETL/ELT & Orchestration: DBT, Apache Airflow, Dagster, GCP Cloud Composer, AWS Lambda
Data Warehousing & Lakes: Snowflake, BigQuery, Databricks, Redshift, S3, Trino, Hive, Delta Lake, Apache Iceberg
Data Quality & Monitoring: Great Expectations, Pydeequ, automated validation, anomaly detection
BI/Visualization Tools: Sigma, Tableau, Looker Studio, Mode, Power BI, Chartio, Apache Superset
Cloud Platforms: AWS (S3, Redshift, Lambda), GCP (BigQuery, Cloud Composer), Azure Synapse
ML & Analytics: Regression, Classification, Forecasting (ARIMA, Prophet), A/B Testing, SHAP, TensorFlow, PyTorch, Scikit-learn
Tools: Git/GitHub, JIRA, Agile/Scrum, Jupyter Notebook

EXPERIENCE
Analytics Engineer (Contract) | DoorDash, DashMart Inbound Supply Chain | Atlanta, GA (Remote) | Dec 2024 - Present
- Built Snowflake SQL ETL/ELT pipelines joining 6+ source tables into unified analytics dataset serving 150+ micro-fulfillment centers
- Defined WMAPE, Absolute Error, and PO Fill Rate metrics from scratch and built drift-tracking framework
- Improved dataset reliability by 22% by writing AWS Lambda validation pipelines and automated data quality checks
- Reduced query latency on high-volume Snowflake datasets through partitioning, clustering, and SQL performance tuning
- Built 15+ self-serve Sigma dashboard views covering forecast accuracy, vendor tiers, and site-level inbound volumes
- Scored 500+ vendors on send rate, document quality, timeliness, and quantity accuracy

Data Analyst (Contract) | Uber | Dallas, TX | Nov 2023 - Nov 2024
- Maintained ELT pipelines over multi-million-row BigQuery tables using Python, SQL, and Spark-based processing
- Caught $85K in missed transactions and improved financial data integrity by 25% by writing Scikit-learn and Great Expectations validation pipelines
- Standardized KPI definitions and data contracts across 6 international regions
- Cut reporting cycle from 7 days to 3 by building Looker Studio dashboards
- Deployed regression and Prophet forecasting models at approximately 89% accuracy for budgeting and headcount planning

Data Analyst | Trigent Software | Hyderabad, India | Jan 2022 - Jul 2023
- Built ETL/ELT pipelines processing 5M+ procurement and sales records using Python, SQL, and Spark-compatible processing on Azure Synapse
- Improved audit accuracy by 22% by writing data quality frameworks with anomaly detection (Isolation Forest, Z-score)
- Cut procurement decision time by 25% through Power BI dashboards on Azure Synapse
- Surfaced $50K+ per quarter in savings through A/B experiment design and pricing elasticity modeling

Data Analyst | Dell Technologies | Hyderabad, India | Jan 2021 - Dec 2021
- Built Python/SQL ETL pipelines to turn raw CRM and transactional data into clean ML training datasets
- Found customer cohorts with 8% higher repeat-purchase rates using TensorFlow/PyTorch/Scikit-learn segmentation models
- A/B experiments lifted campaign CTR by 5% and automated reporting cut manual effort by 30%

EDUCATION
Master of Science, Advanced Data Analytics, Mathematics & Statistics
University of North Texas, Denton, TX | May 2025

Bachelor of Arts, Administration and Statistics
Osmania University, Hyderabad, India | Sep 2022

CERTIFICATIONS
Google Data Analytics Professional Certificate
AWS Certified Cloud Practitioner
Microsoft Azure Data Fundamentals (DP-900)
"""
        with open(resume_path, 'w', encoding='utf-8') as f:
            f.write(sample)
        print(f"✅ Created sample resume at: {resume_path}")


if __name__ == "__main__":
    print()
    print("🚀 Starting Vamshi's Job Application Agent V3...")
    print()
    check_dependencies()
    create_sample_resume()

    try:
        agent = JobApplicationAgent()
        agent.run()
    except KeyboardInterrupt:
        print("\n\n⏹ Agent stopped by user.")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

    print()
    input("Press Enter to exit...")
