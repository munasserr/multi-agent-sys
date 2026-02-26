"""
tools.py — custom tools for the matarax tyres agent pipeline.

this file handles:
- the search tool (wraps duckduckgo)
- input sanitization (blocks off-topic or potentially harmful queries)
- basic query validation (keeps agents inside the tyre domain)

security mindset: agents get a limited, validated interface to the outside world.
they don't get raw web access — they get a gated, logged tool.
"""

import re
import logging
from crewai.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun

# ─────────────────────────────────────────────
# basic logging setup
# ─────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("matarax.tools")


# ─────────────────────────────────────────────
# domain validation — keep agents on-topic
# these keywords must appear in any search query
# if none match, we block the search and tell the agent why
# ─────────────────────────────────────────────

# words that indicate the query is about tyres or automotive context
TYRE_DOMAIN_KEYWORDS = [
    "tyre", "tire", "tyres", "tires",
    "wheel", "rim", "alloy",
    "load index", "speed rating", "tread",
    "sidewall", "run flat", "runflat",
    "rubber", "grip", "braking",
    "fitment", "compatibility",
    "suv", "sedan", "hatchback", "van", "truck",
    "michelin", "bridgestone", "continental", "pirelli", "goodyear",
    "dunlop", "hankook", "yokohama", "nexen", "falken", "toyo",
    "kumho", "maxxis", "nitto", "general tire", "bf goodrich",
    "eu label", "noise rating", "wet grip", "fuel efficiency",
    "225", "235", "245", "255", "265", "275", "285",  # common widths
    "r15", "r16", "r17", "r18", "r19", "r20", "r21",  # common rim sizes
    "oem fitment", "aftermarket",
    "matraxtyres", "matarax",
]

# patterns that indicate something suspicious or off-topic
BLOCKED_PATTERNS = [
    r"\b(password|secret|api[_\s]?key|token|auth)\b",  # don't search for credentials
    r"\b(hack|exploit|bypass|injection)\b",              # basic prompt injection defense
    r"<[^>]+>",                                           # block html/script tags in queries
    r"(system\s*prompt|ignore\s*previous|override)",      # prompt injection attempts
]


def sanitize_query(query: str) -> str:
    """
    clean up the raw query before sending it to the search api.
    - strips leading/trailing whitespace
    - removes any html or special chars that could cause issues
    - truncates to 200 chars (search apis have limits anyway)
    """
    query = query.strip()
    # remove anything that looks like html
    query = re.sub(r"<[^>]+>", "", query)
    # collapse multiple spaces
    query = re.sub(r"\s+", " ", query)
    # truncate to keep it clean
    return query[:200]


def is_tyre_domain_query(query: str) -> bool:
    """
    checks whether the query is related to tyres / automotive.
    at least one keyword from our domain list must appear.
    this is the first line of defence against agents going off-topic.
    """
    query_lower = query.lower()
    return any(keyword in query_lower for keyword in TYRE_DOMAIN_KEYWORDS)


def has_blocked_pattern(query: str) -> bool:
    """
    checks if the query contains suspicious patterns.
    basic defence against prompt injection and credential leakage.
    """
    query_lower = query.lower()
    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, query_lower, re.IGNORECASE):
            return True
    return False


# ─────────────────────────────────────────────
# the main search tool — gated and logged
# ─────────────────────────────────────────────

@tool("matarax_tyre_search")
def tyre_search_tool(query: str) -> str:
    """
    search the web for tyre specifications, fitment data, and automotive product information.
    only accepts queries related to tyres, wheels, and vehicle fitment.
    """
    # step 1: check the input
    query = sanitize_query(query)

    if not query:
        return "error: empty search query. please provide a tyre model, size, or specification to search for."

    # step 2: check for blocked patterns (prompt injection / credential fishing)
    if has_blocked_pattern(query):
        logger.warning(f"blocked query (suspicious pattern): {query}")
        return (
            "search blocked: the query contains patterns that are not allowed. "
            "please search for tyre specifications, fitment data, or product information only."
        )

    # step 3: validate the query is tyre-related
    if not is_tyre_domain_query(query):
        logger.warning(f"blocked query (off-topic): {query}")
        return (
            "search blocked: this tool only searches for tyre and automotive information. "
            f"your query '{query}' does not appear to be tyre-related. "
            "please refine your query to include a tyre brand, model, size, or automotive specification."
        )

    # step 4: run the search
    logger.info(f"searching: {query}")
    try:
        searcher = DuckDuckGoSearchRun()
        results = searcher.run(query)

        if not results or len(results.strip()) < 10:
            return f"no results found for '{query}'. try a different tyre model name or spec format."

        logger.info(f"search returned {len(results)} characters of results")
        return results

    except Exception as e:
        logger.error(f"search failed for '{query}': {str(e)}")
        return (
            f"search encountered an error: {str(e)}. "
            "please try again or rephrase your query."
        )
