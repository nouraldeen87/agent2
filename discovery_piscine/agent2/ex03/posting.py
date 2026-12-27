#!/usr/bin/env python3
"""
posting.py
----------
Base script for Agentic 2x0 - Two Minds, One Voice

This script:
  1. Loads your API key from the .env file
  2. Reads job briefs from jobs.txt
  3. Sends each brief to the AI with your combined prompts
  4. Injects the results into index.html as job postings

Unlike profile.py from the previous project, this script has THREE sections
to fill in: a system prompt, a style reference, and a user prompt.

Your only task: fill in those three sections below.
Do not modify anything else unless you know what you are doing.

Usage:
    python3 posting.py
"""

import hashlib
import os
import re
import sys
import time

import json
import urllib.request
import urllib.error


# ============================================================
# Configuration
# ============================================================

GROQ_URL   = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "openai/gpt-oss-120b"
TEMPERATURE    = 0.5   # Balanced: consistent structure, some creative flexibility
MAX_TOKENS     = 2000

SCRIPT_DIR            = os.path.dirname(os.path.abspath(__file__))
HTML_OUTPUT_FILE      = os.path.join(SCRIPT_DIR, "index.html")
HTML_JOBS_PLACEHOLDER = "<!-- JOB_POSTINGS -->"
JOBS_FILE             = os.path.join(SCRIPT_DIR, "jobs.txt")
JOB_SEPARATOR         = "---"

HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Job Postings</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>

    <header class="site-header">
        <div class="header-inner">
            <p class="publication-label">Communications</p>
            <h1 class="publication-name">We're Hiring</h1>
            <p class="publication-tagline">Come build something worth building.</p>
        </div>
    </header>

    <main class="container">
        <div class="postings-list">
            <!-- JOB_POSTINGS -->
        </div>
        <div class="postings-list" lang="ar" dir="rtl">
            <h2>الوظائف المتاحة</h2>
            <!-- JOB_POSTINGS_AR -->
        </div>
    </main>

    <footer class="site-footer">
        <p>Agentic 2x0 &mdash; Two Minds, One Voice &mdash; Discovery Piscine AI</p>
    </footer>

</body>
</html>
"""


# ============================================================
# Load .env
# ============================================================

def load_env() -> None:
    """Load key=value pairs from .env into os.environ."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(script_dir)
    candidates = [
        os.path.join(script_dir, ".env"),
        os.path.join(parent_dir, ".env"),
    ]

    filepath = None
    for candidate in candidates:
        if os.path.exists(candidate):
            filepath = candidate
            break

    if filepath is None:
        print()
        print("  [ERROR] .env file not found.")
        print()
        print("  Create a file named '.env' in one of these folders:")
        print(f"    - {script_dir}/")
        print(f"    - {parent_dir}/")
        print()
        print("  Add this line inside it:")
        print()
        print("         GROQ_API_KEY=your_key_here")
        print()
        print("  If you need help, ask a member of the organisation.")
        print()
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                print(f"  [WARNING] .env line {line_number} is not valid. Skipping.")
                continue
            key, value = line.split("=", 1)
            os.environ[key.strip()] = value.strip()


# ============================================================
# Validate API key
# ============================================================

def get_api_key() -> str:
    """Read and validate the Groq API key."""
    key = os.environ.get("GROQ_API_KEY", "").strip()

    if not key or key == "your_key_here":
        print()
        print("  [ERROR] GROQ_API_KEY is missing or still set to the placeholder.")
        print("  Open .env and set your real key.")
        print("  Get a free key at: https://console.groq.com")
        print("  Need help? Ask a member of the organisation.")
        print()
        sys.exit(1)

    return key


# ============================================================
# Groq API call
# ============================================================

def call_ai(system_prompt: str, user_prompt: str) -> str:
    """
    Send a system prompt and a user prompt to the AI via Groq.

    Note: temperature is set to 0.5 here — a balance between
    the creativity needed for engaging copy (higher temp)
    and the consistency needed for structured output (lower temp).
    """
    api_key = get_api_key()

    payload = json.dumps({
        "model":    GROQ_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt.strip()},
            {"role": "user",   "content": user_prompt.strip()},
        ],
        "temperature": TEMPERATURE,
        "max_tokens":  MAX_TOKENS,
    }).encode("utf-8")

    req = urllib.request.Request(
        GROQ_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type":  "application/json",
            "User-Agent":    "python-urllib/3",
        },
    )

    print()
    print("  Sending your prompt to the AI...")

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data    = json.loads(resp.read().decode("utf-8"))
            content = data["choices"][0]["message"]["content"].strip()
    except urllib.error.HTTPError as e:
        status = e.code
        body   = e.read().decode("utf-8")

        if status == 401:
            print()
            print("  [ERROR] Authentication failed (HTTP 401).")
            print("  Your API key is invalid or has been revoked.")
            print("  Go to https://console.groq.com and check your key.")
            print()
        elif status == 429:
            print()
            print("  [ERROR] Too many requests too quickly (HTTP 429).")
            print("  Wait 60 seconds and try again.")
            print()
        else:
            print()
            print(f"  [ERROR] Unexpected API response (HTTP {status}).")
            print(f"  Details: {body}")
            print()
            print("  If this keeps happening, ask a member of the organisation for help.")
            print()
        sys.exit(1)
    except OSError:
        print()
        print("  [ERROR] Could not connect to api.groq.com.")
        print("  Check your internet connection and try again.")
        print()
        sys.exit(1)

    print("  Response received.")
    print()

    return content


# ============================================================
# Read job briefs from file
# ============================================================

def load_jobs(filepath: str = JOBS_FILE) -> list:
    """
    Read job briefs from a text file.
    Briefs are separated by '---' on its own line.
    Returns a list of brief strings.
    """
    if not os.path.exists(filepath):
        print()
        print(f"  [ERROR] '{filepath}' not found.")
        print(f"  Make sure '{filepath}' is in the same folder as posting.py.")
        print(f"  If you need help, ask a member of the organisation.")
        print()
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # Split only on '---' that stands alone on its own line; ignore comment lines
    raw_chunks = re.split(r'^---$', content, flags=re.MULTILINE)
    jobs = []
    for chunk in raw_chunks:
        clean_lines = [l for l in chunk.split('\n') if not l.strip().startswith('#')]
        clean = '\n'.join(clean_lines).strip()
        if clean:
            jobs.append(clean)

    if not jobs:
        print(f"  [ERROR] No job briefs found in '{filepath}'.")
        sys.exit(1)

    return jobs


# ============================================================
# Generate index.html
# ============================================================

def build_cards(postings: list, label: str) -> str:
    """Turn each posting into one HTML card."""
    cards = []
    for i, text in enumerate(postings, start=1):
        body = "\n".join(
            f"            <p>{line.strip()}</p>"
            for line in text.split("\n") if line.strip()
        )
        cards.append(
            f'        <div class="posting">\n'
            f'            <div class="posting-number">{label} {i}</div>\n'
            f'{body}\n'
            f'        </div>'
        )
    return "\n\n".join(cards)


def generate_html(english: list, arabic: list, html_file: str = HTML_OUTPUT_FILE) -> None:
    """Regenerate index.html with the English and Arabic postings."""
    html = HTML_TEMPLATE.replace(HTML_JOBS_PLACEHOLDER, build_cards(english, "Position"))
    html = html.replace("<!-- JOB_POSTINGS_AR -->", build_cards(arabic, "الوظيفة"))

    with open(html_file, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"  {len(english)} English + {len(arabic)} Arabic posting(s) written to '{html_file}'.")


def cached_call(system_prompt: str, user_prompt: str) -> str:
    """Reuse a saved answer for an identical prompt, so a rerun costs no requests."""
    cache_dir = os.path.join(SCRIPT_DIR, ".cache")
    os.makedirs(cache_dir, exist_ok=True)
    name = hashlib.sha256((system_prompt + user_prompt).encode("utf-8")).hexdigest()
    path = os.path.join(cache_dir, name + ".txt")

    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    result = call_ai(system_prompt, user_prompt)
    if not result:
        print("  [ERROR] Empty response. Run the script again.")
        sys.exit(1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(result)

    time.sleep(25)  # stay under the free-tier tokens-per-minute limit
    return result


# ============================================================
# YOUR PROMPTS -- edit only this section
# ============================================================
#
# This script has THREE sections to fill in:
#
# SYSTEM_PROMPT      The rules the AI must follow: structure constraints
#                    from your HR SKILLS.md and your hierarchy instruction
#                    (which takes priority when style and structure conflict).
#
# STYLE_REFERENCE    Paste the most relevant part of your journalist
#                    SKILLS.md here — your bio, persona description, or
#                    the system prompt you used in the first project.
#                    This excerpt is added directly to the system prompt,
#                    giving the AI a concrete example to model from.
#
# USER_PROMPT_TEMPLATE  The actual request for each job brief.
#                    Like in the previous project, {job_brief} is replaced
#                    automatically with each brief at runtime.
#
# Reminder: temperature is 0.5 — balanced between style and structure.
#           You have 50 free API calls per day.
# ============================================================

SYSTEM_PROMPT = """
You are a communications specialist writing public job postings for one company.

Output exactly these parts, in this order:
1. Title: one line wrapped in <strong></strong> that makes the role sound worth applying for. It must contain the exact position name.
2. "PROFILE:" the company pitch, 2 sentences maximum.
3. "STRENGTHS:" then a line "Required:" followed by one "• " bullet per required skill, then a line "Nice to have:" with its bullets.
4. "DETAILS:" one line with contract, location and any start date or salary given in the brief.
5. "WATCH OUT:" one sentence on what a candidate should know before applying, based on the brief.
6. A one-sentence closing line that gives the reader a reason to apply now.

Format: plain text, one item per line. No Markdown (no **, #, or tables). The only HTML allowed is <strong>.

Priority: when style and structure conflict, structure and accuracy win. Style applies only to the wording inside this structure.
Accuracy: use only facts from the brief. Never invent a company name, salary, benefits, deadlines or application steps. Do not add claims about the team, company or role that the brief does not state.
Never describe the company or team with words such as "fast-moving", "growing", "tight-knit", "creative" or "next generation" unless the brief says so.
"Required" and "Nice to have" items describe the candidate, never the company.
In DETAILS, skip anything the brief does not give. Never write "not specified".
Consistency: use the same voice for every role. Open PROFILE with a sentence that speaks to "you".
"""

ARABIC_SYSTEM_PROMPT = SYSTEM_PROMPT + """
Language version (this overrides the output language and the label names above):
The user message is a finished English posting. Adapt it into natural Modern Standard Arabic for job seekers, not word for word.
Keep the same content, order, voice and number of lines. Add nothing and remove nothing.
Use these labels: "نبذة:" "المهارات:" "المطلوب:" "يُفضّل:" "التفاصيل:" "انتبه:"
Translate every line completely, including the whole title, every bullet and the closing line.
The only English allowed: product and technology names (Python, Go, REST APIs, Docker, Kubernetes, Figma, CRM, B2B SaaS) and the position name once, in parentheses, right after its Arabic name in the title.
Example title: <strong>مطوّر واجهات خلفية (Backend Developer): ابنِ مسار بياناتنا</strong>
Start the closing line with "قدّم الآن".
"""

STYLE_REFERENCE = """
Persona (from my journalist SKILLS.md):
"You are Alex Morgan, a journalist specializing in video games and the gaming industry for GamePulse. Your writing style is engaging, analytical, honest, and enthusiastic."

Sample of that voice:
"I love a game that surprises me, and I'll tell you honestly when one doesn't live up to the hype. My goal is to give you the enthusiasm and the analysis, so you know what's worth your time and money."

Use this for tone only. You are not Alex Morgan: never mention him, GamePulse or gaming.
"""

USER_PROMPT_TEMPLATE = """
Here is the job brief to turn into a posting:

{job_brief}

Apply the structure and style from your instructions.
The posting must feel like it was written by the same person as all the others.
"""


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    load_env()

    jobs = load_jobs()
    print(f"\n  Found {len(jobs)} job brief(s) in '{JOBS_FILE}'.")

    style = "\n\nStyle reference:\n" + STYLE_REFERENCE.strip()
    system_en = SYSTEM_PROMPT.strip() + style
    system_ar = ARABIC_SYSTEM_PROMPT.strip() + style

    english, arabic = [], []
    for i, job in enumerate(jobs, start=1):
        print(f"  Processing job {i}/{len(jobs)} (English)...")
        posting_en = cached_call(system_en, USER_PROMPT_TEMPLATE.format(job_brief=job))
        english.append(posting_en)

        print(f"  Processing job {i}/{len(jobs)} (Arabic)...")
        arabic.append(cached_call(system_ar, "Adapt this posting into Arabic:\n\n" + posting_en))

    generate_html(english, arabic)
