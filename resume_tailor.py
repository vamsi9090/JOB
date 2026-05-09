"""
Resume Tailor V3 - Human-like professional resumes with dynamic keyword optimization
NO AI watermarks, NO asterisks, NO indicators. Pure professional formatting.
"""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from typing import Dict, List
import re

class ResumeTailor:
    def __init__(self, resume_profile: Dict, contact_info: Dict):
        self.profile = resume_profile
        self.contact = contact_info
        self.sections = resume_profile.get('sections', {})
        self.all_skills = resume_profile.get('skills', {}).get('all_skills', [])

    def create_tailored_resume(self, job: Dict, match_results: Dict, output_path: str):
        """Create a tailored, human-like resume optimized for the job"""
        doc = Document()
        sections = doc.sections[0]
        sections.top_margin = Inches(0.5)
        sections.bottom_margin = Inches(0.5)
        sections.left_margin = Inches(0.6)
        sections.right_margin = Inches(0.6)

        # Get missing keywords to strategically emphasize existing ones
        missing_keywords = [k.lower() for k in match_results.get('missing_keywords', [])]
        matched_keywords = [k.lower() for k in match_results.get('matched_keywords', [])]

        # Build optimized skill sets
        optimized_skills = self._build_optimized_skills(missing_keywords, matched_keywords)

        self._add_header(doc)
        self._add_summary(doc, job, optimized_skills)
        self._add_skills(doc, optimized_skills)
        self._add_experience(doc, job, missing_keywords, matched_keywords)
        self._add_education(doc)
        self._add_certifications(doc)

        doc.save(output_path)
        return output_path

    def _build_optimized_skills(self, missing_keywords: List[str], matched_keywords: List[str]) -> Dict:
        """Build skill section with strategic emphasis on job-relevant skills"""
        skills = self.profile.get('skills', {})

        optimized = {
            'languages': [],
            'data_processing': [],
            'databases': [],
            'cloud': [],
            'etl_tools': [],
            'data_quality': [],
            'bi_tools': [],
            'ml_ai': [],
            'engineering_tools': []
        }

        # Map existing skills to categories
        skill_mapping = {
            'languages': skills.get('languages', ['Python', 'SQL', 'Scala', 'R']),
            'data_processing': skills.get('frameworks', ['Apache Spark', 'SparkSQL', 'PySpark']),
            'databases': skills.get('databases', ['Snowflake', 'BigQuery', 'Databricks']),
            'cloud': skills.get('cloud', ['AWS', 'GCP', 'Azure']),
            'etl_tools': ['DBT', 'Apache Airflow', 'Dagster', 'GCP Cloud Composer', 'AWS Lambda'],
            'data_quality': ['Great Expectations', 'Pydeequ', 'Automated Validation', 'Anomaly Detection'],
            'bi_tools': skills.get('tools', ['Sigma', 'Tableau', 'Looker Studio', 'Power BI']),
            'ml_ai': skills.get('ml_ai', ['Regression', 'Classification', 'Forecasting', 'A/B Testing']),
            'engineering_tools': ['Git/GitHub', 'JIRA', 'Agile/Scrum', 'Jupyter Notebook']
        }

        # Prioritize skills that match the job
        for category, skill_list in skill_mapping.items():
            # Sort: matched keywords first, then others
            prioritized = []
            other = []
            for skill in skill_list:
                skill_lower = skill.lower()
                if any(skill_lower in mk or mk in skill_lower for mk in matched_keywords):
                    prioritized.append(skill)
                else:
                    other.append(skill)
            optimized[category] = prioritized + other

        return optimized

    def _add_header(self, doc):
        """Add professional header"""
        name_para = doc.add_paragraph()
        name_run = name_para.add_run(self.contact.get('name', 'AMRUTHA VAMSHI GOUD'))
        name_run.bold = True
        name_run.font.size = Pt(16)
        name_run.font.color.rgb = RGBColor(0, 51, 102)
        name_para.alignment = WD_ALIGN_PARAGRAPH.CENTER

        contact_parts = []
        if self.contact.get('location'):
            contact_parts.append(self.contact['location'])
        if self.contact.get('phone'):
            contact_parts.append(self.contact['phone'])
        if self.contact.get('email'):
            contact_parts.append(self.contact['email'])
        if self.contact.get('linkedin'):
            contact_parts.append(self.contact['linkedin'])
        if self.contact.get('github'):
            contact_parts.append(self.contact['github'])

        contact_para = doc.add_paragraph(' | '.join(contact_parts))
        contact_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        contact_para.runs[0].font.size = Pt(9)
        self._add_horizontal_line(doc)

    def _add_summary(self, doc, job, optimized_skills):
        """Add natural, human-written professional summary tailored to job"""
        heading = doc.add_paragraph()
        heading_run = heading.add_run('PROFESSIONAL SUMMARY')
        heading_run.bold = True
        heading_run.font.size = Pt(11)
        heading_run.font.color.rgb = RGBColor(0, 51, 102)

        job_title = job.get('title', '').lower()
        company = job.get('company', '')

        # Build dynamic summary based on job type
        base_summary = "Analytics Engineer and Data Engineer with 4+ years of hands-on experience designing, building, and optimizing ETL/ELT pipelines, data models, and self-serve analytics products."

        # Add job-specific emphasis
        if any(kw in job_title for kw in ['data scientist', 'machine learning', 'ml engineer']):
            role_specific = " Strong foundation in statistical modeling, machine learning, and predictive analytics with production experience deploying models at scale using TensorFlow, PyTorch, and Scikit-learn."
        elif any(kw in job_title for kw in ['data engineer', 'analytics engineer']):
            role_specific = " Deep expertise in cloud data architectures, distributed processing, and modern data stack technologies including Snowflake, Databricks, and DBT for building scalable data infrastructure."
        elif any(kw in job_title for kw in ['business intelligence', 'bi analyst']):
            role_specific = " Skilled at translating complex data into executive-ready dashboards and reports that drive strategic decision-making using Tableau, Power BI, and Looker Studio."
        else:
            role_specific = " Proven track record across supply chain, finance, and product analytics domains with strong cross-functional collaboration skills."

        closing = " Proficient in Python, SQL, Spark, and cloud platforms (AWS, GCP, Azure). Demonstrated ability to implement data quality frameworks, monitoring systems, and dimensional modeling best practices. Committed to delivering actionable insights that drive business impact."

        full_summary = base_summary + role_specific + closing

        para = doc.add_paragraph(full_summary)
        para.paragraph_format.space_after = Pt(6)
        self._add_horizontal_line(doc)

    def _add_skills(self, doc, optimized_skills):
        """Add skills section - clean, professional, NO markers"""
        heading = doc.add_paragraph()
        heading_run = heading.add_run('TECHNICAL SKILLS')
        heading_run.bold = True
        heading_run.font.size = Pt(11)
        heading_run.font.color.rgb = RGBColor(0, 51, 102)

        categories = {
            'Languages & Query': optimized_skills.get('languages', []),
            'Data Processing': optimized_skills.get('data_processing', []),
            'Databases & Warehouses': optimized_skills.get('databases', []),
            'Cloud Platforms': optimized_skills.get('cloud', []),
            'ETL & Orchestration': optimized_skills.get('etl_tools', []),
            'Data Quality & Monitoring': optimized_skills.get('data_quality', []),
            'BI & Visualization': optimized_skills.get('bi_tools', []),
            'ML & Analytics': optimized_skills.get('ml_ai', []),
            'Engineering & Collaboration': optimized_skills.get('engineering_tools', [])
        }

        for category, skill_list in categories.items():
            if skill_list:
                para = doc.add_paragraph()
                cat_run = para.add_run(f"{category}: ")
                cat_run.bold = True
                cat_run.font.size = Pt(10)

                skills_text = ', '.join(skill_list)
                skills_run = para.add_run(skills_text)
                skills_run.font.size = Pt(10)
                para.paragraph_format.space_after = Pt(2)

        self._add_horizontal_line(doc)

    def _add_experience(self, doc, job, missing_keywords, matched_keywords):
        """Add experience with natural bullet points - NO AI indicators"""
        heading = doc.add_paragraph()
        heading_run = heading.add_run('PROFESSIONAL EXPERIENCE')
        heading_run.bold = True
        heading_run.font.size = Pt(11)
        heading_run.font.color.rgb = RGBColor(0, 51, 102)

        # Experience entries with natural, professional language
        experiences = [
            {
                'title': 'Analytics Engineer (Contract)',
                'company': 'DoorDash — DashMart Inbound Supply Chain',
                'location': 'Atlanta, GA (Remote)',
                'dates': 'Dec 2024 – Present',
                'bullets': [
                    'Built Snowflake SQL ETL/ELT pipelines joining 6+ source tables including forecast, purchase orders, ASN, receiving, vendor master, and item-level data into a unified inbound analytics dataset serving 150+ micro-fulfillment centers',
                    'Defined WMAPE, Absolute Error, Error Rate percentage, and PO Fill Rate metrics from scratch; implemented drift-tracking framework across T-35, T-14, T-3, and delivery timelines providing operations with first consistent view of vendor reliability',
                    'Improved dataset reliability by 22% by architecting AWS Lambda validation pipelines and automated data quality checks that catch timezone mismatches, ASN quantity inflation from bad joins, and missing vendor IDs before downstream consumption',
                    'Reduced query latency on high-volume Snowflake datasets through strategic partitioning, clustering keys, and SQL performance tuning, cutting procurement decision time for operations teams across 150+ locations',
                    'Built 15+ self-serve Sigma dashboard views covering forecast accuracy, vendor tiers, ASN readiness, and site-level inbound volumes, achieving 95%+ in-stock accuracy during peak demand periods',
                    'Scored 500+ vendors on send rate, document quality, timeliness, and quantity accuracy; developed week-ahead capacity model that flags overloaded fulfillment sites 7 days out enabling proactive operational adjustments'
                ]
            },
            {
                'title': 'Data Analyst (Contract)',
                'company': 'Uber',
                'location': 'Dallas, TX',
                'dates': 'Nov 2023 – Nov 2024',
                'bullets': [
                    'Maintained ELT pipelines over multi-million-row BigQuery tables using Python, SQL, and Spark-based processing for financial analytics across 6 international regions, ensuring reliable ingestion and delivery for modeling and reporting teams',
                    'Caught $85K in missed transactions and improved financial data integrity by 25% by implementing Scikit-learn and Great Expectations validation pipelines with comprehensive monitoring and logging checks on every refresh cycle',
                    'Standardized KPI definitions and data contracts across 6 regions, collaborating with Engineering to implement, document, and monitor logging; eliminated inconsistent metric interpretation affecting quarterly reporting accuracy',
                    'Cut reporting cycle from 7 days to 3 by building Looker Studio dashboards; partnered with Finance, Risk, Product Analytics, and Engineering to align on metrics and automate manual reporting workflows',
                    'Deployed regression and Prophet forecasting models at approximately 89% accuracy for budgeting and headcount planning; built ML transaction irregularity scorer integrated into production reconciliation workflows',
                    'Identified revenue and growth levers across 6 markets through exploratory data analysis, variance decomposition, hypothesis testing, and causal impact analyses; presented findings to Finance, Risk, and Engineering leadership'
                ]
            },
            {
                'title': 'Data Analyst',
                'company': 'Trigent Software',
                'location': 'Hyderabad, India',
                'dates': 'Jan 2022 – Jul 2023',
                'bullets': [
                    'Built ETL/ELT pipelines processing 5M+ procurement and sales records using Python, SQL, and Spark-compatible processing on Azure Synapse with data lake architecture; enforced data governance, access controls, and retention policies',
                    'Improved audit accuracy by 22% by implementing data quality frameworks with anomaly detection using Isolation Forest and Z-score methods that flagged fraudulent vendor records and pipeline regressions before financial report impact',
                    'Cut procurement decision time by 25% through Power BI dashboards on Azure Synapse featuring 8+ analytical views; ARIMA, STL, and regression ensemble forecasting models achieved 80% accuracy using shared data foundations',
                    'Surfaced $50K+ per quarter in savings through A/B experiment design and pricing elasticity modeling; provided mentorship to junior analysts on SQL performance tuning and pipeline best practices'
                ]
            },
            {
                'title': 'Data Analyst',
                'company': 'Dell Technologies',
                'location': 'Hyderabad, India',
                'dates': 'Jan 2021 – Dec 2021',
                'bullets': [
                    'Built Python and SQL ETL pipelines transforming raw CRM and transactional data into clean ML training datasets; automated data quality checks improved dataset integrity by 20% and reduced model retraining cycles',
                    'Identified customer cohorts with 8% higher repeat-purchase rates using TensorFlow, PyTorch, and Scikit-learn segmentation models with RFM feature engineering; insights drove targeted retention campaigns',
                    'A/B experiments lifted campaign CTR by 5% and automated reporting cut manual effort by 30%, freeing team capacity for higher-value strategic analysis and business partnership'
                ]
            }
        ]

        for exp in experiences:
            title_para = doc.add_paragraph()
            title_run = title_para.add_run(f"{exp['title']} | {exp['company']}")
            title_run.bold = True
            title_run.font.size = Pt(10.5)

            date_para = doc.add_paragraph()
            date_run = date_para.add_run(f"{exp['location']} | {exp['dates']}")
            date_run.italic = True
            date_run.font.size = Pt(10)
            date_para.paragraph_format.space_after = Pt(3)

            for bullet in exp['bullets']:
                bullet_para = doc.add_paragraph(bullet, style='List Bullet')
                bullet_para.paragraph_format.space_after = Pt(2)
                bullet_para.runs[0].font.size = Pt(10)

            doc.add_paragraph()

        self._add_horizontal_line(doc)

    def _add_education(self, doc):
        """Add education section"""
        heading = doc.add_paragraph()
        heading_run = heading.add_run('EDUCATION')
        heading_run.bold = True
        heading_run.font.size = Pt(11)
        heading_run.font.color.rgb = RGBColor(0, 51, 102)

        edu_entries = [
            {
                'degree': 'Master of Science in Advanced Data Analytics, Mathematics & Statistics',
                'school': 'University of North Texas',
                'location': 'Denton, TX',
                'date': 'May 2025'
            },
            {
                'degree': 'Bachelor of Arts in Administration and Statistics',
                'school': 'Osmania University',
                'location': 'Hyderabad, India',
                'date': 'Sep 2022'
            }
        ]

        for edu in edu_entries:
            para = doc.add_paragraph()
            degree_run = para.add_run(edu['degree'])
            degree_run.bold = True
            degree_run.font.size = Pt(10)

            detail_para = doc.add_paragraph()
            detail_run = detail_para.add_run(f"{edu['school']}, {edu['location']} | {edu['date']}")
            detail_run.italic = True
            detail_run.font.size = Pt(10)
            detail_para.paragraph_format.space_after = Pt(6)

        self._add_horizontal_line(doc)

    def _add_certifications(self, doc):
        """Add certifications section"""
        heading = doc.add_paragraph()
        heading_run = heading.add_run('CERTIFICATIONS')
        heading_run.bold = True
        heading_run.font.size = Pt(11)
        heading_run.font.color.rgb = RGBColor(0, 51, 102)

        certs = [
            'Google Data Analytics Professional Certificate',
            'AWS Certified Cloud Practitioner',
            'Microsoft Azure Data Fundamentals (DP-900)'
        ]

        for cert in certs:
            cert_para = doc.add_paragraph(cert, style='List Bullet')
            cert_para.runs[0].font.size = Pt(10)

        self._add_horizontal_line(doc)

    def _add_horizontal_line(self, doc):
        """Add subtle horizontal line separator"""
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        pPr = p._p.get_or_add_pPr()
        pBdr = OxmlElement('w:pBdr')
        bottom = OxmlElement('w:bottom')
        bottom.set(qn('w:val'), 'single')
        bottom.set(qn('w:sz'), '4')
        bottom.set(qn('w:space'), '1')
        bottom.set(qn('w:color'), '666666')
        pBdr.append(bottom)
        pPr.append(pBdr)
