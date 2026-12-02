# Hestia

*In Greek myth, Hestia is the goddess of the hearth and the home: she keeps the fire at the
centre of the house and looks after the family.*

A local-first AI assistant for a household, written in Python.

It indexes the family's documents (bills, contracts, school letters, travel plans) by **space**,
lets each person search only the spaces they are allowed to see, and decides for every question
whether it can be answered by a small local model or needs a cloud model, with the reason.

> **Status: started on 2 December 2026, in progress.** What exists today is the retrieval core,
> the router, the fictional data generator and the CLI. Model calls, the privacy layer, the
> Home Assistant client and the HTTP API are on the [roadmap](#roadmap) and are not built yet.

The repository only ever contains **fictional data**: an invented family, Alex and Sam Martin,
invented suppliers and an invented school. Real documents live outside the code folder on the
machine that runs it and are never committed.

## Architecture

```mermaid
flowchart LR
    Q[Question] --> R{Router<br/>rules + reasons}
    R -- "household documents<br/>or simple question" --> L[Local model<br/><i>roadmap</i>]
    R -- "reasoning / writing<br/>long question" --> P[Privacy layer<br/><i>roadmap</i>] --> C[Cloud model<br/><i>roadmap</i>]
    R -- needs search --> S[Search]

    subgraph RAG [Retrieval, built]
        F[Folder of .md / .txt] --> D[Loader<br/>header: title, space, language]
        D --> K[Chunker<br/>paragraphs, size limit]
        K --> I[(SQLite FTS5)]
        S --> A{Access policy<br/>user to spaces}
        A -- allowed spaces only --> I
    end

    G[Fictional data generator] --> F
```

Built today: router, loader, chunker, SQLite FTS5 index, access policy, generator, CLI.

## Quick start

Python 3.12 and nothing else: the runtime uses only the standard library.

```bash
PYTHONPATH=src python3.12 -m hestia generate
PYTHONPATH=src python3.12 -m hestia ingest
PYTHONPATH=src python3.12 -m hestia search "water bill" --user alex
```

Development checks (ruff, strict mypy, pytest), the same as CI:

```bash
make venv
make check
```

## Real output

Captured from the commands above on 2 December 2026.

```text
$ python -m hestia generate
wrote 11 fictional documents to data/demo

$ python -m hestia ingest
added 11, updated 0, unchanged 0, 16 chunks; spaces: family, household, school, travel

$ python -m hestia ingest
added 0, updated 0, unchanged 11, 0 chunks; spaces: family, household, school, travel

$ python -m hestia search "school trip museum" --user sam
1. [school] School trip authorisation  (school/school_trip_authorisation_ca.md, score 3.137)
   Escola Pins Blaus (escola fictícia) Autorització de sortida: visita al museu de la ciència Data de la sortida: 18 de desembre de 2026. Sortida a les 9.00 i torn...
2. [school] School calendar 2026-2027  (school/school_calendar_ca.md, score 1.102)
   Escola Pins Blaus (escola fictícia) Calendari escolar del curs 2026-2027 Inici de curs: 8 de setembre de 2026. Vacances de Nadal: del 22 de desembre de 2026 al ...
3. [school] School lunch fees  (school/school_lunch_fees_es.md, score 1.007)
   Escola Pins Blaus (escuela ficticia) Comedor escolar: cuotas del curso 2026-2027 Cuota mensual del comedor: 132 euros. Día suelto: 8,20 euros. Las bajas del com...

$ python -m hestia search "school trip museum" --user alex
1. [travel] Lisbon trip itinerary  (travel/trip_lisbon_itinerary_en.md, score 2.785)
   Martin family trip to Lisbon (fictional itinerary) Outbound flight: 27 December 2026, departs 08:40, arrives 09:55 local time. Return flight: 2 January 2027, de...
2. [family] Weekly family planning  (family/weekly_planning_en.md, score 0.674)
   Martin household weekly planning (fictional) Monday: Alex cooks, Sam does the school run. Recycling bins go out at 20:00. Tuesday: swimming lesson at 18:00, Sam...

$ python -m hestia search "calendar" --user alex --space school
access denied: 'alex' cannot read: school

$ python -m hestia route "How much was the electricity bill in November?"
target: local
needs search: yes
- mentions household documents (bill)
- private data stays local until the privacy layer exists

$ python -m hestia route "Explain how a heat pump works"
target: cloud
needs search: no
- asks for reasoning or writing (explain)
```

The same query gives different results for Sam and Alex: Alex has no access to the `school`
space, so the school documents are never read for Alex, and asking for that space explicitly is
refused instead of silently returning nothing.

## Technical choices

| Choice | Why |
| --- | --- |
| Standard library only at runtime | Runs on a small home server with no install step and nothing to keep patched. |
| SQLite FTS5 with BM25 | Keyword search with ranking in one file, fast on a few thousand documents, no service to run. |
| `unicode61 remove_diacritics` tokenizer | Documents are in Catalan, Spanish and English: `poliza` finds `póliza`. |
| Space filter inside the SQL query | Chunks from other spaces are never loaded, so a bug in later code cannot leak them. |
| Unknown user or forbidden space raises | An empty result could hide a configuration mistake; an error cannot. |
| User text reduced to quoted terms | The query cannot inject FTS5 syntax. |
| Rule-based router | Free, instant, testable, and every decision explains itself. A model can replace it later if the benchmark shows a gain. |
| Document questions stay local | Private data must not reach a cloud model before the privacy layer can mask it. |
| Re-ingest by checksum | Running ingest again only touches documents that changed. |
| Deterministic fictional data | Tests and the future benchmark always see the same documents. |

Known limits today: search is keyword based, so a question must share words with the document or
its title (titles are in English to bridge languages). Semantic search with local embeddings is
on the roadmap.

## Project layout

```text
src/hestia/
  fixtures.py        fictional Martin household documents
  router.py          local or cloud, with reasons
  cli.py             generate / ingest / search / route
  rag/
    documents.py     load .md / .txt with an optional header
    chunking.py      paragraph-based chunks
    access.py        which user reads which spaces
    index.py         SQLite FTS5 index and search
tests/               pytest suite (45 tests)
```

## Roadmap

1. **Privacy layer**: mask names, addresses, bank details and phone numbers before a question
   reaches a cloud model, then restore them in the answer.
2. **Model adapters** behind one interface: Ollama (local), Claude and OpenRouter (cloud).
3. **Semantic search**: local embeddings stored in SQLite, combined with FTS5 (hybrid ranking).
4. **More formats**: PDF and Word ingestion.
5. **Home Assistant client** through its API, with a simulated house for tests.
6. **HTTP API** with FastAPI: `/ask`, `/search`, `/ingest`.
7. **Benchmark**, local and free: routing accuracy, retrieval accuracy per space, latency, cost.
8. Docker Compose deployment and a pre-push check that blocks personal data.

## Development workflow

Work happens on review branches, is checked by CI (ruff, mypy strict, pytest on Python 3.12),
reviewed, then merged into `main`. The home server only pulls tagged versions of `main`; nothing is
developed on it and no data flows back into the repository.
