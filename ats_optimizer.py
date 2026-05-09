"""
ATS Optimizer V3 - Realistic scoring with keyword optimization
"""
import re
from typing import Dict, List, Set

class ATSOptimizer:
    def __init__(self, resume_profile: Dict):
        self.resume_profile = resume_profile
        self.resume_text = resume_profile.get('raw_text', '').lower()
        self.resume_skills = resume_profile.get('skills', {})
        self.candidate_years = resume_profile.get('years_experience', 4)

        # Flatten all skills
        self.all_resume_skills = set()
        for category, skills in self.resume_skills.items():
            if category != 'all_skills':
                for skill in skills:
                    self.all_resume_skills.add(skill.lower())

        self.keyword_categories = {
            'technical_skills': [
                'python', 'sql', 'scala', 'r', 'sas', 'java', 'javascript', 'typescript',
                'spark', 'pyspark', 'sparksql', 'spark sql', 'hadoop', 'kafka', 'flink',
                'snowflake', 'bigquery', 'big query', 'databricks', 'redshift',
                'postgres', 'postgresql', 'mysql', 'mongodb', 'dynamodb', 'trino', 'hive',
                'aws', 'gcp', 'google cloud', 'azure', 's3', 'lambda', 'ec2', 'glue',
                'dbt', 'airflow', 'apache airflow', 'dagster', 'prefect',
                'docker', 'kubernetes', 'terraform', 'jenkins', 'git', 'github', 'jira',
                'tableau', 'power bi', 'powerbi', 'looker', 'sigma', 'mode',
                'delta lake', 'iceberg', 'data lake', 'data lakehouse',
                'etl', 'elt', 'pipeline', 'data pipeline', 'data warehousing',
                'tensorflow', 'pytorch', 'scikit-learn', 'sklearn', 'xgboost',
                'machine learning', 'deep learning', 'nlp', 'natural language processing',
                'regression', 'classification', 'forecasting', 'prediction',
                'feature engineering', 'a/b testing', 'hypothesis testing',
                'pandas', 'numpy', 'scipy', 'matplotlib', 'seaborn',
                'great expectations', 'data quality', 'data validation',
                'ci/cd', 'mlops', 'fastapi', 'flask', 'django'
            ],
            'soft_skills': [
                'communication', 'collaboration', 'teamwork', 'leadership',
                'stakeholder management', 'cross-functional', 'problem solving',
                'analytical', 'critical thinking', 'attention to detail',
                'project management', 'agile', 'scrum', 'mentoring'
            ],
            'domain_knowledge': [
                'supply chain', 'finance', 'fintech', 'e-commerce', 'healthcare',
                'product analytics', 'marketing', 'business intelligence',
                'operations', 'risk analysis', 'fraud detection',
                'customer analytics', 'growth', 'revenue', 'procurement'
            ]
        }

        # Synonym mappings for better matching
        self.synonyms = {
            'bigquery': ['big query', 'bigquery'],
            'big query': ['bigquery', 'big query'],
            'power bi': ['powerbi', 'power bi'],
            'powerbi': ['power bi', 'powerbi'],
            'scikit-learn': ['sklearn', 'scikit-learn', 'scikit learn'],
            'sklearn': ['scikit-learn', 'sklearn', 'scikit learn'],
            'spark sql': ['sparksql', 'spark sql'],
            'sparksql': ['spark sql', 'sparksql'],
            'gcp': ['google cloud', 'google cloud platform', 'gcp'],
            'google cloud': ['gcp', 'google cloud platform', 'google cloud'],
            'mlops': ['ml ops', 'mlops'],
            'ci/cd': ['cicd', 'ci/cd', 'continuous integration'],
            'natural language processing': ['nlp', 'natural language processing'],
            'nlp': ['natural language processing', 'nlp']
        }

    def normalize_skill(self, skill: str) -> str:
        """Normalize skill name using synonyms"""
        skill_lower = skill.lower().strip()
        for canonical, variants in self.synonyms.items():
            if skill_lower in variants:
                return canonical
        return skill_lower

    def extract_jd_keywords(self, job_description: str) -> Dict[str, List[str]]:
        """Extract keywords from job description with synonym handling"""
        if not job_description:
            return {'technical_skills': [], 'soft_skills': [], 'domain_knowledge': []}

        jd_lower = job_description.lower()
        found_keywords = {'technical_skills': [], 'soft_skills': [], 'domain_knowledge': []}

        for category, keywords in self.keyword_categories.items():
            for keyword in keywords:
                pattern = r'\b' + re.escape(keyword) + r'\b'
                if re.search(pattern, jd_lower):
                    normalized = self.normalize_skill(keyword)
                    if normalized not in [self.normalize_skill(k) for k in found_keywords[category]]:
                        found_keywords[category].append(keyword)

        return found_keywords

    def check_experience_fit(self, job_description: str) -> Dict:
        """Check if job experience requirements match candidate"""
        if not job_description:
            return {'fit': True, 'required_years': 0, 'score': 100}

        desc_lower = job_description.lower()

        # Extract required years
        patterns = [
            r'(?:minimum|min|at least|requires?)\s*(\d+)\+?\s*years?',
            r'(\d+)\+?\s*years?\s*(?:of\s*)?experience',
            r'experience[\s:]*(?:required|needed)[\s:]*(\d+)\+?\s*years?',
            r'(\d+)\+?\s*years?\s*(?:in|of)\s*(?:relevant|related|professional)',
        ]

        required_years = 0
        for pattern in patterns:
            matches = re.findall(pattern, desc_lower)
            for match in matches:
                if isinstance(match, tuple):
                    match = match[0]
                try:
                    years = int(match)
                    if years > required_years:
                        required_years = years
                except:
                    pass

        # Check senior indicators
        senior_indicators = ['senior', 'principal', 'staff', 'lead', 'director', 'manager']
        is_senior = any(ind in desc_lower for ind in senior_indicators)

        if required_years == 0 and not is_senior:
            return {'fit': True, 'required_years': 0, 'score': 100}

        # Calculate fit score
        if required_years > 0:
            if self.candidate_years >= required_years:
                return {'fit': True, 'required_years': required_years, 'score': 100}
            elif self.candidate_years >= required_years - 1:
                return {'fit': True, 'required_years': required_years, 'score': 85}
            elif self.candidate_years >= required_years - 2:
                return {'fit': True, 'required_years': required_years, 'score': 70}
            else:
                return {'fit': False, 'required_years': required_years, 'score': 50}

        if is_senior:
            return {'fit': False, 'required_years': 5, 'score': 40}

        return {'fit': True, 'required_years': 0, 'score': 100}

    def calculate_match_score(self, job_description: str) -> Dict:
        """Calculate comprehensive match score"""
        jd_keywords = self.extract_jd_keywords(job_description)

        results = {
            'overall_score': 0,
            'technical_match': 0,
            'soft_skills_match': 0,
            'domain_match': 0,
            'experience_fit': 100,
            'missing_keywords': [],
            'matched_keywords': [],
            'suggestions': [],
            'keyword_density': {}
        }

        # Experience fit check
        exp_fit = self.check_experience_fit(job_description)
        results['experience_fit'] = exp_fit['score']
        if not exp_fit['fit']:
            results['suggestions'].append(
                f"Job requires {exp_fit['required_years']}+ years - you have {self.candidate_years}"
            )

        total_keywords = 0
        total_matched = 0

        for category, keywords in jd_keywords.items():
            category_matched = 0
            category_total = len(keywords)

            for keyword in keywords:
                total_keywords += 1
                keyword_lower = keyword.lower()
                normalized_jd = self.normalize_skill(keyword_lower)

                # Check if skill or any synonym is in resume
                in_resume = False
                for resume_skill in self.all_resume_skills:
                    normalized_resume = self.normalize_skill(resume_skill)
                    if normalized_jd == normalized_resume:
                        in_resume = True
                        break

                # Also check raw text
                if not in_resume:
                    in_resume = keyword_lower in self.resume_text

                if in_resume:
                    total_matched += 1
                    category_matched += 1
                    results['matched_keywords'].append(keyword)
                else:
                    results['missing_keywords'].append(keyword)

            if category_total > 0:
                category_score = (category_matched / category_total) * 100
                if category == 'technical_skills':
                    results['technical_match'] = round(category_score, 1)
                elif category == 'soft_skills':
                    results['soft_skills_match'] = round(category_score, 1)
                elif category == 'domain_knowledge':
                    results['domain_match'] = round(category_score, 1)

        # Weighted scoring
        if total_keywords > 0:
            weighted_score = (
                results['technical_match'] * 0.50 +
                results['soft_skills_match'] * 0.20 +
                results['domain_match'] * 0.20 +
                results['experience_fit'] * 0.10
            )
            results['overall_score'] = round(min(weighted_score, 100), 1)

        results['suggestions'] = self._generate_suggestions(results['missing_keywords'])
        return results

    def _generate_suggestions(self, missing_keywords: List[str]) -> List[str]:
        """Generate actionable suggestions for missing keywords"""
        suggestions = []

        # Group missing keywords by category
        cloud_keywords = [k for k in missing_keywords if k in ['aws', 'gcp', 'azure', 's3', 'lambda', 'ec2']]
        ml_keywords = [k for k in missing_keywords if k in ['tensorflow', 'pytorch', 'deep learning', 'nlp']]
        viz_keywords = [k for k in missing_keywords if k in ['tableau', 'power bi', 'looker', 'sigma']]
        db_keywords = [k for k in missing_keywords if k in ['snowflake', 'bigquery', 'databricks', 'redshift']]

        if cloud_keywords:
            suggestions.append(f"Add cloud experience: {', '.join(cloud_keywords[:3])}")
        if ml_keywords:
            suggestions.append(f"Highlight ML projects: {', '.join(ml_keywords[:3])}")
        if viz_keywords:
            suggestions.append(f"Mention BI tools: {', '.join(viz_keywords[:3])}")
        if db_keywords:
            suggestions.append(f"Include data platforms: {', '.join(db_keywords[:3])}")

        remaining = [k for k in missing_keywords if k not in 
                    cloud_keywords + ml_keywords + viz_keywords + db_keywords]
        if remaining:
            suggestions.append(f"Consider adding: {', '.join(remaining[:5])}")

        return suggestions

    def get_ats_score(self, job_description: str) -> Dict:
        """Calculate ATS compatibility score"""
        match_results = self.calculate_match_score(job_description)

        ats_checks = {
            'has_contact_info': bool(re.search(r'\d{3}[-.]?\d{3}[-.]?\d{4}', self.resume_text)),
            'has_email': bool(re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', self.resume_text)),
            'has_education': any(word in self.resume_text for word in ['bachelor', 'master', 'degree', 'university', 'college']),
            'has_dates': bool(re.search(r'(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s*\d{4}', self.resume_text)),
            'format_check': len(self.resume_text) > 1000,
            'has_skills_section': 'technical skills' in self.resume_text or 'skills' in self.resume_text,
            'has_experience_section': 'experience' in self.resume_text,
            'has_bullet_points': '-' in self.resume_text or '•' in self.resume_text
        }

        ats_score = sum(ats_checks.values()) / len(ats_checks) * 100

        return {
            'match_score': match_results['overall_score'],
            'ats_format_score': round(ats_score, 1),
            'technical_match': match_results['technical_match'],
            'soft_skills_match': match_results['soft_skills_match'],
            'domain_match': match_results['domain_match'],
            'experience_fit': match_results['experience_fit'],
            'missing_keywords': match_results['missing_keywords'],
            'matched_keywords': match_results['matched_keywords'],
            'suggestions': match_results['suggestions'],
            'experience_required': self.check_experience_fit(job_description),
            'ats_checks': ats_checks
        }

    def get_optimization_plan(self, job_description: str) -> Dict:
        """Generate specific optimization plan to reach target scores"""
        analysis = self.get_ats_score(job_description)

        plan = {
            'current_match': analysis['match_score'],
            'current_ats': analysis['ats_format_score'],
            'target_match': 95,
            'target_ats': 95,
            'keywords_to_add': analysis['missing_keywords'][:10],
            'keywords_to_emphasize': analysis['matched_keywords'][:10],
            'bullet_rewrites': [],
            'summary_tweaks': []
        }

        # Generate bullet point rewrite suggestions
        for keyword in analysis['missing_keywords'][:5]:
            if keyword in ['python', 'sql', 'spark', 'aws', 'snowflake']:
                plan['bullet_rewrites'].append({
                    'keyword': keyword,
                    'suggestion': f"Add a bullet point highlighting your {keyword.upper()} experience with quantified impact"
                })

        # Generate summary tweaks
        if analysis['missing_keywords']:
            plan['summary_tweaks'].append(
                f"Mention expertise in: {', '.join(analysis['missing_keywords'][:3])}"
            )

        return plan
