"""Command line interface: generate, ingest, search, route."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from home_ai.fixtures import generate
from home_ai.rag.access import DEMO_POLICY, AccessDeniedError, AccessPolicy
from home_ai.rag.documents import iter_documents
from home_ai.rag.index import DocumentIndex
from home_ai.router import route

DEFAULT_DEMO_DIR = Path("data/demo")
DEFAULT_DB = Path("data/home_ai.sqlite")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="home_ai", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("generate", help="write the fictional demo documents")
    gen.add_argument("--out", type=Path, default=DEFAULT_DEMO_DIR)

    ing = sub.add_parser("ingest", help="index every document in a folder")
    ing.add_argument("folder", type=Path, nargs="?", default=DEFAULT_DEMO_DIR)
    ing.add_argument("--db", type=Path, default=DEFAULT_DB)

    sea = sub.add_parser("search", help="search the spaces a user may read")
    sea.add_argument("query")
    sea.add_argument("--user", required=True)
    sea.add_argument("--space", action="append", dest="spaces", help="limit to a space")
    sea.add_argument("--limit", type=int, default=3)
    sea.add_argument("--db", type=Path, default=DEFAULT_DB)
    sea.add_argument("--access", type=Path, help="JSON file mapping users to spaces")

    rte = sub.add_parser("route", help="show where a question would be answered, and why")
    rte.add_argument("question")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "generate":
        paths = generate(args.out)
        print(f"wrote {len(paths)} fictional documents to {args.out}")
        return 0

    if args.command == "ingest":
        if not args.folder.is_dir():
            print(f"error: {args.folder} is not a folder", file=sys.stderr)
            return 2
        args.db.parent.mkdir(parents=True, exist_ok=True)
        with DocumentIndex(args.db) as index:
            report = index.ingest(iter_documents(args.folder))
            print(
                f"added {report.added}, updated {report.updated}, "
                f"unchanged {report.unchanged}, {report.chunks} chunks; "
                f"spaces: {', '.join(index.spaces())}"
            )
        return 0

    if args.command == "search":
        policy = AccessPolicy.from_file(args.access) if args.access else DEMO_POLICY
        spaces = frozenset(args.spaces) if args.spaces else None
        if not args.db.is_file():
            print(f"error: no index at {args.db}, run 'ingest' first", file=sys.stderr)
            return 2
        with DocumentIndex(args.db) as index:
            try:
                hits = index.search(
                    args.query, user=args.user, policy=policy, spaces=spaces, limit=args.limit
                )
            except AccessDeniedError as exc:
                print(f"access denied: {exc}", file=sys.stderr)
                return 3
        if not hits:
            print("no results")
        for rank, hit in enumerate(hits, start=1):
            print(f"{rank}. [{hit.space}] {hit.title}  ({hit.path}, score {hit.score})")
            excerpt = " ".join(hit.text.split())
            print(f"   {excerpt[:160]}{'...' if len(excerpt) > 160 else ''}")
        return 0

    decision = route(args.question)
    print(f"target: {decision.target}")
    print(f"needs search: {'yes' if decision.needs_search else 'no'}")
    for reason in decision.reasons:
        print(f"- {reason}")
    return 0
