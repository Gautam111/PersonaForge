"""
PersonaForge · Utility Functions
"""

from __future__ import annotations

import random
import pandas as pd


# ── CSV column detection ──────────────────────────────────────────────────────

TEXT_COLUMN_CANDIDATES = [
    "text", "content", "message", "body", "post", "tweet",
    "comment", "description", "full_text", "mention_content",
    "snippet", "excerpt", "review", "feedback", "response",
]


def validate_csv(df: pd.DataFrame) -> tuple[bool, str, str]:
    """
    Validate an uploaded CSV.
    Returns (is_valid, message, detected_text_column).
    """
    if df.empty:
        return False, "The uploaded CSV is empty.", ""

    if len(df) < 5:
        return False, "CSV must contain at least 5 rows of data.", ""

    # Try to find a text column
    lower_cols = {c.lower(): c for c in df.columns}
    for candidate in TEXT_COLUMN_CANDIDATES:
        if candidate in lower_cols:
            actual_col = lower_cols[candidate]
            non_null = df[actual_col].dropna()
            if len(non_null) > 0 and non_null.astype(str).str.len().mean() > 10:
                return True, "Valid CSV detected.", actual_col

    # Fallback: find the column with the longest average string length
    str_cols = df.select_dtypes(include="object").columns.tolist()
    if not str_cols:
        return False, (
            "No text columns found. Ensure your CSV has a column named "
            "'text', 'content', 'message', 'body', or similar."
        ), ""

    avg_lengths = {
        col: df[col].dropna().astype(str).str.len().mean()
        for col in str_cols
    }
    best_col = max(avg_lengths, key=avg_lengths.get)
    if avg_lengths[best_col] < 15:
        return False, (
            "Could not find a suitable text column. "
            "Columns appear too short to contain meaningful social listening data."
        ), ""

    return True, f"Using '{best_col}' as text column.", best_col


# ── Sample data generator ─────────────────────────────────────────────────────

def load_sample_data() -> pd.DataFrame:
    """
    Return a synthetic Brandwatch-style CSV with 500 rows spanning
    multiple realistic buyer segments for a B2B SaaS product.
    """
    random.seed(42)

    platforms = ["LinkedIn", "Twitter/X", "Reddit", "G2", "Trustpilot", "Quora", "Slack Community"]
    sentiments = ["positive", "neutral", "negative", "mixed"]

    # Segment pools — realistic social listening voice
    segment_texts = {
        "overwhelmed_ops": [
            "We spend 3 days every quarter just manually compiling reports. There has to be a better way.",
            "Our team is using 6 different tools and none of them talk to each other. The context-switching alone kills productivity.",
            "I've been in ops for 12 years and the reporting problem just keeps getting worse as companies scale.",
            "Tried automating this with Zapier but it breaks every time someone changes a column name.",
            "My biggest pain point? Getting buy-in from finance to invest in proper tooling. They see it as overhead.",
            "Anyone else spending their Sunday nights cleaning data in Excel? This is not what I signed up for.",
            "We finally got budget approval for a proper platform. Now the question is which one won't become shelfware.",
            "The manual work isn't just slow — it's error-prone. We had a board-level incident because of a copy-paste mistake.",
            "I love my job but the admin overhead is slowly crushing the strategic work I was hired to do.",
            "Headcount is frozen but expectations aren't. We need tools that multiply our existing team, not add to it.",
        ],
        "skeptical_director": [
            "We've been burned before by vendors who promise the world and disappear after the contract is signed.",
            "I need to see ROI within 90 days or this gets cancelled. Full stop.",
            "My board wants AI everywhere but doesn't understand the data quality requirements. Classic.",
            "The last platform we bought took 8 months to implement. We still don't use half the features.",
            "I want a pilot before we commit. 30 days, real data, no sandbox demos.",
            "What's your customer success model post-sale? That's the question no sales rep wants to answer.",
            "Pricing transparency is a dealbreaker for me. If I have to talk to sales to get a number, I'm out.",
            "We evaluated 4 vendors last year. All claimed to be AI-native. Maybe one actually was.",
            "The champion left 6 months after we bought the tool. Now no one owns it. Classic enterprise software story.",
            "I respect vendors who tell me what they can't do. The oversell is what erodes trust.",
        ],
        "data_curious_marketer": [
            "I'm not a data person but I'm being asked to own attribution. Help.",
            "Our agency delivers beautiful dashboards but I can't tell if any of it connects to actual pipeline.",
            "Started learning SQL on my own because I got tired of waiting on the data team for basic queries.",
            "The gap between marketing vanity metrics and what the CFO cares about is where careers go to die.",
            "LinkedIn organic is working for us but I can't prove it to leadership without better tracking.",
            "We doubled our content output last quarter. Engagement went up. Revenue didn't. Now what?",
            "I've been told our data is in the data warehouse but nobody's given me access and it's been 3 months.",
            "What tools are people using to connect social listening to actual sales conversations? DM me.",
            "Our ICP shifted post-COVID and we've been targeting the wrong persona for 18 months. Just figured this out.",
            "Content without audience intelligence is just guessing with good design.",
        ],
        "growth_startup_founder": [
            "We're at Series A, 40 people, and I'm still doing customer research in Notion. Not sustainable.",
            "Hired our first head of marketing last month. First thing she asked for was a persona framework. I had nothing.",
            "Customer interviews are gold but we can't do 50 a quarter and also build product.",
            "Our competitive intel is just a Slack channel where people paste screenshots. We need to formalize this.",
            "The investors want to see we understand our customer deeply. Our current answer is embarrassing.",
            "We grew fast on product-led growth but now we need to sell enterprise. Different buyer, different everything.",
            "First time building a proper GTM motion. Everything I know I learned from podcasts and Twitter threads.",
            "Revenue is good. Retention is not. I think we're attracting the wrong customers but I can't prove it.",
            "We have 3,000 support tickets. There is definitely persona gold in there. Zero time to mine it.",
            "Just realised our homepage speaks to no one in particular. It speaks to everyone which means no one.",
        ],
        "agency_strategist": [
            "Client wants a campaign brief by Thursday. Audience research phase usually takes 2 weeks minimum.",
            "The brief is only as good as the insight underneath it. Garbage in, garbage out.",
            "I've built 200 personas in 8 years. 90% of them live in a deck that no one opens after kickoff.",
            "The tension in client work: they want speed AND depth. Usually get one.",
            "Social listening tools give me data. I still have to do all the interpretation work manually.",
            "Brandwatch is powerful but the time from export to insight is still a human-hours problem.",
            "If I could get a first draft persona in 30 minutes, I'd use the remaining time to actually test it.",
            "Clients don't want to pay for audience research anymore. They see it as overhead, not strategy.",
            "The best brief I ever wrote took 3 weeks of qual and quant research. The client never read it.",
            "AI tools that just summarise don't help. I need synthesis — what does all this actually mean for the message?",
        ],
    }

    rows = []
    for _ in range(500):
        segment = random.choice(list(segment_texts.keys()))
        text = random.choice(segment_texts[segment])
        # Add slight variation
        if random.random() < 0.3:
            text += " " + random.choice([
                "Thoughts?", "Anyone dealt with this?", "Open to recommendations.",
                "Happy to chat if anyone's solved this.", "Would love to hear how others handle it.",
            ])

        rows.append({
            "date": f"2024-{random.randint(1,12):02d}-{random.randint(1,28):02d}",
            "platform": random.choice(platforms),
            "text": text,
            "author": f"user_{random.randint(1000, 9999)}",
            "sentiment": random.choice(sentiments),
            "reach": random.randint(50, 50000),
            "engagement": random.randint(0, 500),
            "segment_hint": segment,
        })

    return pd.DataFrame(rows)
