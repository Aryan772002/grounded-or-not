"""A small, explainable lexical baseline for checking answer claims against text."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

STOP_WORDS = set("""a an the and or but if then than of to in on at by for from with without
about into over after before is are was were be been being do does did can could should
would will may might must it its this that these those they them their he she we you i
not no never only also as any all per each""".split())
NEGATIONS = {"not", "no", "never", "cannot", "without", "none", "prohibited", "forbidden"}
TOKEN_RE = re.compile(r"\b[\w]+(?:'[\w]+)?\b", re.UNICODE)
SENTENCE_RE = re.compile(r"(?<=[.!?])\s+|\n+")


@dataclass(frozen=True)
class ClaimResult:
    claim: str
    verdict: str
    evidence: str | None
    coverage: float
    note: str


def _stem(token: str) -> str:
    """Tiny suffix normalizer; intentionally not presented as linguistic stemming."""
    for suffix in ("ing", "ed", "es", "s"):
        if len(token) > len(suffix) + 3 and token.endswith(suffix):
            return token[:-len(suffix)]
    return token


def _tokens(text: str) -> list[str]:
    return [_stem(t.lower()) for t in TOKEN_RE.findall(text)
            if t.lower() not in STOP_WORDS and len(t) > 1]


def _sentences(text: str) -> list[str]:
    return [part.strip() for part in SENTENCE_RE.split(text) if part.strip()]


def split_claims(answer: str) -> list[str]:
    """Treat sentence-like units as claims, retaining the source wording."""
    return _sentences(answer)


def _numbers(text: str) -> set[str]:
    return set(re.findall(r"(?<!\w)\d+(?:\.\d+)?%?(?!\w)", text))


def _negated(text: str) -> bool:
    return any(t.lower().strip(".,;:()[]{}") in NEGATIONS for t in TOKEN_RE.findall(text))


def _score(claim: str, evidence: str) -> float:
    claim_terms, evidence_terms = set(_tokens(claim)), set(_tokens(evidence))
    if not claim_terms:
        return 0.0
    return len(claim_terms & evidence_terms) / len(claim_terms)


def check_answer(reference: str, answer: str, *, required_facts: Iterable[str] = ()) -> dict:
    """Return per-claim verdicts and optionally flag likely omitted required facts.

    This is a transparent lexical heuristic, not a semantic entailment model.
    """
    sources = _sentences(reference)
    results: list[ClaimResult] = []
    for claim in split_claims(answer):
        ranked = sorted(((_score(claim, source), source) for source in sources), reverse=True)
        coverage, evidence = ranked[0] if ranked else (0.0, None)
        has_numbers = _numbers(claim)
        number_mismatch = bool(has_numbers and evidence and not has_numbers.issubset(_numbers(evidence)))
        negation_conflict = bool(evidence and coverage >= 0.5 and _negated(claim) != _negated(evidence))

        if evidence is None or coverage < 0.20:
            verdict, note = "off_topic", "No reference sentence shares enough key terms to assess this claim."
        elif negation_conflict and coverage >= 0.5:
            verdict, note = "contradicts", "The closest matching sentence differs in negation; inspect the wording."
        elif number_mismatch:
            verdict, note = "partially_supported", "The topic overlaps, but the answer includes a number absent from the evidence."
        elif coverage >= 0.80:
            verdict, note = "supported", "Most key terms occur in the closest reference sentence."
        elif coverage >= 0.40:
            verdict, note = "partially_supported", "Some key terms match, but the sentence adds or changes details."
        else:
            verdict, note = "unsupported", "The closest reference sentence provides little lexical support."
        results.append(ClaimResult(claim, verdict, evidence, round(coverage, 3), note))

    omissions = []
    answer_terms = set(_tokens(answer))
    for fact in required_facts:
        fact_terms = set(_tokens(fact))
        if fact_terms and len(fact_terms & answer_terms) / len(fact_terms) < 0.5:
            omissions.append(fact)
    return {"claims": [asdict(item) for item in results], "omissions": omissions}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check answer claims against a reference text (lexical baseline).")
    parser.add_argument("--reference", type=Path, help="UTF-8 file containing the reference text")
    parser.add_argument("--answer", type=Path, help="UTF-8 file containing the answer")
    parser.add_argument("--required-fact", action="append", default=[], help="Fact the answer is expected to mention; repeat as needed")
    args = parser.parse_args(argv)
    reference = args.reference.read_text(encoding="utf-8") if args.reference else sys.stdin.read()
    answer = args.answer.read_text(encoding="utf-8") if args.answer else input("AI answer: ")
    print(json.dumps(check_answer(reference, answer, required_facts=args.required_fact), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
