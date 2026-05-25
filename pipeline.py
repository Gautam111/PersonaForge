"""
PersonaForge · Core LangChain Pipeline
Orchestrates text preprocessing → theme clustering → persona synthesis → brief generation.
"""

from __future__ import annotations

import json
import re
from typing import Any

import numpy as np
import pandas as pd
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.messages import HumanMessage, SystemMessage
from sklearn.cluster import KMeans
from sklearn.preprocessing import normalize

from src.prompts import PERSONA_SYSTEM_PROMPT, BRIEF_SYSTEM_PROMPT


class PersonaForgePipeline:
    """
    End-to-end pipeline:
      1. Preprocess CSV text data
      2. Embed chunks with OpenAI embeddings
      3. K-Means cluster into conversation themes
      4. Synthesise N buyer personas via GPT-4o
      5. Generate a full content brief from personas
    """

    def __init__(
        self,
        model: str = "gpt-4o",
        num_personas: int = 3,
        brand_context: str = "",
        tone: str = "Professional & Authoritative",
    ):
        self.model = model
        self.num_personas = num_personas
        self.brand_context = brand_context
        self.tone = tone

        self.llm = ChatOpenAI(model=model, temperature=0.7)
        self.embeddings_model = OpenAIEmbeddings(model="text-embedding-3-small")

        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=400,
            chunk_overlap=60,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

        self.chunks: list[str] = []
        self.embeddings: np.ndarray | None = None
        self.cluster_labels: np.ndarray | None = None
        self.theme_summaries: list[str] = []

    # ── Step 1: Preprocess ────────────────────────────────────────────────────
    def preprocess(self, df: pd.DataFrame, text_col: str = "text") -> None:
        """Clean and chunk the social listening text corpus."""
        texts = (
            df[text_col]
            .dropna()
            .astype(str)
            .apply(self._clean_text)
            .tolist()
        )
        combined = "\n\n".join(texts)
        self.chunks = self.splitter.split_text(combined)

        # Trim to max 800 chunks for API cost management
        if len(self.chunks) > 800:
            step = len(self.chunks) // 800
            self.chunks = self.chunks[::step][:800]

    @staticmethod
    def _clean_text(text: str) -> str:
        text = re.sub(r"http\S+", "", text)          # remove URLs
        text = re.sub(r"@\w+", "", text)              # remove @mentions
        text = re.sub(r"#\w+", "", text)              # remove hashtags
        text = re.sub(r"[^\w\s.,!?'\"–—-]", " ", text)  # strip special chars
        text = re.sub(r"\s+", " ", text).strip()
        return text

    # ── Step 2: Embed ─────────────────────────────────────────────────────────
    def _embed_chunks(self) -> np.ndarray:
        """Embed chunks in batches of 100 to stay within API limits."""
        all_embeddings = []
        batch_size = 100
        for i in range(0, len(self.chunks), batch_size):
            batch = self.chunks[i : i + batch_size]
            vecs = self.embeddings_model.embed_documents(batch)
            all_embeddings.extend(vecs)
        return normalize(np.array(all_embeddings))

    # ── Step 3: Cluster themes ────────────────────────────────────────────────
    def cluster_themes(self) -> None:
        """K-Means cluster embeddings; summarise each cluster via LLM."""
        self.embeddings = self._embed_chunks()

        n_clusters = min(self.num_personas * 2, len(self.chunks), 12)
        km = KMeans(n_clusters=n_clusters, random_state=42, n_init="auto")
        self.cluster_labels = km.fit_predict(self.embeddings)

        self.theme_summaries = []
        for cluster_id in range(n_clusters):
            indices = np.where(self.cluster_labels == cluster_id)[0]
            sample_chunks = [self.chunks[i] for i in indices[:20]]
            summary = self._summarise_cluster(cluster_id, sample_chunks)
            self.theme_summaries.append(summary)

    def _summarise_cluster(self, cluster_id: int, chunks: list[str]) -> str:
        """Ask GPT to summarise what a conversation cluster is about."""
        combined = "\n---\n".join(chunks[:15])
        messages = [
            SystemMessage(content=(
                "You are a social listening analyst. Given snippets of social media posts "
                "or survey responses, write a 3-sentence summary of the dominant themes, "
                "emotions, pain points, and language patterns present. Be specific and insightful."
            )),
            HumanMessage(content=f"Conversation cluster {cluster_id + 1}:\n\n{combined}"),
        ]
        response = self.llm.invoke(messages)
        return response.content.strip()

    # ── Step 4: Generate Personas ─────────────────────────────────────────────
    def generate_personas(self) -> list[dict[str, Any]]:
        """Synthesise N buyer personas from theme summaries."""
        themes_block = "\n\n".join(
            f"Theme {i + 1}:\n{s}" for i, s in enumerate(self.theme_summaries)
        )

        user_prompt = (
            f"Brand/Campaign Context: {self.brand_context or 'Not specified'}\n"
            f"Number of personas to create: {self.num_personas}\n\n"
            f"Conversation Theme Summaries:\n{themes_block}\n\n"
            "Generate exactly the requested number of buyer personas. "
            "Return ONLY a valid JSON array. No markdown, no explanation."
        )

        messages = [
            SystemMessage(content=PERSONA_SYSTEM_PROMPT),
            HumanMessage(content=user_prompt),
        ]

        response = self.llm.invoke(messages)
        return self._parse_json_response(response.content)

    # ── Step 5: Generate Content Brief ────────────────────────────────────────
    def generate_content_brief(self, personas: list[dict]) -> dict[str, Any]:
        """Generate a full content brief from the synthesised personas."""
        personas_summary = json.dumps(personas, indent=2)

        user_prompt = (
            f"Brand/Campaign Context: {self.brand_context or 'Not specified'}\n"
            f"Desired tone of voice: {self.tone}\n\n"
            f"Buyer Personas:\n{personas_summary}\n\n"
            "Generate a comprehensive content brief. "
            "Return ONLY a valid JSON object. No markdown, no explanation."
        )

        messages = [
            SystemMessage(content=BRIEF_SYSTEM_PROMPT),
            HumanMessage(content=user_prompt),
        ]

        response = self.llm.invoke(messages)
        return self._parse_json_response(response.content)

    # ── Helpers ───────────────────────────────────────────────────────────────
    @staticmethod
    def _parse_json_response(content: str) -> Any:
        """Strip markdown fences and parse JSON safely."""
        content = re.sub(r"```(?:json)?", "", content).strip().rstrip("`").strip()
        # Handle trailing commas (common LLM mistake)
        content = re.sub(r",\s*([}\]])", r"\1", content)
        return json.loads(content)
