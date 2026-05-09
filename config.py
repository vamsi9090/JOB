"""
Vamshi's Job Agent - Configuration
All customizable settings in one place
"""

# ==========================================
# CANDIDATE PROFILE
# ==========================================
CONTACT_INFO = {
    "name": "Amrutha Vamshi Goud",
    "location": "Atlanta, GA",
    "phone": "940-843-6478",
    "email": "avamshigoud123@gmail.com",
    "linkedin": "",
    "github": "",
    "portfolio": ""
}

# ==========================================
# SCREENING & FILTERING
# ==========================================
# Minimum match score to pass initial screening (0-100)
INITIAL_SCREENING_SCORE = 65

# Top N jobs to generate tailored resumes for
TOP_N_RESUMES = 15

# Maximum years of experience required (exclude jobs above this)
MAX_YEARS_REQUIRED = 5

# ==========================================
# LOCATION & WORK MODE
# ==========================================
# Strict US-only filtering
US_ONLY = True

# Work mode preference: "remote", "onsite", "hybrid", or "all"
WORK_MODE = "all"

# ==========================================
# TIME FRAME
# ==========================================
# Hours back to search: 1, 3, 6, 12, 24
HOURS_BACK = 24

# ==========================================
# H1B SPONSORSHIP FILTER
# ==========================================
# "h1b_only"    = Only jobs that explicitly mention H1B sponsorship
# "no_sponsor"  = Only jobs that do NOT mention sponsorship (US citizens/GC only)
# "any"         = All jobs regardless of sponsorship status (default)
H1B_FILTER = "any"

# ==========================================
# JOB TITLES - EXACT vs RELATED SEARCH
# ==========================================
# When user selects a specific role, should we search exact title only or include related?
SEARCH_MODE = "related"  # "exact" or "related"

ALL_JOB_TITLES = [
    "Data Analyst",
    "Data Scientist", 
    "Data Engineer",
    "Analytics Engineer",
    "Machine Learning Engineer",
    "AI Engineer",
    "Business Intelligence Analyst",
    "Data Analytics Engineer",
    "ML Engineer",
    "Applied Scientist",
    "Quantitative Analyst",
    "Research Analyst",
    "Product Analyst",
    "Growth Analyst",
    "Marketing Analyst",
    "Operations Analyst",
    "Financial Analyst",
    "Risk Analyst",
    "Statistical Analyst",
    "Reporting Analyst"
]

# Role selection menu
SPECIFIC_ROLES = {
    "1": ("Data Analyst", ["Data Analyst", "Reporting Analyst", "Business Analyst", "Product Analyst", "Operations Analyst"]),
    "2": ("Data Scientist", ["Data Scientist", "Machine Learning Engineer", "ML Engineer", "Applied Scientist", "Quantitative Analyst", "Research Scientist"]),
    "3": ("Data Engineer", ["Data Engineer", "Analytics Engineer", "Data Analytics Engineer", "ETL Developer", "Pipeline Engineer"]),
    "4": ("Analytics Engineer", ["Analytics Engineer", "Data Engineer", "DBT Engineer", "Data Analytics Engineer"]),
    "5": ("Machine Learning Engineer", ["Machine Learning Engineer", "ML Engineer", "AI Engineer", "Deep Learning Engineer", "MLOps Engineer"]),
    "6": ("AI Engineer", ["AI Engineer", "Machine Learning Engineer", "ML Engineer", "Artificial Intelligence Engineer", "Generative AI Engineer"]),
    "7": ("Business Intelligence Analyst", ["Business Intelligence Analyst", "BI Analyst", "BI Developer", "Reporting Analyst", "Tableau Developer"]),
    "8": ("All Related Positions", ALL_JOB_TITLES)
}

# Locations to search
LOCATIONS = ["United States", "Remote"]

# ==========================================
# EXCLUDE PATTERNS
# ==========================================
EXCLUDE_TITLE_PATTERNS = [
    r"senior\s+", r"sr\.?\s+", r"staff\s+", r"principal\s+",
    r"lead\s+", r"manager\s+", r"director\s+", r"vp\s+",
    r"vice president", r"head\s+of", r"chief\s+", r"executive",
    r"10\+?\s*years", r"8\+?\s*years", r"7\+?\s*years",
    r"phd\s+required", r"doctorate", r"postdoc",
    r"staff\s+software", r"distinguished", r"fellow",
    r"architect\s+", r"director\s+of"
]

EXCLUDE_DESCRIPTION_PATTERNS = [
    r"10\+?\s*years", r"8\+?\s*years", r"7\+?\s*years",
    r"15\+?\s*years", r"12\+?\s*years",
    r"phd\s+required", r"doctorate\s+required",
    r"minimum\s+\d+\s*years.*experience",
    r"requires\s+\d+\+?\s*years",
    r"\d+\+?\s*years.*required",
    r"senior\s+level", r"principal\s+level",
    r"staff\s+engineer", r"distinguished\s+engineer",
    r"must\s+have\s+\d+\+?\s*years"
]

# H1B-related keywords for filtering
H1B_SPONSOR_KEYWORDS = [
    "h1b", "h-1b", "h1-b", "sponsor", "sponsorship", "visa sponsorship",
    "work visa", "employment visa", "transfer", "h1b transfer",
    "e-verify", "everify", "green card", "gc sponsorship",
    "tn visa", "opt", "cpt", "stem opt"
]

NO_SPONSOR_KEYWORDS = [
    "no sponsorship", "no visa", "us citizen", "us citizens only",
    "green card only", "gc only", "permanent resident", "authorized to work",
    "no h1b", "does not sponsor", "unable to sponsor", "not sponsor",
    "citizenship required", "security clearance"
]

# ==========================================
# OUTPUT SETTINGS
# ==========================================
GENERATE_WORD_RESUME = True
GENERATE_COVER_LETTER = False  # Phase 2 feature
OPEN_BROWSER = True

# ==========================================
# ATS OPTIMIZATION
# ==========================================
# Target ATS score (will optimize resume to reach this)
TARGET_ATS_SCORE = 95

# Minimum acceptable ATS score
MIN_ATS_SCORE = 90
