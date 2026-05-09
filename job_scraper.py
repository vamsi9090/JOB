"""
Job Scraper V3 - Fixed US filtering, work mode, time frame, and H1B detection
"""
import requests
import re
import time
from typing import List, Dict
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
import urllib.parse

class JobScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        })

        # Comprehensive US states and major cities
        self.us_states = {
            'alabama', 'alaska', 'arizona', 'arkansas', 'california', 'colorado',
            'connecticut', 'delaware', 'florida', 'georgia', 'hawaii', 'idaho',
            'illinois', 'indiana', 'iowa', 'kansas', 'kentucky', 'louisiana',
            'maine', 'maryland', 'massachusetts', 'michigan', 'minnesota',
            'mississippi', 'missouri', 'montana', 'nebraska', 'nevada',
            'new hampshire', 'new jersey', 'new mexico', 'new york',
            'north carolina', 'north dakota', 'ohio', 'oklahoma', 'oregon',
            'pennsylvania', 'rhode island', 'south carolina', 'south dakota',
            'tennessee', 'texas', 'utah', 'vermont', 'virginia', 'washington',
            'west virginia', 'wisconsin', 'wyoming', 'dc', 'district of columbia'
        }

        self.us_cities = {
            'atlanta', 'austin', 'boston', 'chicago', 'dallas', 'denver',
            'detroit', 'houston', 'indianapolis', 'jacksonville', 'las vegas',
            'los angeles', 'miami', 'nashville', 'new york', 'philadelphia',
            'phoenix', 'portland', 'san antonio', 'san diego', 'san francisco',
            'san jose', 'seattle', 'washington dc', 'baltimore', 'charlotte',
            'columbus', 'fort worth', 'memphis', 'milwaukee', 'oklahoma city',
            'raleigh', 'sacramento', 'salt lake city', 'tucson', 'fresno',
            'mesa', 'long beach', 'kansas city', 'omaha', 'colorado springs',
            'virginia beach', 'oakland', 'minneapolis', 'tulsa', 'wichita',
            'new orleans', 'arlington', 'bakersfield', 'tampa', 'aurora',
            'anaheim', 'santa ana', 'st louis', 'riverside', 'corpus christi',
            'lexington', 'pittsburgh', 'anchorage', 'stockton', 'cincinnati',
            'saint paul', 'toledo', 'newark', 'greensboro', 'plano', 'henderson',
            'lincoln', 'buffalo', 'jersey city', 'chula vista', 'fort wayne',
            'orlando', 'st petersburg', 'chandler', 'laredo', 'norfolk', 'durham',
            'madison', 'lubbock', 'irvine', 'winston salem', 'gilbert', 'garland',
            'hialeah', 'reno', 'chesapeake', 'baton rouge', 'irving', 'scottsdale',
            'north las vegas', 'fremont', 'boise', 'richmond', 'spokane', 'birmingham',
            'modesto', 'fayetteville', 'tacoma', 'oxnard', 'fontana', 'yonkers',
            'akron', 'huntington beach', 'little rock', 'augusta', 'amarillo',
            'mobile', 'grand rapids', 'salt lake', 'columbia', 'overland park'
        }

        # Non-US countries and cities to EXCLUDE
        self.non_us_indicators = {
            'uk', 'united kingdom', 'england', 'london', 'manchester', 'birmingham uk',
            'canada', 'toronto', 'vancouver', 'montreal', 'calgary', 'ottawa',
            'germany', 'berlin', 'munich', 'frankfurt', 'hamburg',
            'france', 'paris', 'lyon', 'marseille',
            'australia', 'sydney', 'melbourne', 'brisbane', 'perth',
            'india', 'bangalore', 'mumbai', 'delhi', 'hyderabad', 'chennai', 'pune',
            'china', 'beijing', 'shanghai', 'shenzhen',
            'japan', 'tokyo', 'osaka', 'kyoto',
            'brazil', 'são paulo', 'rio de janeiro', 'brasília',
            'mexico', 'mexico city', 'guadalajara',
            'spain', 'madrid', 'barcelona',
            'italy', 'rome', 'milan',
            'netherlands', 'amsterdam', 'rotterdam',
            'singapore', 'ireland', 'dublin', 'poland', 'warsaw',
            'sweden', 'stockholm', 'switzerland', 'zurich',
            'austria', 'belgium', 'denmark', 'finland', 'norway', 'portugal',
            'south africa', 'nigeria', 'kenya', 'egypt', 'israel', 'turkey',
            'uae', 'dubai', 'abu dhabi', 'saudi arabia', 'qatar', 'kuwait', 'oman',
            'argentina', 'chile', 'colombia', 'peru', 'venezuela',
            'malaysia', 'indonesia', 'thailand', 'philippines', 'vietnam',
            'south korea', 'seoul', 'taiwan', 'taipei', 'hong kong',
            'new zealand', 'auckland', 'wellington',
            'russia', 'moscow', 'ukraine', 'kyiv', 'czech republic', 'prague',
            'hungary', 'romania', 'bulgaria', 'croatia', 'serbia', 'slovenia',
            'slovakia', 'lithuania', 'latvia', 'estonia', 'greece', 'cyprus', 'malta',
            'pakistan', 'bangladesh', 'sri lanka', 'nepal', 'myanmar',
            'cambodia', 'laos', 'mongolia', 'kazakhstan', 'uzbekistan'
        }

        # Known US companies (for remote job validation)
        self.us_companies = {
            'google', 'microsoft', 'amazon', 'apple', 'meta', 'facebook', 'netflix',
            'uber', 'lyft', 'airbnb', 'doordash', 'instacart', 'stripe', 'square',
            'twitter', 'linkedin', 'salesforce', 'oracle', 'adobe', 'intuit',
            'paypal', 'ebay', 'shopify', 'spotify', 'slack', 'zoom',
            'twilio', 'datadog', 'snowflake', 'databricks', 'palantir',
            'coinbase', 'robinhood', 'plaid', 'brex', 'notion', 'figma',
            'openai', 'anthropic', 'cohere', 'hugging face', 'stability ai',
            'nvidia', 'intel', 'amd', 'qualcomm', 'broadcom', 'cisco',
            'ibm', 'dell', 'hp', 'lenovo', 'asus', 'acer',
            'walmart', 'target', 'costco', 'home depot', 'lowes',
            'best buy', 'macy', 'nordstrom', 'gap', 'nike', 'adidas',
            'jpmorgan', 'goldman sachs', 'morgan stanley', 'bank of america',
            'wells fargo', 'citi', 'capital one', 'american express',
            'verizon', 'at&t', 't-mobile', 'comcast', 'charter',
            'exxon', 'chevron', 'shell', 'bp', 'conocophillips',
            'boeing', 'lockheed martin', 'northrop grumman', 'raytheon',
            'general electric', 'general motors', 'ford', 'tesla', 'rivian',
            'johnson & johnson', 'pfizer', 'merck', 'abbvie', 'eli lilly',
            'unitedhealth', 'cigna', 'anthem', 'aetna', 'humana',
            'procter & gamble', 'pepsico', 'coca cola', 'kraft heinz',
            'mcdonald', 'starbucks', 'chipotle', 'domino', 'yum brands'
        }

    def is_us_job(self, job: Dict) -> bool:
        """STRICT US job detection - only returns True when CONFIDENT"""
        location = job.get('location', '').lower().strip()
        title = job.get('title', '').lower()
        company = job.get('company', '').lower()
        description = job.get('description', '').lower()

        # Check for explicit non-US indicators first
        for indicator in self.non_us_indicators:
            if indicator in location or indicator in title:
                return False

        # Check for US state names in location
        for state in self.us_states:
            if state in location:
                return True

        # Check for US city names
        for city in self.us_cities:
            if city in location:
                return True

        # Check for explicit US indicators
        us_patterns = ['united states', 'usa', 'u.s.', 'us', 'america']
        for pattern in us_patterns:
            if pattern in location:
                return True

        # For remote jobs, check if company is known US company
        if 'remote' in location or 'work from home' in location or 'wfh' in location:
            # Check if location explicitly mentions non-US
            for indicator in self.non_us_indicators:
                if indicator in location:
                    return False

            # Check if company is known US company
            for us_corp in self.us_companies:
                if us_corp in company:
                    return True

            # If remote and no non-US indicators, check description for US-only language
            us_only_phrases = ['us citizen', 'us citizens', 'authorized to work in the us',
                             'must be located in', 'must reside in']
            for phrase in us_only_phrases:
                if phrase in description:
                    return True

            # If location is just "Remote" or "United States" with no other indicators
            if location in ['remote', 'united states', 'usa', 'us', 'anywhere']:
                return True

            # If we can't determine, EXCLUDE (strict mode)
            return False

        # If location contains specific non-US patterns
        non_us_patterns = [r'\buk\b', r'\bca\b(?!lifornia)', r'\bin\b(?!diana)', 
                          r'\bde\b(?!laware)', r'\bfr\b', r'\bes\b', r'\bbr\b',
                          r'\bco\b(?!lorado|nnecticut)', r'\bmi\b(?!chigan|ami)']
        for pattern in non_us_patterns:
            if re.search(pattern, location):
                return False

        # Default: EXCLUDE when uncertain (strict mode)
        return False

    def check_h1b_sponsorship(self, job: Dict, h1b_filter: str = "any") -> bool:
        """Check H1B sponsorship status based on filter"""
        if h1b_filter == "any":
            return True

        title = job.get('title', '').lower()
        description = job.get('description', '').lower()
        company = job.get('company', '').lower()
        full_text = title + " " + description + " " + company

        h1b_keywords = [
            "h1b", "h-1b", "h1-b", "sponsor", "sponsorship", "visa sponsorship",
            "work visa", "employment visa", "h1b transfer", "e-verify", "everify",
            "green card sponsorship", "gc sponsorship", "tn visa", "opt", "cpt", "stem opt"
        ]

        no_sponsor_keywords = [
            "no sponsorship", "no visa", "us citizen", "us citizens only",
            "green card only", "gc only", "permanent resident", "authorized to work",
            "no h1b", "does not sponsor", "unable to sponsor", "not sponsor",
            "citizenship required", "security clearance", "ts/sci"
        ]

        has_h1b = any(kw in full_text for kw in h1b_keywords)
        has_no_sponsor = any(kw in full_text for kw in no_sponsor_keywords)

        if h1b_filter == "h1b_only":
            # Must explicitly mention sponsorship
            return has_h1b and not has_no_sponsor
        elif h1b_filter == "no_sponsor":
            # Must explicitly say no sponsorship OR must not mention sponsorship at all
            return has_no_sponsor or not has_h1b

        return True

    def matches_work_mode(self, job: Dict, work_mode: str) -> bool:
        """Accurate work mode detection with multiple signals"""
        if work_mode == "all":
            return True

        title = job.get('title', '').lower()
        location = job.get('location', '').lower()
        description = job.get('description', '').lower()
        full_text = title + " " + location + " " + description

        if work_mode == "remote":
            remote_signals = ['remote', 'work from home', 'wfh', 'fully remote', 
                            '100% remote', 'anywhere', 'distributed team']
            hybrid_signals = ['hybrid', 'partially remote', '2-3 days', '3 days', 
                            'flexible schedule', 'in-office']

            has_remote = any(s in full_text for s in remote_signals)
            has_hybrid = any(s in full_text for s in hybrid_signals)

            # Must have remote signal AND not be hybrid
            if has_remote and not has_hybrid:
                return True

            # If location is just "Remote" or "United States" with no city
            if location.strip() in ['remote', 'united states', 'usa', 'us', 'anywhere']:
                return True

            return False

        elif work_mode == "onsite":
            onsite_signals = ['on-site', 'onsite', 'in-office', 'in office', 
                            'on site', 'office based', 'office-based']
            remote_signals = ['remote', 'work from home', 'wfh', 'hybrid']

            has_onsite = any(s in full_text for s in onsite_signals)
            has_remote = any(s in full_text for s in remote_signals)

            # Must explicitly mention onsite AND not mention remote/hybrid
            return has_onsite and not has_remote

        elif work_mode == "hybrid":
            hybrid_signals = ['hybrid', 'partially remote', '2-3 days', '3 days in office',
                            'flexible', 'split time', 'partial remote', 'mix of remote']

            return any(s in full_text for s in hybrid_signals)

        return True

    def check_experience_requirement(self, job: Dict, max_years: int = 5) -> bool:
        """Unified experience check - returns True if job is suitable"""
        title = job.get('title', '').lower()
        description = job.get('description', '').lower()
        full_text = title + " " + description

        # Check title for senior indicators first
        senior_titles = ['senior', 'sr.', 'sr ', 'staff', 'principal', 'lead ', 
                        'director', 'vp ', 'vice president', 'head of', 'chief',
                        'manager', 'architect', 'fellow', 'distinguished']
        for indicator in senior_titles:
            if indicator in title:
                return False

        # Check for explicit year requirements in description
        patterns = [
            r'(?:minimum|min|at least|requires?|required)\s*(\d+)\+?\s*years?',
            r'(\d+)\+?\s*years?\s*(?:of\s*)?experience\s*(?:required|preferred|needed)',
            r'experience[\s:]*(?:required|needed)[\s:]*(\d+)\+?\s*years?',
            r'(\d+)\+?\s*years?\s*(?:in|of)\s*(?:relevant|related|professional|industry)',
        ]

        for pattern in patterns:
            matches = re.findall(pattern, full_text)
            for match in matches:
                try:
                    years = int(match)
                    if years > max_years:
                        return False
                except:
                    pass

        return True

    def _parse_time_ago(self, time_text: str) -> int:
        """Parse time text to hours ago"""
        if not time_text:
            return 24  # Default to 24h if unknown

        time_text = time_text.lower().strip()

        # Minutes
        match = re.search(r'(\d+)\s*minute', time_text)
        if match:
            return max(1, int(match.group(1)) // 60)

        # Hours
        match = re.search(r'(\d+)\s*hour', time_text)
        if match:
            return int(match.group(1))

        # Days
        match = re.search(r'(\d+)\s*day', time_text)
        if match:
            return int(match.group(1)) * 24

        # Weeks
        match = re.search(r'(\d+)\s*week', time_text)
        if match:
            return int(match.group(1)) * 24 * 7

        # Just now / recently
        if any(word in time_text for word in ['just now', 'moments ago', 'recently']):
            return 0

        return 24

    def _calculate_hours_ago(self, date_string: str) -> int:
        """Calculate hours ago from date string"""
        if not date_string:
            return 24

        formats = [
            '%a, %d %b %Y %H:%M:%S %Z',
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%d %H:%M:%S',
            '%d %b %Y',
            '%b %d, %Y'
        ]

        for fmt in formats:
            try:
                dt = datetime.strptime(date_string.strip(), fmt)
                diff = datetime.now() - dt
                return max(0, int(diff.total_seconds() // 3600))
            except:
                continue

        return 24

    def search_linkedin(self, job_title: str, location: str = "United States", hours: int = 24) -> List[Dict]:
        """Search LinkedIn jobs with time filter"""
        jobs = []
        try:
            seconds = hours * 3600
            params = {
                'keywords': job_title,
                'location': location,
                'f_TPR': f'r{seconds}',
                'f_JT': 'F',
                'f_E': '2,3',
                'sortBy': 'DD',
                'start': 0
            }
            url = f"https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?{urllib.parse.urlencode(params)}"
            response = self.session.get(url, timeout=15)

            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                job_cards = soup.find_all('div', class_='base-card')

                for card in job_cards[:25]:
                    try:
                        title_elem = card.find('h3', class_='base-search-card__title')
                        company_elem = card.find('h4', class_='base-search-card__subtitle')
                        location_elem = card.find('span', class_='job-search-card__location')
                        link_elem = card.find('a', class_='base-card__full-link')
                        time_elem = card.find('time', class_='job-search-card__listdate')

                        if title_elem and company_elem:
                            posted_time = time_elem['datetime'] if time_elem and time_elem.has_attr('datetime') else datetime.now().isoformat()
                            hours_ago = self._parse_time_ago(time_elem.text if time_elem else "")

                            job = {
                                'title': title_elem.text.strip(),
                                'company': company_elem.text.strip(),
                                'location': location_elem.text.strip() if location_elem else location,
                                'url': link_elem['href'] if link_elem and link_elem.has_attr('href') else '',
                                'posted_time': posted_time,
                                'hours_ago': hours_ago,
                                'source': 'LinkedIn',
                                'description': '',
                                'job_id': self._extract_job_id(link_elem['href']) if link_elem and link_elem.has_attr('href') else ''
                            }
                            jobs.append(job)
                    except Exception:
                        continue
        except Exception as e:
            print(f"   ⚠ LinkedIn error: {e}")

        return jobs

    def search_indeed(self, job_title: str, location: str = "Remote", hours: int = 24) -> List[Dict]:
        """Search Indeed RSS feed"""
        jobs = []
        try:
            query = urllib.parse.quote(job_title)
            loc = urllib.parse.quote(location)
            url = f"https://rss.indeed.com/rss?q={query}&l={loc}&fromage=1&sort=date"
            response = self.session.get(url, timeout=15)

            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'xml')
                items = soup.find_all('item')

                for item in items[:25]:
                    try:
                        title = item.find('title')
                        company = item.find('source')
                        link = item.find('link')
                        desc = item.find('description')
                        pub_date = item.find('pubDate')

                        if title and company:
                            pub_date_str = pub_date.text if pub_date else datetime.now().isoformat()
                            hours_ago = self._calculate_hours_ago(pub_date_str)

                            # Skip if older than requested hours
                            if hours_ago > hours:
                                continue

                            job = {
                                'title': title.text.strip().split(' - ')[0] if ' - ' in title.text else title.text.strip(),
                                'company': company.text.strip(),
                                'location': location,
                                'url': link.text.strip() if link else '',
                                'posted_time': pub_date_str,
                                'hours_ago': hours_ago,
                                'source': 'Indeed',
                                'description': desc.text if desc else '',
                                'job_id': ''
                            }
                            jobs.append(job)
                    except Exception:
                        continue
        except Exception as e:
            print(f"   ⚠ Indeed error: {e}")

        return jobs

    def search_glassdoor(self, job_title: str, location: str = "Remote", hours: int = 24) -> List[Dict]:
        """Search Glassdoor jobs"""
        jobs = []
        try:
            query = urllib.parse.quote(job_title)
            url = f"https://www.glassdoor.com/Job/jobs.htm?suggestCount=0&suggestChosen=false&clickSource=searchBtn&typedKeyword={query}&sc.keyword={query}&locT=N&locId=1&jobType="
            response = self.session.get(url, timeout=15)

            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                job_cards = soup.find_all('li', {'data-test': 'jobListing'})

                for card in job_cards[:20]:
                    try:
                        title_elem = card.find('a', {'data-test': 'job-title'})
                        company_elem = card.find('span', {'data-test': 'employer-name'})
                        location_elem = card.find('span', {'data-test': 'emp-location'})
                        age_elem = card.find('div', {'data-test': 'job-age'})

                        if title_elem:
                            hours_ago = self._parse_time_ago(age_elem.text if age_elem else "")

                            # Skip if older than requested hours
                            if hours_ago > hours:
                                continue

                            job = {
                                'title': title_elem.text.strip(),
                                'company': company_elem.text.strip() if company_elem else 'Unknown',
                                'location': location_elem.text.strip() if location_elem else location,
                                'url': 'https://www.glassdoor.com' + title_elem['href'] if title_elem.has_attr('href') else '',
                                'posted_time': datetime.now().isoformat(),
                                'hours_ago': hours_ago,
                                'source': 'Glassdoor',
                                'description': '',
                                'job_id': ''
                            }
                            jobs.append(job)
                    except Exception:
                        continue
        except Exception as e:
            print(f"   ⚠ Glassdoor error: {e}")

        return jobs

    def search_ziprecruiter(self, job_title: str, location: str = "Remote", hours: int = 24) -> List[Dict]:
        """Search ZipRecruiter jobs"""
        jobs = []
        try:
            query = urllib.parse.quote(job_title)
            loc = urllib.parse.quote(location)
            days = max(1, hours // 24 + (1 if hours % 24 > 0 else 0))
            url = f"https://www.ziprecruiter.com/candidate/search?search={query}&location={loc}&days={days}"
            response = self.session.get(url, timeout=15)

            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                job_cards = soup.find_all('article', {'data-testid': 'job-card'})

                for card in job_cards[:20]:
                    try:
                        title_elem = card.find('h2', {'data-testid': 'job-title'})
                        company_elem = card.find('a', {'data-testid': 'company-name'})
                        location_elem = card.find('span', {'data-testid': 'job-location'})
                        link_elem = card.find('a', {'data-testid': 'job-title-link'})
                        age_elem = card.find('span', {'data-testid': 'job-age'})

                        if title_elem:
                            hours_ago = self._parse_time_ago(age_elem.text if age_elem else "")

                            # Skip if older than requested hours
                            if hours_ago > hours:
                                continue

                            job = {
                                'title': title_elem.text.strip(),
                                'company': company_elem.text.strip() if company_elem else 'Unknown',
                                'location': location_elem.text.strip() if location_elem else location,
                                'url': link_elem['href'] if link_elem and link_elem.has_attr('href') else '',
                                'posted_time': datetime.now().isoformat(),
                                'hours_ago': hours_ago,
                                'source': 'ZipRecruiter',
                                'description': '',
                                'job_id': ''
                            }
                            jobs.append(job)
                    except Exception:
                        continue
        except Exception as e:
            print(f"   ⚠ ZipRecruiter error: {e}")

        return jobs

    def get_job_description(self, job_url: str, source: str) -> str:
        """Fetch job description with multiple fallback strategies"""
        if not job_url:
            return ""

        try:
            response = self.session.get(job_url, timeout=15)
            if response.status_code != 200:
                return ""

            soup = BeautifulSoup(response.text, 'html.parser')

            # Source-specific selectors
            selectors = {
                'LinkedIn': [
                    'div.description__text',
                    'div.show-more-less-html__markup',
                    '[data-test-id="job-description"]'
                ],
                'Indeed': [
                    '#jobDescriptionText',
                    'div.jobsearch-jobDescriptionText',
                    '[data-testid="jobDescriptionText"]'
                ],
                'Glassdoor': [
                    'div.jobDescriptionContent',
                    '[data-test="jobDescriptionText"]',
                    '.desc'
                ],
                'ZipRecruiter': [
                    '[data-testid="job-description"]',
                    '.jobDescriptionSection',
                    '.description'
                ]
            }

            # Try source-specific selectors first
            for selector in selectors.get(source, []):
                desc = soup.select_one(selector)
                if desc:
                    text = desc.get_text(separator='\n', strip=True)
                    if len(text) > 100:
                        return text

            # Generic fallback selectors
            generic_selectors = [
                '[class*="description"]',
                '[class*="job-desc"]',
                '[id*="description"]',
                'section:has(h2:contains("Description"))',
                'main article'
            ]

            for selector in generic_selectors:
                try:
                    desc = soup.select_one(selector)
                    if desc:
                        text = desc.get_text(separator='\n', strip=True)
                        if len(text) > 100:
                            return text
                except:
                    continue

            return ""
        except Exception:
            return ""

    def _extract_job_id(self, url: str) -> str:
        """Extract job ID from URL"""
        if not url:
            return ''
        match = re.search(r'view/(\d+)', url)
        return match.group(1) if match else ''

    def search_all_sources(self, job_titles: List[str], locations: List[str],
                          hours: int = 24, us_only: bool = True,
                          work_mode: str = "all", max_exp_years: int = 5,
                          h1b_filter: str = "any") -> List[Dict]:
        """Search all job sources with comprehensive filtering"""
        all_jobs = []

        print(f"\n🔍 Searching for jobs posted in last {hours} hour(s)...")
        print(f"   📍 US Only: {'YES' if us_only else 'NO'}")
        print(f"   🏢 Work Mode: {work_mode.upper()}")
        print(f"   ⏰ Time Frame: Last {hours}h")
        print(f"   📊 Max Experience: {max_exp_years} years")
        print(f"   🛂 H1B Filter: {h1b_filter.upper()}")
        print()

        for title in job_titles:
            for location in locations[:2]:
                print(f"   🔵 LinkedIn: '{title}' in {location}...")
                jobs = self.search_linkedin(title, location, hours)
                all_jobs.extend(jobs)
                time.sleep(1)

                print(f"   🟠 Indeed: '{title}' in {location}...")
                jobs = self.search_indeed(title, location, hours)
                all_jobs.extend(jobs)
                time.sleep(1)

                print(f"   🟢 Glassdoor: '{title}' in {location}...")
                jobs = self.search_glassdoor(title, location, hours)
                all_jobs.extend(jobs)
                time.sleep(1)

                print(f"   🟣 ZipRecruiter: '{title}' in {location}...")
                jobs = self.search_ziprecruiter(title, location, hours)
                all_jobs.extend(jobs)
                time.sleep(1)

        # Remove duplicates using fuzzy matching
        unique_jobs = self._deduplicate_jobs(all_jobs)
        print(f"\n📊 Raw jobs found: {len(all_jobs)}")
        print(f"📊 After deduplication: {len(unique_jobs)}")

        # Apply US filter
        if us_only:
            before = len(unique_jobs)
            unique_jobs = [j for j in unique_jobs if self.is_us_job(j)]
            removed = before - len(unique_jobs)
            print(f"🇺🇸 After US filter: {len(unique_jobs)} (removed {removed} non-US)")

        # Apply work mode filter
        if work_mode != "all":
            before = len(unique_jobs)
            unique_jobs = [j for j in unique_jobs if self.matches_work_mode(j, work_mode)]
            removed = before - len(unique_jobs)
            print(f"🏢 After work mode filter: {len(unique_jobs)} (removed {removed})")

        # Apply experience filter
        before = len(unique_jobs)
        unique_jobs = [j for j in unique_jobs if self.check_experience_requirement(j, max_exp_years)]
        removed = before - len(unique_jobs)
        print(f"📈 After experience filter: {len(unique_jobs)} (removed {removed} senior roles)")

        # Apply H1B filter
        before = len(unique_jobs)
        unique_jobs = [j for j in unique_jobs if self.check_h1b_sponsorship(j, h1b_filter)]
        removed = before - len(unique_jobs)
        print(f"🛂 After H1B filter: {len(unique_jobs)} (removed {removed})")

        # Sort by recency (newest first)
        unique_jobs.sort(key=lambda x: x.get('hours_ago', 999))

        print(f"\n✅ Found {len(unique_jobs)} unique US job postings matching all criteria")
        return unique_jobs

    def _deduplicate_jobs(self, jobs: List[Dict]) -> List[Dict]:
        """Remove duplicate jobs using fuzzy matching"""
        unique = []
        seen_signatures = []

        for job in jobs:
            title = job.get('title', '').lower().strip()
            company = job.get('company', '').lower().strip()
            location = job.get('location', '').lower().strip()

            # Create signature
            sig = f"{title}|{company}|{location}"

            # Check for near-duplicates
            is_duplicate = False
            for seen_sig in seen_signatures:
                seen_parts = seen_sig.split('|')
                current_parts = sig.split('|')

                # If title and company match closely, it's a duplicate
                title_sim = self._string_similarity(current_parts[0], seen_parts[0])
                company_sim = self._string_similarity(current_parts[1], seen_parts[1])

                if title_sim > 0.85 and company_sim > 0.85:
                    is_duplicate = True
                    break

            if not is_duplicate:
                seen_signatures.append(sig)
                unique.append(job)

        return unique

    def _string_similarity(self, s1: str, s2: str) -> float:
        """Calculate simple string similarity"""
        if not s1 or not s2:
            return 0.0

        # Simple Jaccard similarity on words
        words1 = set(s1.split())
        words2 = set(s2.split())

        if not words1 or not words2:
            return 0.0

        intersection = words1 & words2
        union = words1 | words2

        return len(intersection) / len(union)
