"""
Phase 1 — AI Job Matcher

Loads your profile and a job description, sends both to an LLM,
and returns a match score (0-100) plus a tailored cover letter.

Supports Anthropic (Claude) or OpenAI (GPT). Set ONE key in .env.
"""

import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

PROFILE_PATH = Path(__file__).resolve().parent.parent / "user_profile.json"

DUMMY_JOB_DESCRIPTION = """
Job Title: Cyber Threat Intelligence Analyst
Company: GlobalShield Security Ltd.
Location: London, UK (Hybrid)

About the Role:
We are looking for a Cyber Threat Intelligence Analyst to join our growing
security operations team. You will be responsible for monitoring the threat
landscape, conducting OSINT research, and producing actionable intelligence
reports for our clients in the media and entertainment sector.

Key Responsibilities:
- Monitor dark web forums, paste sites, and social media for emerging threats.
- Conduct open-source intelligence (OSINT) investigations.
- Produce detailed threat intelligence reports and briefings.
- Collaborate with incident response teams during active security events.
- Maintain and improve automated collection and analysis pipelines.

Requirements:
- 2+ years of experience in threat intelligence or security operations.
- Strong OSINT and analytical skills.
- Familiarity with MITRE ATT&CK framework.
- Experience with DRM protection or anti-piracy is a strong plus.
- BSc in Computer Science, Cybersecurity, or related field.
"""

SYSTEM_PROMPT = """\
You are an expert career advisor and recruitment specialist.
You will receive a candidate profile (JSON) and a job description.

Evaluate how well the candidate matches the role and return ONLY valid JSON
with exactly these keys:
  "match_score": integer 0-100,
  "reasoning": a short paragraph explaining the score,
  "cover_letter": a professional cover letter (3-4 paragraphs) tailored
                  to the job, highlighting the candidate's security and
                  OSINT experience.

Do not include any text outside the JSON object.
"""


def build_user_message(profile: dict, job_description: str) -> str:
    return (
        f"### Candidate Profile\n```json\n{json.dumps(profile, indent=2)}\n```\n\n"
        f"### Job Description\n{job_description}"
    )


def match_with_anthropic(user_message: str) -> dict:
    import anthropic

    client = anthropic.Anthropic()
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2048,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )
    return json.loads(response.content[0].text)


def match_with_openai(user_message: str) -> dict:
    from openai import OpenAI

    client = OpenAI()
    response = client.chat.completions.create(
        model="gpt-4o",
        temperature=0.4,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
    )
    return json.loads(response.choices[0].message.content)


def run(job_description: str | None = None) -> dict:
    profile = json.loads(PROFILE_PATH.read_text())
    jd = job_description or DUMMY_JOB_DESCRIPTION
    user_message = build_user_message(profile, jd)

    if os.getenv("ANTHROPIC_API_KEY"):
        print("[matcher] Using Anthropic (Claude) …")
        result = match_with_anthropic(user_message)
    elif os.getenv("OPENAI_API_KEY"):
        print("[matcher] Using OpenAI (GPT) …")
        result = match_with_openai(user_message)
    else:
        sys.exit(
            "ERROR: Set ANTHROPIC_API_KEY or OPENAI_API_KEY in your .env file."
        )

    return result


def main():
    result = run()

    print(f"\n{'='*60}")
    print(f"  MATCH SCORE: {result['match_score']} / 100")
    print(f"{'='*60}")
    print(f"\nReasoning:\n{result['reasoning']}")
    print(f"\n{'-'*60}\nCover Letter:\n{'-'*60}\n{result['cover_letter']}")

    output_path = Path(__file__).resolve().parent.parent / "match_result.json"
    output_path.write_text(json.dumps(result, indent=2))
    print(f"\nFull result saved to {output_path}")


if __name__ == "__main__":
    main()
