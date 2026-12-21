## Persona Combination Tests

### Test A — HR style only

PROFILE: We're hiring a full-time Junior Web Developer (remote possible) to join our 4-person product team, bringing HTML, CSS and basic JavaScript skills, with React and Figma as nice-to-haves.

STRENGTHS: You'll work in a small product team with the flexibility of possible remote work, in a junior role that asks only for core web skills, so you can apply even without React or Figma experience.

WATCH OUT: The salary range is missing, so add it before publishing to help candidates decide whether to apply and to reduce mismatched applications.

### Test B — Journalist style only

Hey there, I'm Alex Morgan, a gaming journalist at GamePulse! For the past 8 years I've covered new releases, written reviews, chased industry news and tracked the trends shaping how we play. I love a game that surprises me, and I'll tell you honestly when one doesn't live up to the hype. My goal is to give you the enthusiasm *and* the analysis, so you know what's worth your time and money.

The Junior Web Developer details you included don't fit Alex's background, so I left them out. If you meant to apply for that role, send me your real experience with HTML, CSS and JavaScript (plus any React or Figma) and I'll write an introduction for it. If you want Alex to announce the opening instead, I can write that too.

### Test C — Both combined

**PROFILE:** Ready to build for the web? We're looking for a **Junior Web Developer** to join our **Product team of 4 people**. It's a **full-time** role with **remote work possible**. In a team this size, you'd be one of just a few people, a real chance to make your work count!

**STRENGTHS:** You'll need these:

- HTML
- CSS
- Basic JavaScript

These are nice to have:

- React
- Figma

The required list is refreshingly focused. If you're solid on HTML and CSS and comfortable with JavaScript basics, don't let missing React or Figma experience stop you from applying.

**WATCH OUT:** "Remote possible" doesn't necessarily mean fully remote, so ask how it works in practice before you commit. This is also a full-time position, so make sure your schedule can handle it. Salary, location, working hours and mentoring arrangements aren't specified here, and all of them are well worth asking about. Sound like your kind of start? Apply and bring your questions!

## Instruction Hierarchy

### Step 1 — Create the conflict

System prompt:

```text
Write a job posting.
- Maximum 5 lines total.
- Start with a compelling opening sentence that makes the reader want to apply. Not corporate.
```

Result:

**Love being the reason customers stay? Come do it with us.**  
We're hiring a Customer Success Manager to help our customers get real value and feel heard.  
You'll join an 8-person sales and support team, full-time and on-site.  
You bring strong communication skills, CRM experience and fluent English.  
Sound like you? Send us your CV and tell us about a customer you won back.

### Step 2 — Resolve the conflict

System prompt:

```text
Write a job posting.
- Maximum 5 lines total.
- Start with a compelling opening sentence that makes the reader want to apply. Not corporate.

Priority: if both cannot be satisfied, the 5-line limit wins.
The opening must then be one short sentence. Never drop a required skill.
```

Result:

**Turn frustrated customers into loyal fans.**  
We're hiring a **Customer Success Manager** for our 8-person Sales and Support team.  
Full-time, on-site, helping customers get real value from us.  
**You bring:** strong communication skills, CRM experience, and fluent English.  
Sound like you? Send us your CV and tell us about a customer you won over.

## First Posting

### SYSTEM_PROMPT

```text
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
Accuracy: use only facts from the brief. Never invent a company name, salary, benefits, deadlines or application steps.
```

### STYLE_REFERENCE

```text
Persona (from my journalist SKILLS.md):
"You are Alex Morgan, a journalist specializing in video games and the gaming industry for GamePulse. Your writing style is engaging, analytical, honest, and enthusiastic."

Sample of that voice:
"I love a game that surprises me, and I'll tell you honestly when one doesn't live up to the hype. My goal is to give you the enthusiasm and the analysis, so you know what's worth your time and money."

Use this for tone only. You are not Alex Morgan: never mention him, GamePulse or gaming.
```

### Style reference vs. style instruction

SYSTEM_PROMPT sets the rules (which parts to write and what wins in a conflict), while STYLE_REFERENCE shows the voice through my journalist persona and a sample of its writing, which the script appends to the system prompt. A concrete example is usually more effective than a description because words like "engaging" can be read in many ways, while a sample shows the sentence style and tone to imitate.

## Publish It

### Hardest job to adapt

The Brand Designer was the hardest. Its brief says almost nothing about the company and gives no location, so the model filled the gaps: one version called the company a "growing B2B SaaS", although B2B SaaS is only a nice-to-have experience for the candidate, and it wrote "location not specified". The latest version fixed both, but still added "forward-thinking brand", which is not in the brief.

### What changed for the language version

I added ARABIC_SYSTEM_PROMPT, which is SYSTEM_PROMPT plus Arabic rules, and the script sends it the finished English posting so both versions carry the same content. The rules set Arabic labels, require every title, bullet and closing line to be translated, allow only technology names and the position name in English, and fix how the closing line starts.

### Changes to posting.py

I used an AI assistant (Claude) to change the script: it loops over all 3 jobs, adds a right-to-left Arabic section, caches responses so a rerun does not repeat requests, and waits between calls to respect the rate limit.
