"""Decide where a question should be answered: on the local model or in the cloud.

The router is plain rules, not a model, so it costs nothing to run and every
decision comes with the reasons that produced it. The rules, in order:

1. A question about the household's own documents stays local. Private data
   must not leave the house until the privacy layer (see the roadmap) can
   mask it before sending.
2. A home control command stays local: it is short and must be fast.
3. A question asking for heavy reasoning or writing, or a long question,
   goes to the cloud.
4. Anything else is a simple question and stays local.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import StrEnum


class Target(StrEnum):
    LOCAL = "local"
    CLOUD = "cloud"


@dataclass(frozen=True)
class RouteDecision:
    target: Target
    needs_search: bool
    reasons: list[str] = field(default_factory=list)


# Words that point to the household's own documents (en, es, ca).
DOCUMENT_HINTS = frozenset(
    {
        "bill",
        "bills",
        "invoice",
        "contract",
        "rent",
        "insurance",
        "policy",
        "school",
        "trip",
        "flight",
        "hotel",
        "planning",
        "schedule",
        "boiler",
        "factura",
        "facturas",
        "contrato",
        "alquiler",
        "seguro",
        "póliza",
        "escuela",
        "colegio",
        "viaje",
        "rebut",
        "contracte",
        "lloguer",
        "assegurança",
        "escola",
        "viatge",
        "sortida",
    }
)

# Words that ask for real reasoning or writing.
COMPLEX_HINTS = frozenset(
    {
        "analyse",
        "analyze",
        "compare",
        "explain",
        "summarise",
        "summarize",
        "draft",
        "write",
        "translate",
        "plan",
        "why",
        "pros",
        "cons",
        "analiza",
        "compara",
        "explica",
        "resume",
        "redacta",
        "traduce",
        "analitza",
        "resumeix",
        "tradueix",
    }
)

# Words that start a home control command.
COMMAND_HINTS = frozenset(
    {"turn", "switch", "open", "close", "dim", "set", "enciende", "apaga", "encén"}
)

LONG_QUESTION_WORDS = 40

_WORD = re.compile(r"\w+", re.UNICODE)


def route(question: str) -> RouteDecision:
    """Return where ``question`` should go, whether it needs a document search, and why."""
    words = _WORD.findall(question.lower())
    if not words:
        return RouteDecision(Target.LOCAL, False, ["empty question: nothing to send anywhere"])

    vocabulary = set(words)
    doc_terms = sorted(vocabulary & DOCUMENT_HINTS)
    complex_terms = sorted(vocabulary & COMPLEX_HINTS)
    needs_search = bool(doc_terms)

    if doc_terms:
        reasons = [f"mentions household documents ({', '.join(doc_terms)})"]
        reasons.append("private data stays local until the privacy layer exists")
        if complex_terms:
            reasons.append(f"complex request ({', '.join(complex_terms)}) kept local anyway")
        return RouteDecision(Target.LOCAL, needs_search, reasons)

    if words[0] in COMMAND_HINTS:
        return RouteDecision(Target.LOCAL, False, [f"home control command ({words[0]})"])

    if complex_terms:
        return RouteDecision(
            Target.CLOUD, False, [f"asks for reasoning or writing ({', '.join(complex_terms)})"]
        )

    if len(words) > LONG_QUESTION_WORDS:
        return RouteDecision(
            Target.CLOUD, False, [f"long question ({len(words)} words > {LONG_QUESTION_WORDS})"]
        )

    return RouteDecision(Target.LOCAL, False, [f"short simple question ({len(words)} words)"])
