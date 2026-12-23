# Grounded or Not

![Python test workflow](https://github.com/Aryan772002/grounded-or-not/actions/workflows/tests.yml/badge.svg)

A small, dependency-free checker that compares each sentence in an answer with a reference document. It returns a verdict, the closest reference sentence, a lexical coverage score, and a short reason.

**Try the browser demo:** https://aryan772002.github.io/grounded-or-not/

The static demo runs the same style of lexical baseline in your browser. It sends no text to a server. The Python CLI below is the reference implementation and includes automated tests.

## Run it

Requires Python 3.10 or newer. There are no third-party packages.

    python -m unittest discover -v

Save a policy and an answer as UTF-8 text files, then run:

    python grounded_checker.py --reference policy.txt --answer answer.txt

The command prints JSON. Add expected facts with repeated --required-fact options:

    python grounded_checker.py --reference policy.txt --answer answer.txt --required-fact "original payment method"

You can also omit --reference and paste the reference into standard input; the answer is then requested interactively.

## Verdicts

- supported: at least 80% of the answer's non-stopword terms appear in the closest reference sentence.
- partially_supported: some terms match, while details or numbers differ.
- unsupported: there is limited overlap with a reference sentence.
- contradicts: the closest matching sentence has a different basic negation signal.
- off_topic: no reference sentence has enough key-term overlap to assess the claim.

These are deterministic lexical heuristics. The score is term coverage, not a probability or a factuality confidence. --required-fact checks whether the answer repeats enough terms from each supplied fact; it does not discover required facts automatically.

## Examples and checks

examples.py contains three authored cases: a supported return rule, an unrelated shipping claim, and a return claim that changes the item condition and deadline. test_grounded_checker.py runs those cases and also checks a missing required fact and a simple negation conflict. GitHub Actions runs the suite on Python 3.10 and 3.14 for pushes and pull requests.

## What I would change next

I would add a more careful claim splitter and a synonym-aware matching option, then evaluate both on a larger hand-labeled set. This baseline can miss paraphrases, be fooled by shared vocabulary, and mistake a missing word such as “not” for a contradiction even when sentences discuss different scopes. A human should review its evidence and verdicts.
