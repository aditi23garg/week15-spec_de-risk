"""
spike.py — Northwind Support Copilot De-risk Spike

Tests the riskiest assumption in RISK_REGISTER.md (Risk #1): that retrieval
quality is high enough for the system to be trustworthy. Compares two
chunking strategies — fixed 512-token windows vs. a recursive
character-based splitter — on retrieval hit-rate against 10 hand-labelled
(question -> ground-truth source document) pairs.

ADAPTATION NOTE (Rule 6 — documented substitution):
The original spec calls for embeddings via
`sentence_transformers.SentenceTransformer("all-MiniLM-L6-v2")`. The sandbox
this project was built in blocks egress to huggingface.co (where the model
weights are hosted) and the default PyPI `torch` wheel pulls multi-gigabyte
CUDA dependencies that are infeasible to install in this environment. As a
fully offline, zero-cost, free-tool-compliant substitute, this script
embeds chunks using scikit-learn's TfidfVectorizer + TruncatedSVD to
produce a fixed-length dense vector per chunk. This does not change what
is being tested here — the spike's purpose is to compare CHUNKING
strategies under a fixed embedding method, not to validate the embedding
model itself. See TECHNICAL_DESIGN.md (Section 3, Component Choices) and
FINDINGS.md for the full adaptation discussion. A real deployment should
use `all-MiniLM-L6-v2` (or a comparable model) as originally designed —
swap out the TfidfEmbedder class below for that when running anywhere
with model-hub access.

Run:
    cd spike
    python spike.py
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import chromadb
from langchain_text_splitters import RecursiveCharacterTextSplitter
from rich.console import Console
from rich.table import Table
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer

console = Console()

HERE = Path(__file__).resolve().parent
CORPUS_DIR = HERE / "corpus"
CHROMA_PATH = HERE / "chroma_db"
RESULTS_PATH = HERE / "results.json"


# ---------------------------------------------------------------------------
# Step 1 — Load the corpus
# ---------------------------------------------------------------------------
def load_corpus() -> dict[str, str]:
    docs: dict[str, str] = {}
    for path in sorted(CORPUS_DIR.glob("*.md")):
        docs[path.name] = path.read_text(encoding="utf-8")
    return docs


# ---------------------------------------------------------------------------
# Step 2 — Test cases: question -> ground-truth source filename
# Each question is unambiguously answerable from exactly one document.
# ---------------------------------------------------------------------------
TEST_CASES = [
    {
        "id": "Q01",
        "question": "What are the different billing plans available and their monthly prices?",
        "source": "02_billing_plans.md",
    },
    {
        "id": "Q02",
        "question": "How do I upgrade my subscription from the Starter plan to the Professional plan?",
        "source": "03_subscription_changes.md",
    },
    {
        "id": "Q03",
        "question": "What is Northwind's SLA uptime guarantee and what compensation is offered for downtime?",
        "source": "05_sla_uptime.md",
    },
    {
        "id": "Q04",
        "question": "How do I authenticate API requests and what are the rate limits per tier?",
        "source": "06_api_auth_rate_limits.md",
    },
    {
        "id": "Q05",
        "question": "What permissions does the Agent role have compared to the Admin role?",
        "source": "07_roles_permissions.md",
    },
    {
        "id": "Q06",
        "question": "How do I set up a new support agent in Northwind during onboarding?",
        "source": "08_onboarding_checklist.md",
    },
    {
        "id": "Q07",
        "question": "What should I do if a customer reports that webhooks are not being delivered?",
        "source": "11_troubleshooting_webhooks.md",
    },
    {
        "id": "Q08",
        "question": "How does Northwind handle GDPR data deletion requests?",
        "source": "04_data_privacy_gdpr.md",
    },
    {
        "id": "Q09",
        "question": "What were the breaking changes introduced in Northwind v2.0?",
        "source": "13_changelog_v2.0.md",
    },
    {
        "id": "Q10",
        "question": "How long does a refund take to process after a cancellation?",
        "source": "17_cancellation_refund_policy.md",
    },
]


# ---------------------------------------------------------------------------
# Step 3 — Chunking Strategy A: fixed token-window chunking
# ---------------------------------------------------------------------------
def chunk_fixed(docs: dict[str, str], target_tokens: int = 512, overlap_tokens: int = 50) -> list[dict]:
    """Fixed-size chunking by approximate token count, using the common
    rough approximation tokens ~= words * 1.3 (no real tokenizer dependency)."""
    target_words = max(1, int(target_tokens / 1.3))
    overlap_words = max(0, int(overlap_tokens / 1.3))
    chunks: list[dict] = []
    for fname, text in docs.items():
        words = text.split()
        if not words:
            continue
        start = 0
        idx = 0
        while start < len(words):
            end = min(start + target_words, len(words))
            chunk_words = words[start:end]
            chunk_text = " ".join(chunk_words)
            chunks.append(
                {
                    "id": f"{fname}::fixed::{idx}",
                    "source_file": fname,
                    "chunk_index": idx,
                    "text": chunk_text,
                    "token_count": int(len(chunk_words) * 1.3),
                }
            )
            idx += 1
            if end == len(words):
                break
            start = end - overlap_words
    return chunks


# ---------------------------------------------------------------------------
# Step 4 — Chunking Strategy B: RecursiveCharacterTextSplitter
# ---------------------------------------------------------------------------
def chunk_recursive(docs: dict[str, str], chunk_size: int = 1500, chunk_overlap: int = 150) -> list[dict]:
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    chunks: list[dict] = []
    for fname, text in docs.items():
        pieces = splitter.split_text(text)
        for idx, piece in enumerate(pieces):
            chunks.append(
                {
                    "id": f"{fname}::recursive::{idx}",
                    "source_file": fname,
                    "chunk_index": idx,
                    "text": piece,
                    "token_count": int(len(piece.split()) * 1.3),
                }
            )
    return chunks


# ---------------------------------------------------------------------------
# Step 5 — Embeddings: TF-IDF + SVD substitute (see adaptation note at top)
# ---------------------------------------------------------------------------
class TfidfEmbedder:
    """Offline dense-embedding substitute for SentenceTransformer.
    Fit once per chunk collection, then used to encode both the chunks
    themselves and incoming queries into the same vector space."""

    def __init__(self, max_components: int = 128):
        self.max_components = max_components
        self.vectorizer = TfidfVectorizer(stop_words="english", max_features=5000)
        self.svd: TruncatedSVD | None = None

    def fit(self, texts: list[str]) -> None:
        tfidf_matrix = self.vectorizer.fit_transform(texts)
        n_components = max(2, min(self.max_components, tfidf_matrix.shape[0] - 1, tfidf_matrix.shape[1] - 1))
        self.svd = TruncatedSVD(n_components=n_components, random_state=42)
        self.svd.fit(tfidf_matrix)

    def encode(self, texts: list[str]) -> list[list[float]]:
        assert self.svd is not None, "Call fit() before encode()"
        tfidf_matrix = self.vectorizer.transform(texts)
        dense = self.svd.transform(tfidf_matrix)
        return dense.tolist()


# ---------------------------------------------------------------------------
# Step 6 — Store in ChromaDB (one collection per strategy)
# ---------------------------------------------------------------------------
def build_collection(client: chromadb.ClientAPI, name: str, chunks: list[dict], embedder: TfidfEmbedder):
    try:
        client.delete_collection(name)
    except Exception:
        pass
    collection = client.create_collection(name=name)
    texts = [c["text"] for c in chunks]
    embedder.fit(texts)
    embeddings = embedder.encode(texts)
    collection.add(
        ids=[c["id"] for c in chunks],
        embeddings=embeddings,
        documents=texts,
        metadatas=[{"source_file": c["source_file"], "chunk_index": c["chunk_index"]} for c in chunks],
    )
    return collection


# ---------------------------------------------------------------------------
# Step 7 — Evaluate retrieval hit-rate (top_k=3) against TEST_CASES
# ---------------------------------------------------------------------------
def evaluate(collection, embedder: TfidfEmbedder, top_k: int = 3) -> list[dict]:
    results = []
    for case in TEST_CASES:
        query_embedding = embedder.encode([case["question"]])[0]
        t0 = time.perf_counter()
        res = collection.query(query_embeddings=[query_embedding], n_results=top_k)
        elapsed_ms = (time.perf_counter() - t0) * 1000
        top_sources = [m["source_file"] for m in res["metadatas"][0]]
        hit = case["source"] in top_sources
        results.append(
            {
                "id": case["id"],
                "question": case["question"],
                "ground_truth_source": case["source"],
                "top_3_sources": top_sources,
                "hit": hit,
                "retrieval_latency_ms": round(elapsed_ms, 2),
            }
        )
    return results


# ---------------------------------------------------------------------------
# Step 8 — Rich tables
# ---------------------------------------------------------------------------
def print_results_table(title: str, results: list[dict]) -> None:
    table = Table(title=title)
    table.add_column("ID")
    table.add_column("Question", max_width=38)
    table.add_column("Ground Truth")
    table.add_column("Top-3 Sources", max_width=34)
    table.add_column("Hit?")
    table.add_column("Latency (ms)")
    for r in results:
        table.add_row(
            r["id"],
            r["question"],
            r["ground_truth_source"],
            "\n".join(r["top_3_sources"]),
            "YES" if r["hit"] else "no",
            str(r["retrieval_latency_ms"]),
        )
    console.print(table)


def stats(results: list[dict]) -> tuple[float, float]:
    hits = sum(1 for r in results if r["hit"])
    hit_rate = hits / len(results)
    avg_latency = sum(r["retrieval_latency_ms"] for r in results) / len(results)
    return hit_rate, avg_latency


def print_summary_table(fixed_results, recursive_results, fixed_n, recursive_n):
    fixed_hit_rate, fixed_latency = stats(fixed_results)
    recursive_hit_rate, recursive_latency = stats(recursive_results)

    if fixed_hit_rate > recursive_hit_rate:
        winner = "fixed"
    elif recursive_hit_rate > fixed_hit_rate:
        winner = "recursive"
    else:
        winner = "tie"

    table = Table(title="Summary Comparison")
    table.add_column("Strategy")
    table.add_column("# Chunks")
    table.add_column("Hit Rate")
    table.add_column("Avg Latency (ms)")
    table.add_column("Verdict")
    table.add_row(
        "Fixed (512 tok / 50 overlap)",
        str(fixed_n),
        f"{fixed_hit_rate:.0%}",
        f"{fixed_latency:.3f}",
        "WINNER" if winner == "fixed" else ("TIE" if winner == "tie" else "runner-up"),
    )
    table.add_row(
        "Recursive (1500 char / 150 overlap)",
        str(recursive_n),
        f"{recursive_hit_rate:.0%}",
        f"{recursive_latency:.3f}",
        "WINNER" if winner == "recursive" else ("TIE" if winner == "tie" else "runner-up"),
    )
    console.print(table)
    return fixed_hit_rate, recursive_hit_rate, fixed_latency, recursive_latency, winner


# ---------------------------------------------------------------------------
# Step 9 + 10 — Save results.json and print verdict
# ---------------------------------------------------------------------------
def print_verdict(fixed_hit_rate, recursive_hit_rate, fixed_latency, recursive_latency, winner):
    console.rule("[bold]Verdict[/bold]")
    if winner == "tie":
        console.print(
            f"Both strategies tied at a {fixed_hit_rate:.0%} hit-rate. With no retrieval-quality "
            f"difference, the tie-breaker is latency: "
            f"{'Fixed' if fixed_latency <= recursive_latency else 'Recursive'} chunking is faster "
            f"({min(fixed_latency, recursive_latency):.3f}ms vs {max(fixed_latency, recursive_latency):.3f}ms "
            f"avg query time) and should be the production default given equal retrieval quality."
        )
        return

    if winner == "fixed":
        winner_name, winner_rate = "Fixed 512-token", fixed_hit_rate
        loser_name, loser_rate = "Recursive character-based", recursive_hit_rate
        reason = (
            "Fixed-size windows produced more uniform chunk lengths, which likely made the TF-IDF/SVD "
            "vector magnitudes more comparable across chunks and reduced noise from very short or very "
            "long fragments competing in the same similarity space."
        )
    else:
        winner_name, winner_rate = "Recursive character-based", recursive_hit_rate
        loser_name, loser_rate = "Fixed 512-token", fixed_hit_rate
        reason = (
            "Splitting on natural paragraph/sentence boundaries instead of raw word counts likely kept "
            "each key fact (a price, a permission, a step) intact within a single chunk rather than "
            "risking it being cut across two adjacent fixed-size windows."
        )

    console.print(
        f"[bold]{winner_name} chunking wins[/bold] with a {winner_rate:.0%} hit-rate vs "
        f"{loser_rate:.0%} for {loser_name} chunking.\n\nLikely explanation: {reason}\n\n"
        f"Recommendation for Week 16: adopt {winner_name.lower()} chunking as the production default. "
        f"See FINDINGS.md for the full discussion, including what this does and does not tell us given "
        f"the TF-IDF/SVD embedding substitution used in this spike."
    )


def main() -> None:
    console.rule("[bold]Northwind Support Copilot — De-risk Spike[/bold]")

    docs = load_corpus()
    console.print(f"[bold]Loaded {len(docs)} corpus documents[/bold] from {CORPUS_DIR}\n")

    fixed_chunks = chunk_fixed(docs)
    recursive_chunks = chunk_recursive(docs)
    console.print(f"Strategy A — fixed 512-token / 50-token overlap: [bold]{len(fixed_chunks)} chunks[/bold]")
    console.print(f"Strategy B — recursive 1500-char / 150-char overlap: [bold]{len(recursive_chunks)} chunks[/bold]\n")

    client = chromadb.PersistentClient(path=str(CHROMA_PATH))

    fixed_embedder = TfidfEmbedder()
    recursive_embedder = TfidfEmbedder()

    fixed_collection = build_collection(client, "northwind_fixed_chunking", fixed_chunks, fixed_embedder)
    recursive_collection = build_collection(client, "northwind_recursive_chunking", recursive_chunks, recursive_embedder)

    fixed_results = evaluate(fixed_collection, fixed_embedder)
    recursive_results = evaluate(recursive_collection, recursive_embedder)

    print_results_table("Fixed Chunking Results (512 tokens / 50 overlap)", fixed_results)
    console.print()
    print_results_table("Recursive Chunking Results (1500 chars / 150 overlap)", recursive_results)
    console.print()
    fixed_hit_rate, recursive_hit_rate, fixed_latency, recursive_latency, winner = print_summary_table(
        fixed_results, recursive_results, len(fixed_chunks), len(recursive_chunks)
    )

    output = {
        "corpus_doc_count": len(docs),
        "embedding_method": "TF-IDF + TruncatedSVD (sandbox substitute for sentence-transformers/all-MiniLM-L6-v2; see header note)",
        "fixed_chunking": {
            "chunk_count": len(fixed_chunks),
            "hit_rate": fixed_hit_rate,
            "avg_latency_ms": round(fixed_latency, 4),
            "results": fixed_results,
        },
        "recursive_chunking": {
            "chunk_count": len(recursive_chunks),
            "hit_rate": recursive_hit_rate,
            "avg_latency_ms": round(recursive_latency, 4),
            "results": recursive_results,
        },
        "winner": winner,
    }
    RESULTS_PATH.write_text(json.dumps(output, indent=2), encoding="utf-8")
    console.print(f"\n[bold green]Full results saved to {RESULTS_PATH}[/bold green]\n")

    print_verdict(fixed_hit_rate, recursive_hit_rate, fixed_latency, recursive_latency, winner)


if __name__ == "__main__":
    main()
