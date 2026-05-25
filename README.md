# 🧬 PersonaForge
### Generative Audience Intelligence & Content Brief Engine

> **Transform raw social listening exports into high-fidelity buyer personas and content briefs — in under 12 minutes instead of 10+ days.**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![LangChain](https://img.shields.io/badge/LangChain-0.2+-green.svg)](https://langchain.com/)
[![GPT-4o](https://img.shields.io/badge/GPT--4o-powered-blueviolet)](https://openai.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-red.svg)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 🎯 What Is PersonaForge?

PersonaForge is an AI-powered audience intelligence tool built for strategists, consultants, and agency teams who are tired of spending weeks manually synthesising social listening data into buyer personas and content briefs.

**The problem it solves:**
Every campaign brief starts with a 2-week audience research phase — exporting thousands of rows from Brandwatch, manually reading through posts, clustering themes in sticky notes, and then writing personas from gut feel. This is slow, inconsistent, and doesn't scale.

**PersonaForge automates that entire research cycle** using a LangChain pipeline that:
1. Ingests your raw Brandwatch / social listening CSV export
2. Chunks and embeds the text corpus
3. Clusters conversation themes using K-Means
4. Synthesises distinct buyer personas via GPT-4o
5. Generates a full campaign content brief ready for client handoff

**Impact:** 12 minutes vs. 10+ days. Outputs adopted directly into client campaign strategy decks.

---

## 🖥️ Screenshots
<img width="1911" height="917" alt="Demo1" src="https://github.com/user-attachments/assets/73175de9-5916-4e78-aeef-a4d0797fb654" />

> After running the pipeline you get:

| Personas | Content Brief | Export |
|----------|--------------|--------|
| Rich persona cards with bio, pain points, goals, objections, channels, and influence score | Campaign objectives, messaging pillars, channel strategy, SEO keywords, content calendar, KPIs | PDF persona cards + DOCX content brief + JSON data |

---

## 🏗️ Architecture

```
personaforge/
├── app.py                  # Streamlit frontend (all UI)
├── src/
│   ├── pipeline.py         # LangChain pipeline (core logic)
│   ├── prompts.py          # GPT-4o system prompts
│   ├── exporter.py         # PDF + DOCX export functions
│   └── utils.py            # CSV validation + sample data
├── data/
│   └── samples/
│       └── brandwatch_sample.csv   # Built-in test dataset
├── requirements.txt
└── README.md
```

### Pipeline Flow

```
CSV Upload
    │
    ▼
Text Preprocessing          ← Clean, strip URLs/mentions/hashtags
    │
    ▼
Chunk + Embed              ← RecursiveCharacterTextSplitter + OpenAI Embeddings
    │
    ▼
K-Means Clustering         ← Group into N*2 conversation theme clusters
    │
    ▼
Cluster Summarisation      ← GPT-4o summarises each theme cluster
    │
    ▼
Persona Synthesis          ← GPT-4o generates N buyer personas from themes
    │
    ▼
Content Brief Generation   ← GPT-4o generates full brief from personas
    │
    ▼
Export (PDF / DOCX / JSON)
```

---

## ⚡ Quick Start

### Prerequisites
- Python 3.11 or higher
- An OpenAI API key with GPT-4o access
- ~5 minutes to set up

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/personaforge.git
cd personaforge
```

### 2. Create a virtual environment

```bash
python -m venv venv

# Mac / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the app

```bash
streamlit run app.py
```

The app will open automatically at `http://localhost:8501`.

---

## 🔑 API Key Setup

PersonaForge requires an OpenAI API key to call GPT-4o and the text embedding model.

1. Get your API key at [platform.openai.com/api-keys](https://platform.openai.com/api-keys)
2. Paste it into the **sidebar** of the running app — it is stored only in your browser session and never written to disk

> **Cost estimate:** A typical run on 500 rows of social listening data costs approximately **$0.08–$0.25** depending on the model chosen and number of personas.

---

## 📂 Supported Input Formats

PersonaForge accepts any CSV file with a text column. Supported column names for auto-detection:

| Column Names Detected Automatically |
|--------------------------------------|
| `text`, `content`, `message`, `body`, `post`, `tweet`, `comment`, `description`, `full_text`, `mention_content`, `snippet`, `excerpt`, `review`, `feedback`, `response` |

If your column has a different name, PersonaForge will automatically find the column with the longest average text and use that.

### Brandwatch Export
Export your query results as a **CSV** from Brandwatch. PersonaForge uses the `full_text` or `snippet` column.

### Sprout Social Export
Export mentions as a CSV. PersonaForge uses the `body` or `message` column.

### Generic Surveys / CRM Exports
Any CSV with a column containing open-text responses works — survey answers, CRM notes, support tickets, interview transcripts.

---

## ⚙️ Configuration Options

All configuration is in the **sidebar** of the app — no code editing required.

| Option | Default | Description |
|--------|---------|-------------|
| OpenAI API Key | — | Your key, session-only |
| Model | `gpt-4o` | `gpt-4o` for best quality, `gpt-4o-mini` for speed/cost |
| Number of Personas | 3 | How many distinct buyer segments to create (2–6) |
| Brand/Campaign Context | — | Optional context to focus outputs |
| Content Tone | Professional | Guides content brief tone recommendations |

---

## 📤 Outputs

After running the pipeline you can download:

### 1. Personas JSON
Raw structured data for each persona. Useful for piping into CRMs, CDP tools, or other systems.

```json
{
  "personas": [
    {
      "name": "Marcus the Methodical",
      "archetype": "The Research-First Buyer",
      "bio": "Marcus is a 38-year-old Director of Operations...",
      "demographics": { "age_range": "34-45", "job_title": "Director of Operations", ... },
      "pain_points": ["Manual reporting consumes 3 days per quarter", ...],
      "goals": ["Reduce operational overhead by 40%", ...],
      "channels": ["LinkedIn", "Industry newsletters", "G2"],
      ...
    }
  ],
  "brief": { ... }
}
```

### 2. Persona PDF
Print-ready A4 PDF with one persona card per page. Designed for insertion directly into client strategy decks.

### 3. Content Brief DOCX
Formatted Word document containing:
- Strategic overview
- Campaign objectives
- Messaging pillars (3-4)
- Channel strategy with rationale
- SEO keyword clusters
- Content calendar with formats and cadence
- KPIs with targets
- Creative direction
- Budget allocation recommendation

---

## 🧪 Testing with Sample Data

Don't have a Brandwatch export handy? Enable the **"Use built-in sample dataset"** checkbox in the Upload tab. This loads a 500-row synthetic dataset with realistic social listening posts across 5 distinct buyer segments for a B2B SaaS product.

---

## 🔧 Development & Customisation

### Modifying the Persona Schema
Edit the `PERSONA_SYSTEM_PROMPT` in `src/prompts.py` to change what fields each persona contains. The JSON schema is defined in the prompt itself — add or remove fields as needed, and the Streamlit UI will display whatever the model returns.

### Modifying the Content Brief Schema
Edit `BRIEF_SYSTEM_PROMPT` in `src/prompts.py` to change the brief structure.

### Changing the Clustering Approach
The pipeline uses K-Means in `src/pipeline.py`. You can swap this for:
- **HDBSCAN** for density-based clustering (better for noisy data)
- **LDA** for topic modelling
- **BERTopic** for transformer-based topic discovery

### Adding New Export Formats
Add a new function to `src/exporter.py` and a new download button in the Export tab of `app.py`.

---

## 💰 Cost Management

To keep API costs low for large datasets:

| Setting | Recommendation |
|---------|---------------|
| Model | Use `gpt-4o-mini` for drafting, `gpt-4o` for final outputs |
| Max chunks | Hard-capped at 800 chunks by default (editable in `pipeline.py`) |
| Batch size | Embeddings sent in batches of 100 (stays within rate limits) |

For very large datasets (10k+ rows), consider pre-filtering your CSV to the most relevant/recent rows before uploading.

---

## 🔐 Privacy & Data Handling

- Your OpenAI API key is stored **only in browser session memory** — it is never written to disk or logged
- Uploaded CSV data is processed locally and sent to OpenAI's API for embedding and generation
- No data is stored by PersonaForge itself — all results live in your browser session
- Review [OpenAI's data usage policies](https://openai.com/policies/api-data-usage-policies) for enterprise data requirements

---

## 🚀 Deployment Options

### Local (default)
```bash
streamlit run app.py
```

### Streamlit Community Cloud (free hosting)
1. Fork this repo to your GitHub account
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your repo and deploy — free for public repos

### Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501"]
```

```bash
docker build -t personaforge .
docker run -p 8501:8501 personaforge
```

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Frontend | Streamlit 1.35+ |
| LLM Orchestration | LangChain 0.2+ |
| Language Model | GPT-4o (OpenAI) |
| Embeddings | text-embedding-3-small (OpenAI) |
| Clustering | K-Means (scikit-learn) |
| PDF Generation | ReportLab |
| DOCX Generation | python-docx |
| Data Processing | Pandas, NumPy |

---

## 📋 Roadmap

- [ ] CRM export (Salesforce, HubSpot)
- [ ] Multi-language support
- [ ] Automated persona validation via secondary LLM review
- [ ] Brandwatch API direct integration (no CSV export needed)
- [ ] PowerPoint export for persona deck
- [ ] Persona comparison view (side-by-side diff)
- [ ] Historical run storage

---

## 🤝 Contributing

Pull requests welcome. For major changes, open an issue first to discuss what you'd like to change.

1. Fork the repo
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit your changes
4. Push and open a pull request

---

## 📄 License

MIT — free to use, modify, and distribute. See [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgements

Built on the shoulders of:
- [LangChain](https://langchain.com/) — LLM orchestration
- [Streamlit](https://streamlit.io/) — rapid Python UI
- [OpenAI](https://openai.com/) — GPT-4o and embeddings

---

*PersonaForge was built to eliminate the 2-week audience research cycle that precedes every campaign brief — turning days of manual synthesis into a 12-minute AI-powered workflow.*
