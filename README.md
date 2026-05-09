# 🚀 Vamshi's Job Application Agent V3

## What's New in V3

✅ **Strict US-Only Filtering** - No more UK, Brazil, or India jobs slipping through  
✅ **H1B Sponsorship Filter** - Search H1B-only, No-sponsorship, or Any  
✅ **Exact vs Related Role Search** - Choose precise title matching or broader search  
✅ **Continuous Batch Application** - Apply to batch 1 (ranks 1-15), then batch 2 (16-30), etc.  
✅ **Human-Like Resumes** - No AI watermarks, no asterisks, professional natural language  
✅ **Smart Retry on Zero Results** - Interactive menu to adjust settings and retry  
✅ **Match Score Distribution** - See how many jobs fall in each score range  
✅ **Application History Tracking** - Avoid duplicate applications across sessions  

---

## What This Agent Does

This is a **realistic, working** job search assistant that:

🔍 **Searches real job postings** from LinkedIn, Indeed, Glassdoor, ZipRecruiter  
📊 **Analyzes your resume** against job descriptions for keyword matching  
🎯 **Calculates match scores** (0-100%) based on skills alignment  
📝 **Generates tailored Word resumes** (.docx) for each high-match job  
📋 **Tracks all applications** in Excel/CSV format  
🌐 **Opens job application pages** in your browser (you submit manually)  

---

## ⚠️ Honest Limitations

| What It Does | What It CANNOT Do |
|-------------|-------------------|
| Finds REAL jobs from real job boards | ❌ Cannot auto-submit applications (violates TOS) |
| Optimizes resume keywords for ATS | ❌ Cannot guarantee 100% ATS score (proprietary systems) |
| Generates professional Word resumes | ❌ Cannot bypass human recruiter review |
| Tracks your applications | ❌ Cannot guarantee interviews |
| Opens application pages for you | ❌ Cannot solve CAPTCHAs or login flows |

---

## 📁 File Structure

```
vamshi_job_agent/
│
├── job_agent.py              ← Main application (RUN THIS)
├── config.py                 ← Customize your search settings
├── resume_parser.py          ← Extracts skills from your resume
├── job_scraper.py            ← Searches job boards
├── ats_optimizer.py          ← Keyword matching & scoring
├── resume_tailor.py          ← Creates tailored Word resumes
├── application_tracker.py    ← Excel/CSV tracking
│
├── SETUP.bat                 ← One-time setup (Windows)
├── RUN_AGENT.bat             ← One-click run (Windows)
├── README.md                 ← This file
│
├── resumes/
│   └── standard_resume.txt   ← PUT YOUR RESUME HERE
│
├── tailored_resumes/         ← Generated resumes saved here
│   └── resume_company_title.docx
│
├── cover_letters/            ← Generated cover letters (Phase 2)
│
└── data/
    ├── applications.csv      ← Application tracking
    ├── applications.xlsx     ← Formatted Excel version
    └── seen_jobs.txt         ← Previously seen jobs (deduplication)
```

---

## 🚀 Quick Start (Windows)

### Step 1: Setup (One Time)
1. Extract the `vamshi_job_agent` folder to your Desktop
2. Double-click **`SETUP.bat`**
3. Wait for packages to install

### Step 2: Add Your Resume
1. Open `resumes/standard_resume.txt`
2. Paste your resume text (copy from your PDF)
3. Save the file

### Step 3: Customize (Optional)
1. Open `config.py` in Notepad
2. Edit:
   - `CONTACT_INFO` - Your contact details
   - `INITIAL_SCREENING_SCORE` - Match threshold (default 65%)
   - `MAX_YEARS_REQUIRED` - Exclude jobs requiring more years
   - `EXCLUDE_TITLE_PATTERNS` - Add patterns to filter out
3. Save

### Step 4: Run The Agent
**Double-click `RUN_AGENT.bat`**

The agent will guide you through:
1. **Select Role** - Data Analyst, Data Scientist, Data Engineer, etc.
2. **Search Mode** - Exact title only OR related titles
3. **Time Frame** - 1h, 3h, 6h, 12h, or 24h
4. **Work Mode** - Remote, Onsite, Hybrid, or All
5. **H1B Filter** - H1B Only, No Sponsorship, or Any
6. **Search & Screen** - Finds and scores jobs
7. **Apply in Batches** - Batch 1 (ranks 1-15), Batch 2 (16-30), etc.

---

## 📊 Understanding The Output

### Match Score (0-100%)
- **90-100%** 🟢 Excellent match - Strong candidate
- **80-89%** 🟢 Good match - Apply with tailored resume
- **65-79%** 🟡 Decent match - Consider applying
- **Below 65%** 🔴 Weak match - Probably skip

### ATS Score (0-100%)
- Checks resume formatting, contact info, dates, education
- **95%+** = Well-formatted for ATS systems
- **90-94%** = Good, minor improvements possible
- **Below 90%** = Needs formatting fixes

### Time Indicators
- 🔥 = Just posted (0-1 hours)
- ⚡ = Very recent (2-3 hours)
- ⏰ = Recent (4-12 hours)
- 📅 = Within 24 hours

---

## 🎯 How To Use The Tailored Resumes

For each high-match job, the agent creates a `.docx` file:

1. Open the file in Microsoft Word
2. Review the tailored summary (customized for that job type)
3. Check that skills are prioritized based on job requirements
4. Save as PDF if the job site requires PDF format
5. Upload when applying

**The resume is NATURAL and PROFESSIONAL with NO AI indicators.**

---

## 📋 Application Tracking

All applications are logged in:
- `data/applications.csv` (open in Excel)
- `data/applications.xlsx` (formatted)

Track:
- Date applied
- Company & job title
- Match & ATS scores
- Application status
- Resume file used
- H1B sponsorship status
- Follow-up dates

---

## 🔧 Troubleshooting

### "Python not found"
- Install Python 3.8+ from https://python.org
- Check "Add Python to PATH" during installation
- Restart your computer after installation

### "No jobs found"
- Check internet connection
- Try broader time frame (24h or 48h)
- Change work mode to "All"
- Try "All Related Positions" instead of specific role
- Some sites may block scraping (try again later)

### "Resume not found"
- Ensure `resumes/standard_resume.txt` exists
- The file must be plain text (.txt)
- The agent will create a sample if missing

### Word documents won't open
- Install Microsoft Word or LibreOffice
- Or use Google Docs to open .docx files

### Getting non-US jobs
- This should be fixed in V3 with strict filtering
- If you still see non-US jobs, check that `US_ONLY = True` in config.py

---

## 🛡️ Legal & Ethical Notes

- This tool **assists** with job searching, it doesn't replace human effort
- Always review and customize applications before submitting
- Be honest about your skills and experience
- Respect job site Terms of Service
- Do not use bots to auto-submit applications (this tool doesn't do that)

---

## 📞 Your Profile Summary

**Name:** Amrutha Vamshi Goud  
**Experience:** 4+ years in Data Analytics/Engineering  
**Top Skills:** Python, SQL, Spark, Snowflake, BigQuery, DBT, Airflow, AWS, GCP  
**Target Roles:** Data Analyst, Data Scientist, Data Engineer, Analytics Engineer, ML Engineer  
**Location:** Atlanta, GA / Remote  
**H1B Status:** Seeking sponsorship

---

## 🎓 Tips For Better Results

1. **Keep resume updated** - Add new skills as you learn them
2. **Apply quickly** - Jobs posted in last 3 hours have least competition
3. **Use exact search for niche roles** - Use "related" for broader coverage
4. **Follow up** - Use the tracker to follow up after 1 week
5. **Network** - Apply AND reach out to recruiters on LinkedIn
6. **Customize cover letters** - The resume is tailored, add a custom cover letter too
7. **Track everything** - Update statuses in the tracker for better insights

---

## 🔄 Version History

**V3 (Current)** - Strict US filter, H1B filter, exact/related search, continuous batches, human-like resumes, smart retry  
**V2** - Basic filtering, single batch application, AI-marked resumes  
**V1** - Initial prototype

---

**Built for Vamshi** | Data Analytics Engineer | Atlanta, GA
