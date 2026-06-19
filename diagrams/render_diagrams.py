"""
render_diagrams.py

Cloudairy adaptation: Cloudairy is a web-only diagramming tool and cannot be
driven programmatically from this environment. As a documented substitute,
this script renders the same two diagrams (architecture + sequence) whose
source-of-truth lives in the .mmd (Mermaid) files in this directory, using
only matplotlib + networkx (no Graphviz, no Node.js, no internet access
required). Run this script to regenerate both PNGs.

Usage:
    python render_diagrams.py
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import networkx as nx

HERE = Path(__file__).resolve().parent


def render_architecture_diagram() -> None:
    """Directed graph of the full RAG + bounded-action pipeline."""
    G = nx.DiGraph()

    nodes = {
        "DS": "Document\nStore",
        "CH": "Chunker",
        "EM": "Embedder",
        "VDB": "ChromaDB\n(Vector Store)",
        "RET": "Retriever",
        "PA": "Prompt\nAssembler",
        "LLM": "LLM\n(Claude Sonnet)",
        "CL": "Citation\nLayer",
        "TDA": "Draft Ticket\nReply (Bounded\nAction)",
        "AO": "Agent Output\n(Cited Answer)",
    }
    for key in nodes:
        G.add_node(key)

    edges = [
        ("DS", "CH"), ("CH", "EM"), ("EM", "VDB"),
        ("VDB", "RET"), ("RET", "PA"), ("PA", "LLM"),
        ("LLM", "CL"), ("CL", "AO"),
        ("CL", "TDA"), ("TDA", "AO"),
    ]
    G.add_edges_from(edges)

    # Manually laid out positions: main pipeline left-to-right, bounded
    # action branching below.
    pos = {
        "DS": (0, 1), "CH": (1.4, 1), "EM": (2.8, 1), "VDB": (4.2, 1),
        "RET": (5.6, 1), "PA": (7.0, 1), "LLM": (8.4, 1), "CL": (9.8, 1),
        "AO": (11.2, 1),
        "TDA": (9.8, -0.6),
    }

    fig, ax = plt.subplots(figsize=(15, 6))
    ax.set_xlim(-1, 12.5)
    ax.set_ylim(-1.6, 2.2)
    ax.axis("off")
    ax.set_title(
        "Northwind Support Copilot — Architecture\n"
        "(matplotlib/networkx rendering of diagrams/architecture_diagram.mmd "
        "— Cloudairy substitute)",
        fontsize=12, fontweight="bold", pad=14,
    )

    box_colors = {
        "VDB": "#d1ecf1", "CL": "#d4edda", "TDA": "#fff3cd",
    }
    edge_colors = {"VDB": "#0c5460", "CL": "#155724", "TDA": "#856404"}

    box_w, box_h = 1.15, 0.62
    for key, (x, y) in pos.items():
        face = box_colors.get(key, "#eef0f3")
        edge = edge_colors.get(key, "#41464b")
        box = FancyBboxPatch(
            (x - box_w / 2, y - box_h / 2), box_w, box_h,
            boxstyle="round,pad=0.04,rounding_size=0.08",
            linewidth=1.6, edgecolor=edge, facecolor=face, zorder=3,
        )
        ax.add_patch(box)
        ax.text(x, y, nodes[key], ha="center", va="center",
                 fontsize=8.6, fontweight="bold", zorder=4)

    for src, dst in edges:
        x1, y1 = pos[src]
        x2, y2 = pos[dst]
        style = "-|>"
        linestyle = "solid"
        color = "#41464b"
        if (src, dst) in (("CL", "TDA"), ("TDA", "AO")):
            linestyle = "dashed"
            color = "#856404"
        # shrink endpoints to box edges
        arrow = FancyArrowPatch(
            (x1, y1), (x2, y2),
            arrowstyle=style, mutation_scale=14,
            linewidth=1.4, linestyle=linestyle, color=color,
            shrinkA=22, shrinkB=22, zorder=2,
            connectionstyle="arc3,rad=0.0" if y1 == y2 else "arc3,rad=0.15",
        )
        ax.add_patch(arrow)

    ax.text(9.8, -1.35,
             "dashed = optional path, only on explicit\nagent action; TDA cannot send or modify CRM",
             ha="center", fontsize=7.6, style="italic", color="#6c5400")

    out = HERE / "architecture_diagram.png"
    fig.tight_layout()
    fig.savefig(out, dpi=170, bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out}")


def render_sequence_diagram() -> None:
    """Timeline-style sequence diagram drawn with matplotlib patches."""
    actors = ["Agent", "Copilot API", "Retriever", "ChromaDB",
              "Prompt Assembler", "LLM", "Citation Layer", "Ticket Draft Action"]
    x_positions = {a: i * 1.7 for i, a in enumerate(actors)}

    # (from, to, label, y, style) -- style: "solid" main flow, "dashed" optional branch
    messages = [
        ("Agent", "Copilot API", "Ask question", 0, "solid"),
        ("Copilot API", "Retriever", "RetrievalQuery(query_text, top_k=3)", -1, "solid"),
        ("Retriever", "ChromaDB", "similarity_search(embedding)", -2, "solid"),
        ("ChromaDB", "Retriever", "top-3 DocumentChunks", -3, "solid"),
        ("Retriever", "Copilot API", "RetrievalResult", -4, "solid"),
        ("Copilot API", "Prompt Assembler", "build PromptContext", -5, "solid"),
        ("Prompt Assembler", "LLM", "PromptContext", -6, "solid"),
        ("LLM", "Prompt Assembler", "LLMResponse", -7, "solid"),
        ("Prompt Assembler", "Citation Layer", "raw_text + chunks", -8, "solid"),
        ("Citation Layer", "Agent", "CitedAnswer (grounded, w/ sources)", -9, "solid"),
        ("Agent", "Copilot API", "[opt] request draft ticket reply", -10.5, "dashed"),
        ("Copilot API", "Ticket Draft Action", "CitedAnswer + ticket metadata", -11.5, "dashed"),
        ("Ticket Draft Action", "LLM", "generate draft (reuses context)", -12.5, "dashed"),
        ("LLM", "Ticket Draft Action", "draft_reply text", -13.5, "dashed"),
        ("Ticket Draft Action", "Agent", "TicketDraftAction (requires_human_review=true)", -14.5, "dashed"),
    ]

    fig, ax = plt.subplots(figsize=(15, 11))
    top = 1.0
    bottom = min(m[3] for m in messages) - 1.3

    ax.set_xlim(-0.8, x_positions[actors[-1]] + 0.8)
    ax.set_ylim(bottom, top + 0.6)
    ax.axis("off")
    ax.set_title(
        "Northwind Support Copilot — Sequence Diagram\n"
        "(matplotlib rendering of diagrams/sequence_diagram.mmd — Cloudairy substitute)",
        fontsize=12, fontweight="bold", pad=10,
    )

    # lifelines + actor headers
    for actor in actors:
        x = x_positions[actor]
        ax.plot([x, x], [top, bottom + 0.4], color="#b5b9bf", linewidth=1.2, zorder=1)
        header = FancyBboxPatch(
            (x - 0.72, top), 1.44, 0.45,
            boxstyle="round,pad=0.03,rounding_size=0.06",
            linewidth=1.4, edgecolor="#34495e", facecolor="#eaf1f8", zorder=3,
        )
        ax.add_patch(header)
        ax.text(x, top + 0.225, actor, ha="center", va="center",
                 fontsize=8.4, fontweight="bold", zorder=4)

    # opt box background for the optional draft-reply branch
    opt_top = -10.1
    opt_bottom = -15.0
    opt_left = x_positions["Agent"] - 0.55
    opt_right = x_positions["Ticket Draft Action"] + 0.55
    opt_rect = mpatches.FancyBboxPatch(
        (opt_left, opt_bottom), opt_right - opt_left, opt_top - opt_bottom,
        boxstyle="square,pad=0.0", linewidth=1.2, edgecolor="#856404",
        facecolor="#fff8e1", alpha=0.55, zorder=0,
    )
    ax.add_patch(opt_rect)
    ax.text(opt_left + 0.1, opt_top - 0.15, "opt: Agent clicks “Draft Reply”",
             fontsize=7.6, style="italic", color="#856404", zorder=1)

    for src, dst, label, y, style in messages:
        x1, x2 = x_positions[src], x_positions[dst]
        color = "#2c3e50" if style == "solid" else "#856404"
        ax.annotate(
            "", xy=(x2, y), xytext=(x1, y),
            arrowprops=dict(arrowstyle="-|>", color=color, lw=1.3,
                             linestyle="solid" if style == "solid" else "dashed",
                             shrinkA=2, shrinkB=2),
            zorder=2,
        )
        mid = (x1 + x2) / 2
        ax.text(mid, y + 0.14, label, ha="center", va="bottom",
                 fontsize=7.0, color=color, zorder=3)

    ax.text(opt_left + 0.1, opt_bottom + 0.15,
             "Agent must manually review & send via existing reply pathway.\n"
             "Ticket Draft Action cannot send messages or modify CRM records.",
             fontsize=7.2, style="italic", color="#6c5400", zorder=1)

    out = HERE / "sequence_diagram.png"
    fig.tight_layout()
    fig.savefig(out, dpi=170, bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out}")


if __name__ == "__main__":
    render_architecture_diagram()
    render_sequence_diagram()
    print("Both diagrams rendered successfully.")
