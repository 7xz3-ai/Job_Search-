# AI Job Application Agent

Automates job searching, AI-powered match evaluation, and ATS form filling.

## Setup

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Install Playwright browsers (Chromium is enough)
playwright install chromium

# 4. Configure your API key
cp .env.example .env
# Edit .env and set ANTHROPIC_API_KEY or OPENAI_API_KEY
```

## Phase 1 — AI Matcher

Evaluates how well your profile matches a job description and generates a
tailored cover letter.

```bash
python scripts/ai_matcher.py
```

Output: a match score (0-100), reasoning, and a cover letter printed to the
terminal and saved to `match_result.json`.

To evaluate a different job description, edit the `DUMMY_JOB_DESCRIPTION`
variable in `scripts/ai_matcher.py` or call `run(job_description="...")` from
your own code.

## Phase 2 — Greenhouse Form Filler

Opens a Greenhouse application page in a browser and fills the standard fields
from your profile. Stops before submitting.

```bash
# With a real Greenhouse URL:
python scripts/greenhouse_filler.py https://boards.greenhouse.io/company/jobs/12345

# Or with the built-in placeholder URL (will show field-not-found warnings):
python scripts/greenhouse_filler.py
```

The browser stays open for 60 seconds so you can review the filled form.

## Project Structure

```
user_profile.json          # Your professional profile data
requirements.txt           # Python dependencies
.env.example               # API key template
scripts/
  ai_matcher.py            # Phase 1: LLM-based job matching
  greenhouse_filler.py     # Phase 2: Playwright ATS form filler
```
