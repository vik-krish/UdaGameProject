from __future__ import annotations

import re
from dataclasses import dataclass

from udaplay.agent.tools_web import WebHit
from udaplay.memory.store import MemoryFact


@dataclass
class ParsedFact:
    fact: MemoryFact
    snippet: str


def parse_web_facts(query: str, web_hits: list[WebHit]) -> list[ParsedFact]:
    """Heuristic parser that extracts simple facts from web snippets.

    This intentionally avoids hallucination: it only persists facts that match conservative patterns.
    """
    out: list[ParsedFact] = []

    # Example pattern: "X developed Y" or "Y was developed by X"
    dev_pat = re.compile(r"(?i)(?:developed by|developer|developed)[:\s]+([A-Za-z0-9&\-\.,' ]{2,80})")
    pub_pat = re.compile(r"(?i)(?:published by|publisher|published)[:\s]+([A-Za-z0-9&\-\.,' ]{2,80})")
    rel_pat = re.compile(r"(?i)(?:released on|release date|released)[:\s]+([A-Za-z0-9\-\., ]{4,40})")

    # Attempt to infer subject from query (very conservative)
    # If query begins with 'What is <company> working on', subject is the company.
    subj = None
    m = re.search(r"(?i)what is (.+?) working on", query)
    if m:
        subj = m.group(1).strip()

    for h in web_hits:
        text = f"{h.title}{h.content}".strip()

        # working_on: look for 'working on <X>' in snippet when company subject known
        if subj:
            m2 = re.search(r"(?i)working on ([A-Za-z0-9: \-\.,'&]{2,80})", text)
            if m2:
                obj = m2.group(1).strip()
                out.append(ParsedFact(MemoryFact(subj, 'working_on', obj, h.url), text[:280]))

        # generic developer/publisher/release-date facts (subject unknown; store as 'unknown')
        mdev = dev_pat.search(text)
        if mdev:
            out.append(ParsedFact(MemoryFact('unknown', 'developer', mdev.group(1).strip(), h.url), text[:280]))
        mpub = pub_pat.search(text)
        if mpub:
            out.append(ParsedFact(MemoryFact('unknown', 'publisher', mpub.group(1).strip(), h.url), text[:280]))
        mrel = rel_pat.search(text)
        if mrel:
            out.append(ParsedFact(MemoryFact('unknown', 'release_date', mrel.group(1).strip(), h.url), text[:280]))

    return out
