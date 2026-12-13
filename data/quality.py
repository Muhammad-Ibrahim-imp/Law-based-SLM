"""Data-quality signals for the legal pretraining and SFT corpora (analysis only).

Pure functions over one document's text; the scripts in ``scripts/data_quality/``
run them over the corpora and write ``results/data_quality/``. Nothing here
changes data.

Citation and court parsing use Free Law Project's eyecite / reporters-db /
courts-db. Hand-written patterns are used only for things those libraries don't
cover (opinion headers' dates, page markers, boilerplate, quotations).
"""
from __future__ import annotations

import hashlib
import logging
import re
from collections import Counter
from functools import lru_cache

SEED = 42
EYECITE_CHARS = 8_000      # shortcut: full-pass citation parsing reads the first 8k chars (eyecite ~300k chars/s); sample stats use the whole doc

STATES = ["Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado", "Connecticut", "Delaware",
          "Florida", "Georgia", "Hawaii", "Idaho", "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky",
          "Louisiana", "Maine", "Maryland", "Massachusetts", "Michigan", "Minnesota", "Mississippi", "Missouri",
          "Montana", "Nebraska", "Nevada", "New Hampshire", "New Jersey", "New Mexico", "New York",
          "North Carolina", "North Dakota", "Ohio", "Oklahoma", "Oregon", "Pennsylvania", "Rhode Island",
          "South Carolina", "South Dakota", "Tennessee", "Texas", "Utah", "Vermont", "Virginia", "Washington",
          "West Virginia", "Wisconsin", "Wyoming", "District of Columbia"]
POSTAL = dict(zip("AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH "
                  "NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC".split(), STATES))
_STATE_LOWER = {s.lower(): s for s in STATES}
COURT_LEVELS = ("us_supreme", "federal_appellate", "federal_district", "state_supreme",
                "state_appellate", "state_trial", "other", "unknown")


def stable_fraction(key: str, seed: int = SEED) -> float:
    """Deterministic value in [0, 1) for sampling (Python's hash() is salted)."""
    return int.from_bytes(hashlib.sha256(f"{seed}:{key}".encode()).digest()[:8], "big") / 2 ** 64


def in_sample(doc_id: str, rate: float = 0.10, seed: int = SEED) -> bool:
    return stable_fraction(doc_id, seed) < rate


# ============================================================ document type (A1b)
def doc_type(source: str) -> str:
    if source in ("state_code", "uscode"):
        return "statute_code"
    if source == "fre":
        return "rules"
    return "case"


_DISSENT = re.compile(r"\b(?:J\.|JJ\.|C\.\s?J\.|P\.\s?J\.|Justice|Judge|JUSTICE|JUDGE|[A-Z]{3,})[,:]?\s+"
                      r"(?:\w+\s+){0,6}?dissent(?:ing|s)\b|^\W*I (?:must |would )?(?:respectfully )?dissent\b"
                      r"|^\W*DISSENT(?:ING)?(?: OPINION)?\b|^\W*Dissenting [Oo]pinion\b", re.M)
_CONCUR = re.compile(r"\b(?:J\.|JJ\.|C\.\s?J\.|P\.\s?J\.|Justice|Judge|JUSTICE|JUDGE|[A-Z]{3,})[,:]?\s+"
                     r"(?:\w+\s+){0,6}?concur(?:ring|s)\b|^\W*I (?:respectfully )?concur\b"
                     r"|^\W*CONCUR(?:RING)?(?: OPINION)?\b|^\W*Concurring [Oo]pinion\b", re.M)
_MAJORITY = re.compile(r"delivered the opinion|opinion of the court|for the (?:majority|court)\b|"
                       r"\bOPINION\b\s*$|PER CURIAM", re.I | re.M)
_ORDER_CUE = re.compile(r"^\W*(?:ORDER|ORDER AND JUDGMENT|JUDGMENT ORDER)\b|\bit is (?:hereby )?ordered\b|"
                        r"\b(?:motion|petition|application|request)\b[^.]{0,120}\b(?:is|are|be|was)\s+"
                        r"(?:hereby )?(?:granted|denied|dismissed)\b|\bappeal (?:is )?dismissed\b", re.I | re.M)
_MEMO_CUE = re.compile(r"\bMEMORANDUM(?: OPINION| DECISION| AND ORDER| DISPOSITION)?\b|"
                       r"\bNOT (?:DESIGNATED |RECOMMENDED )?FOR (?:FULL[- ]TEXT )?PUBLICATION\b|\bUNPUBLISHED\b|"
                       r"\bNON-?PRECEDENTIAL\b|\bSUMMARY ORDER\b|\bunpublished (?:opinion|disposition)\b|"
                       r"\bMemorandum [Oo]pinion\b|\bNot for [Pp]ublication\b")


def case_subtype(text: str) -> str:
    """'dissent' / 'concurrence' / 'order' / 'memorandum' / 'opinion' from cheap text cues.

    Separate opinions: a dissent/concurrence cue in the first 400 chars that isn't
    preceded by a majority cue (majority headers list the dissenters). Orders: under
    600 words with an order cue. Memorandum/unpublished: a cue in the first 2,000 chars.
    """
    head = text[:400]
    words = len(text.split())
    for pat, label in ((_DISSENT, "dissent"), (_CONCUR, "concurrence")):
        m = pat.search(head)
        if m and not _MAJORITY.search(head[:m.start()]):
            return label
    if words < 600 and _ORDER_CUE.search(text[:2000]):
        return "order"
    if _MEMO_CUE.search(text[:2000]):
        return "memorandum"
    return "opinion"


# ============================================================ court / jurisdiction / year
@lru_cache(maxsize=1)
def _courts():
    import courts_db
    return {c["id"]: c for c in courts_db.courts}


def court_level(court: dict) -> str:
    """Map a courts-db record to one of COURT_LEVELS (courts-db's own ``level`` is incomplete)."""
    cid, name = court["id"], court.get("name") or ""
    if court.get("system") == "federal":
        if cid == "scotus":
            return "us_supreme"
        if re.fullmatch(r"ca\d+|cadc|cafc", cid):
            return "federal_appellate"
        if court.get("type") == "trial" or re.search(r"District Court", name):
            return "federal_district"
        return "other"
    if court.get("system") == "state":
        top = r"Court of Appeals of (?:Maryland|New York)|Court of Criminal Appeals of (?:Texas|Oklahoma)"
        if court.get("level") == "colr" or re.search(top, name):
            return "state_supreme"
        if court.get("level") == "iac" or re.search(r"Appeal|Appellate|Superior Court of Pennsylvania|"
                                                    r"Commonwealth Court", name):
            return "state_appellate"
        if re.search(r"Supreme (?:Judicial )?Court", name) and "New York" not in name:
            return "state_supreme"
        return "state_trial"
    return "other"


def court_jurisdiction(court: dict) -> str:
    if court.get("system") == "federal":
        return "federal"
    loc = court.get("location") or ""
    if loc == "Washington D.C.":
        return "District of Columbia"
    return loc if loc in STATES else "other"


_HEADER_COURT = re.compile(r"court|tribunal", re.I)


_LOWER_COURT_LINE = re.compile(r"\W*(?:on )?(?:appeal(?:ed)?|petition|certiorari|review)\b.{0,40}\bfrom|"
                               r"\W*from the|\W*before|\W*cite as|.{0,40}\b(?:trial|lower) court\b", re.I)
_STATE_RE = re.compile(r"\b(" + "|".join(sorted((s.upper() for s in STATES), key=len, reverse=True)) + r")\b")
_KW_LEVELS = (   # (pattern on the upper-cased header window, level, federal?)
    (r"SUPREME COURT OF THE UNITED STATES|UNITED STATES SUPREME COURT", "us_supreme", True),
    (r"UNITED STATES COURT OF APPEALS|U\. ?S\. COURT OF APPEALS|CIRCUIT COURT OF APPEALS", "federal_appellate", True),
    (r"UNITED STATES BANKRUPTCY COURT|BANKRUPTCY APPELLATE PANEL", "other", True),
    (r"UNITED STATES DISTRICT COURT|U\. ?S\. DISTRICT COURT|DISTRICT COURT OF THE UNITED STATES", "federal_district", True),
    (r"COURT OF APPEALS? OF (?:MARYLAND|NEW YORK)\b|COURT OF CRIMINAL APPEALS OF (?:TEXAS|OKLAHOMA)",
     "state_supreme", False),
    (r"COURT OF (?:CRIMINAL |CIVIL )?APPEALS?\b|APPELLATE (?:COURT|DIVISION)|SUPERIOR COURT OF PENNSYLVANIA|"
     r"COMMONWEALTH COURT|DISTRICT COURT OF APPEAL|APPEALS COURT|APPELLATE TERM", "state_appellate", False),
    (r"SUPREME (?:JUDICIAL )?COURT", "state_supreme", False),
    (r"(?:CIRCUIT|DISTRICT|SUPERIOR|COUNTY|FAMILY|JUVENILE|PROBATE|CHANCERY|MUNICIPAL|SURROGATE'?S?) COURT|"
     r"COURT OF COMMON PLEAS|COURT OF CHANCERY|COURT OF CLAIMS|CRIMINAL COURT", "state_trial", False),
)


def header_court(text: str, max_lines: int = 12) -> dict | None:
    """The court that issued an opinion, from its header lines.

    First courts-db (``find_court``) on each short header line naming a court; if
    none matches (courts-db wants clean names, so "IN THE COURT OF CRIMINAL APPEALS OF
    TENNESSEE AT KNOXVILLE" fails), court-type keywords plus a state name in the
    joined header window. Lines naming the lower court ("Appeal from ...") are skipped.
    Returns {"court_id", "court_level", "jurisdiction", "basis"} or None.
    """
    from courts_db import find_court
    courts = _courts()
    lines = [ln.strip() for ln in text[:1500].split("\n")[:max_lines]]
    lines = [ln for ln in lines if 4 <= len(ln) <= 160 and not _LOWER_COURT_LINE.match(ln)]
    tried = 0
    for line in lines:
        if _HEADER_COURT.search(line) and tried < 3:    # find_court costs ~10 ms per call
            tried += 1
            ids = find_court(line)
            if ids:
                c = courts[ids[0]]
                return {"court_id": ids[0], "court_level": court_level(c),
                        "jurisdiction": court_jurisdiction(c), "basis": "courts_db"}
    window = " ".join(lines).upper()
    if "COURT" not in window:
        return None
    for pat, level, federal in _KW_LEVELS:
        m = re.search(pat, window)
        if not m:
            continue
        if federal:
            return {"court_id": None, "court_level": level, "jurisdiction": "federal", "basis": "keywords"}
        st = _STATE_RE.search(window.replace("UNITED STATES", ""))
        if st:
            name = st.group(1).title().replace(" Of ", " of ")
            if name == "New York" and level == "state_supreme" and "APPELLATE" not in window:
                level = "state_trial"     # New York's Supreme Court is a trial court
            return {"court_id": None, "court_level": level, "jurisdiction": name, "basis": "keywords"}
    return None


@lru_cache(maxsize=1)
def _reporter_states() -> dict[str, str]:
    """Reporter/law abbreviation -> state, when the reporter belongs to exactly one state."""
    import reporters_db as R
    out = {}
    for key, entries in R.REPORTERS.items():
        e = entries[0]
        if e.get("cite_type") not in ("state", "neutral"):
            continue
        codes = {m.split(";")[0].split(":")[1] for m in e.get("mlz_jurisdiction") or [] if m.startswith("us:")}
        state = None
        if len(codes) == 1:
            state = POSTAL.get(next(iter(codes)).upper())
        if state is None:     # neutral cites often lack mlz: use the state in the reporter's name
            hits = [s for s in STATES if re.search(rf"\b{s}\b", e.get("name") or "")]
            state = hits[0] if len(hits) == 1 else None
        if state:
            for ed in list(e.get("editions", {})) + list(e.get("variations", {})):
                out[ed] = state
    prefixes = {}
    for key, entries in R.LAWS.items():
        j = entries[0].get("jurisdiction") or ""
        if j in STATES:
            for k in [key] + list(entries[0].get("variations") or []):
                out[k] = j
            prefixes.setdefault(key.split()[0], set()).add(j)
    for p, js in prefixes.items():    # "Tex. Penal Code Ann." -> "Tex." -> Texas
        if len(js) == 1:
            out.setdefault("prefix:" + p, next(iter(js)))
    return out


def _law_state(rep: str, rs: dict) -> str | None:
    return rs.get(rep) or (rs.get("prefix:" + rep.split()[0]) if rep else None)


@lru_cache(maxsize=1)
def _tokenizer():
    logging.getLogger("eyecite").setLevel(logging.CRITICAL)
    try:
        import os
        from eyecite.tokenizers import HyperscanTokenizer
        return HyperscanTokenizer(cache_dir=os.path.expanduser("~/.cache/eyecite_hs"))
    except Exception:         # hyperscan missing: the default tokenizer gives the same results, ~2x slower
        from eyecite.tokenizers import default_tokenizer
        return default_tokenizer


def citations(text: str):
    from eyecite import get_citations
    logging.disable(logging.WARNING)   # eyecite logs "Unknown overlap case" for many documents
    try:
        return get_citations(text, tokenizer=_tokenizer())
    finally:
        logging.disable(logging.NOTSET)


# Lower federal court reporters only: state courts cite U.S. / S. Ct. / L. Ed. constantly.
_FED_CASE = re.compile(r"^(?:F\.|F\.\dd|F\.4th|F\. ?Supp\.|F\. ?Supp\. ?\dd|"
                       r"F\. ?Supp\. ?3d|F\.R\.D\.|B\.R\.|Fed\. ?Appx\.|F\. ?App'x|M\.J\.|C\.M\.A\.)$")


def citation_profile(text: str) -> dict:
    """Counts of case and statute citations, state votes and federal votes (eyecite)."""
    from eyecite.models import FullCaseCitation, FullLawCitation, ShortCaseCitation, IdCitation, SupraCitation
    rs = _reporter_states()
    votes, fed = Counter(), 0
    n_case = n_law = n_short = n_fed_law = 0
    min_year = 0      # latest reporter-edition start year among cited reporters (a lower bound)
    for c in citations(text):
        if isinstance(c, FullCaseCitation):
            n_case += 1
            rep = c.groups.get("reporter", "")
            if rep in rs:
                votes[rs[rep]] += 1
            elif _FED_CASE.match(rep):
                fed += 1
            ed = getattr(c, "edition_guess", None)
            if ed is not None and ed.start is not None:
                min_year = max(min_year, ed.start.year)
        elif isinstance(c, FullLawCitation):
            n_law += 1
            rep = c.groups.get("reporter", "")
            if _law_state(rep, rs):
                votes[_law_state(rep, rs)] += 1
            elif rep in ("U.S.C.", "C.F.R.", "U.S.C.A.") or rep.startswith("Fed. R."):
                n_fed_law += 1
                fed += 1
        elif isinstance(c, (ShortCaseCitation, IdCitation, SupraCitation)):
            n_short += 1
    return {"case_cites": n_case, "law_cites": n_law, "short_cites": n_short, "fed_votes": fed,
            "state_votes": dict(votes), "edition_min_year": min_year}


def vote_jurisdiction(state_votes: dict, fed_votes: int, min_votes: int = 3) -> str | None:
    """'federal', a state, or None: a state needs >=50% of all votes and >=3; federal >=70%."""
    total = sum(state_votes.values()) + fed_votes
    if total < min_votes:
        return None
    if state_votes:
        s, k = max(state_votes.items(), key=lambda kv: kv[1])
        if k / total >= 0.5:
            return s
    if fed_votes / total >= 0.7:
        return "federal"
    return None


_MONTH = r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sept?(?:ember)?|" \
         r"Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\.?"
_DATE = re.compile(rf"\b{_MONTH}\s+\d{{1,2}},?\s+(1[789]\d\d|20[0-2]\d)\b", re.I)
_PAREN_YEAR = re.compile(r"\((?:[^()\n]{0,80}?[\s.,])?(1[6-9]\d\d|20[0-2]\d)\)")
_CITE_AS_YEAR = re.compile(r"\b(19\d\d|20[0-2]\d)[- ](?:Ohio|ND|SD|ME|MT|UT|WY|WI|VT|OK|NM|IL App|IL|Ark\.?|"
                           r"S\.D\.|N\.D\.|Pa\. Super|PA Super|COA|CO|Ohio App|NMSC|NMCA|WI App|VT)\b")
MAX_YEAR = 2023


def infer_year(text: str, edition_min_year: int = 0) -> tuple[int | None, str]:
    """Decision year estimate and its basis.

    'header_date': the latest full date in the first 2,500 chars (Filed/Decided lines);
    'cited_year': else the latest year in a citation parenthetical, which is a lower
    bound (opinions cite older cases), raised to the newest cited reporter series' start.
    """
    head = [int(y) for y in _DATE.findall(text[:2500]) if int(y) <= MAX_YEAR]
    head += [int(y) for y in _CITE_AS_YEAR.findall(text[:600])]
    if head:
        return max(head), "header_date"
    years = [int(y) for y in _PAREN_YEAR.findall(text[:30_000]) if int(y) <= MAX_YEAR]
    if years or edition_min_year:
        return max(years + [edition_min_year]), "cited_year"
    return None, "none"


def infer_metadata(text: str) -> dict:
    """Court id, jurisdiction, court level, year for one opinion, with the basis of each."""
    h = header_court(text)
    prof = citation_profile(text[:EYECITE_CHARS])
    out = {"court_id": None, "jurisdiction": None, "court_level": "unknown", "jurisdiction_basis": "none",
           "court_basis": "none"}
    if h:
        out.update(court_id=h["court_id"], court_level=h["court_level"], jurisdiction=h["jurisdiction"],
                   jurisdiction_basis="header", court_basis=h["basis"])
    if out["jurisdiction"] in (None, "other"):
        v = vote_jurisdiction(prof["state_votes"], prof["fed_votes"])
        if v:
            out["jurisdiction"], out["jurisdiction_basis"] = v, "citations"
    year, ybasis = infer_year(text, prof["edition_min_year"])
    out.update(year=year, year_basis=ybasis, **{k: v for k, v in prof.items() if k != "state_votes"})
    out["top_state_vote"] = max(prof["state_votes"].items(), key=lambda kv: kv[1])[0] if prof["state_votes"] else None
    return out


# ============================================================ residual noise (A2)
_STAR_PAGE = re.compile(r"(?<![\w*])\*{1,2}\d{1,4}\b(?!\s*(?:U\.S\.|F\.))")
_BRACKET_PAGE = re.compile(r"\[\*{0,2}\d{1,4}\]|\[Page \d+\]|\[p\. ?\d+\]", re.I)
_FN_MARKER = re.compile(r"\[(?:fn|FN|n\.? ?)?\d{1,3}\]|\bFN\d{1,3}\b|(?<=[a-z.,;:”\"')])(?:\^|<sup>)?\d{1,2}(?=\s+[A-Z][a-z])")
_FN_LINE = re.compile(r"^\s*(?:\[\d{1,3}\]|FN\d{1,3}\.?|\d{1,3}\s{1,3}|\d{1,3}\.\s(?=[A-Z]))\s*[A-Z\"“(][^\n]{30,}$", re.M)
_CAPTION = re.compile(r"^\s*(?:No\.|Nos\.|Docket|Case No|Cause No|Appeal No|Trial No|Filed|FILED|Decided|DECIDED|"
                      r"Argued|ARGUED|Submitted|SUBMITTED|Opinion [Ff]iled|Rehearing|Attorneys? for|Counsel for|"
                      r"COUNSEL|ATTORNEYS?|For (?:the )?(?:Appellant|Appellee|Petitioner|Respondent|Plaintiff|"
                      r"Defendant)|for (?:appellant|appellee|petitioner|respondent|plaintiff|defendant)|"
                      r"Appeal from|APPEAL FROM|On Appeal|Before:?\s|BEFORE|Hon\.|HONORABLE|Judge:|Present:|"
                      r"[A-Z][A-Za-z.'\- ]{2,40},\s+(?:Esq\.|for )|Page \d+ of \d+|Case:\s|Document:|Date Filed)",
                      re.M)
_HTML = re.compile(r"</?[a-zA-Z][a-zA-Z0-9]{0,10}(?:\s[^<>]{0,80})?/?>|&(?:[a-z]{2,6}|#\d{2,5});")
_BOILER = re.compile(r"NOT (?:DESIGNATED |RECOMMENDED )?FOR (?:FULL[- ]TEXT )?PUBLICATION|NONPRECEDENTIAL|"
                     r"NON-PRECEDENTIAL|UNPUBLISHED (?:OPINION|DISPOSITION)|not (?:be )?(?:cited|citable)|"
                     r"subject to (?:formal )?revision|official reporter|[Aa]dvance [Ss]heets?|Online Library|"
                     r"Westlaw|LEXIS|withdrawn from publication|NOTICE: |pursuant to (?:Local |Circuit |Fed\. )?R(?:ule)?\.? ?"
                     r"(?:32\.1|36|47\.5)|This (?:opinion|order) is not (?:binding|precedential)", re.I)
_WORD = re.compile(r"[A-Za-z][A-Za-z']*")
_LOWER_WORD = re.compile(r"(?<![A-Za-z'\-])[a-z]{3,}(?![A-Za-z'\-])")
_BROKEN_HYPHEN = re.compile(r"\b[a-z]{2,}- [a-z]{2,}\b|\b[a-z]{2,}-\n[a-z]{2,}\b")
_L1 = re.compile(r"\b(?=[a-zA-Z]*1[a-zA-Z])[a-zA-Z]+1[a-zA-Z]*\b|\b[a-zA-Z]{2,}1\b|\b[lI]\d{2,}\b")
_ODD_OK = set("“”‘’—–§¶…•·°½¼¾×′″¢£€©®™«»")
FUNCTION_WORDS = frozenset("the of and to in a is that for it as was with be by on not this are or at from "
                           "his he which an have has had but were their they its been there who would court".split())


@lru_cache(maxsize=1)
def lexicon() -> frozenset:
    """English word list (wordfreq 'large', top 400k) for the OCR non-dictionary rate."""
    import wordfreq
    return frozenset(wordfreq.top_n_list("en", 400_000, wordlist="large"))


def _per_1k(n: int, words: int) -> float:
    return 1000.0 * n / max(words, 1)


def repeated_line_share(text: str, min_len: int = 20) -> float:
    lines = [ln.strip() for ln in text.split("\n")]
    long_ = [ln for ln in lines if len(ln) >= min_len]
    if not long_:
        return 0.0
    c = Counter(long_)
    rep = sum(len(ln) * (k - 1) for ln, k in c.items() if k > 1)
    return rep / max(sum(map(len, long_)), 1)


def ocr_signals(text: str, lex: frozenset | None = None) -> dict:
    """Non-dictionary share of lower-case words (names are excluded by case), broken
    hyphenation, l/1 confusions and rn/m confusions per 1k words."""
    lex = lexicon() if lex is None else lex
    words = _LOWER_WORD.findall(text)
    unknown = [w for w in words if w not in lex]
    rn = sum(1 for w in unknown if "rn" in w and w.replace("rn", "m") in lex)
    n_words = len(_WORD.findall(text))
    return {"nondict_rate": len(unknown) / max(len(words), 1),
            "broken_hyphen_per_1k": _per_1k(len(_BROKEN_HYPHEN.findall(text)), n_words),
            "l1_per_1k": _per_1k(len(_L1.findall(text)), n_words),
            "rn_m_per_1k": _per_1k(rn, n_words)}


def odd_unicode_share(text: str) -> float:
    """Share of characters outside ASCII, Latin letters with diacritics and common legal typography."""
    odd = 0
    for ch in text:
        o = ord(ch)
        if o < 128 or ch in _ODD_OK or (0xC0 <= o < 0x250 and ch.isalpha()) or ch in "    ":
            continue
        odd += 1
    return odd / max(len(text), 1)


def number_heavy_share(text: str) -> float:
    """Share of characters in lines (>= 10 non-space chars) that are >= 30% digits, or table-like."""
    tot = bad = 0
    for ln in text.split("\n"):
        s = ln.replace(" ", "")
        if len(s) < 10:
            continue
        tot += len(ln)
        digits = sum(ch.isdigit() for ch in s)
        if digits / len(s) >= 0.3 or ln.count("|") >= 2 or "\t" in ln or re.search(r"\S {3,}\S.* {3,}\S", ln):
            bad += len(ln)
    return bad / max(tot, 1)


def function_word_share(text: str) -> float:
    w = [x.lower() for x in _WORD.findall(text[:20000])]
    return sum(x in FUNCTION_WORDS for x in w) / max(len(w), 1)


def noise_features(text: str, lex: frozenset | None = None) -> dict:
    words = len(_WORD.findall(text))
    lines = text.split("\n")
    cap_chars = sum(len(ln) for ln in lines if _CAPTION.match(ln))
    fn_chars = sum(len(m.group(0)) for m in _FN_LINE.finditer(text))
    f = {"words": words,
         "star_paging_per_1k": _per_1k(len(_STAR_PAGE.findall(text)) + len(_BRACKET_PAGE.findall(text)), words),
         "footnote_markers_per_1k": _per_1k(len(_FN_MARKER.findall(text)), words),
         "footnote_block_share": fn_chars / max(len(text), 1),
         "caption_share": cap_chars / max(len(text), 1),
         "repeated_line_share": repeated_line_share(text),
         **ocr_signals(text, lex),
         "odd_unicode_share": odd_unicode_share(text),
         "number_heavy_share": number_heavy_share(text),
         "html_per_1k": _per_1k(len(_HTML.findall(text)), words),
         "function_word_share": function_word_share(text),
         "boilerplate_hits": len(_BOILER.findall(text[:5000]))}
    return f


# Each signal scaled to [0, 1] at the level where it starts to hurt a reader; weights sum to 1.
NOISE_WEIGHTS = {"nondict_rate": (0.25, 0.08), "repeated_line_share": (0.12, 0.25), "caption_share": (0.12, 0.25),
                 "star_paging_per_1k": (0.10, 10.0), "number_heavy_share": (0.10, 0.30),
                 "odd_unicode_share": (0.08, 0.005), "html_per_1k": (0.05, 3.0), "l1_per_1k": (0.05, 3.0),
                 "rn_m_per_1k": (0.03, 1.0), "broken_hyphen_per_1k": (0.05, 3.0),
                 "footnote_markers_per_1k": (0.05, 20.0)}


def noise_score(f: dict) -> float:
    """0 = clean, 1 = every signal at or above its 'bad' level."""
    s = sum(w * min(1.0, f[k] / cap) for k, (w, cap) in NOISE_WEIGHTS.items())
    if f["function_word_share"] < 0.15:     # likely not English prose (tables, lists, other language)
        s += 0.1
    return round(min(1.0, s), 4)


# ============================================================ content signals (A3)
_QUOTE = re.compile(r"“[^“”]{40,}?”|\"[^\"\n]{40,}?\"")
_STATUTE_MARK = re.compile(r"§|U\.\s?S\.\s?C\.|\bC\.F\.R\.|\b(?:Penal|Criminal|Family|Fam\.|Civ\.|Crim\.|Pen\.|"
                           r"Domestic Relations|Dom\. Rel\.|Revised|Rev\.|Comp\.|Gen\.|Ann\.)\s*(?:Code|Law|Stat|L\.)|"
                           r"\bCode\b(?: Ann\.)?|\bStat(?:utes?|s?\.)|\bRule \d+|\bR\. ?(?:Evid|Crim|Civ|App)\.? ?P?\.?|"
                           r"\bRCW\b|\bILCS\b|\bMCL\b|\bO\.C\.G\.A\.|\bG\.\s?L\.|\bN\.J\.S\.A\.|\bK\.S\.A\.|"
                           r"\bOCGA\b|\bstatute\b|\bsubsection\b|\bsubdivision\b|\bArticle \d+|\b[Ss]ec(?:tion|\.) ?\d")
REASONING = re.compile(r"\b(?:hold|holds|held|holding|because|therefore|thus|accordingly|consequently|"
                       r"we conclude|conclude[sd]?|we agree|we disagree|we reject|we find|it follows|reason(?:ed|ing)|"
                       r"rationale|standard of review|abuse of discretion|de novo|burden of proof|elements? of|"
                       r"the (?:trial )?court (?:found|erred|concluded)|sufficient evidence|in light of|"
                       r"we are persuaded|we decline|we must|is required to|requires that|must show|test (?:for|is))\b",
                       re.I)
PROCEDURAL = re.compile(r"\b(?:motion|petition|application)\b[^.]{0,80}\b(?:granted|denied)\b|\bappeal dismissed\b|"
                        r"\bit is so ordered\b|\b(?:judgment|order) affirmed\.?\s*$|\bpetition for review denied\b|"
                        r"\bper curiam[.:]?\s+affirmed\b|\bwrit denied\b", re.I | re.M)


def quote_share(text: str) -> float:
    """Share of characters inside quoted spans of >= 40 chars (block quotes lose their
    indentation in cleaning, so quote marks are the only reliable cue)."""
    return sum(len(m.group(0)) for m in _QUOTE.finditer(text)) / max(len(text), 1)


def statute_quote_chars(text: str, window: int = 250) -> int:
    """Characters of quoted spans (>= 40 chars) with a statute/rule cue within ``window``
    chars before or after, or inside the quote itself."""
    n = 0
    for m in _QUOTE.finditer(text):
        ctx = text[max(0, m.start() - window): m.end() + window]
        if _STATUTE_MARK.search(ctx):
            n += len(m.group(0))
    return n


def content_features(text: str, cite_counts: dict | None = None) -> dict:
    words = max(len(_WORD.findall(text)), 1)
    if cite_counts is None:
        p = citation_profile(text)
        cite_counts = {k: p[k] for k in ("case_cites", "law_cites", "short_cites")}
    cites = cite_counts["case_cites"] + cite_counts["law_cites"] + cite_counts["short_cites"]
    return {"quote_share": quote_share(text),
            "statute_quote_share": statute_quote_chars(text) / max(len(text), 1),
            "citations_per_1k": _per_1k(cites, words),
            "reasoning_per_1k": _per_1k(len(REASONING.findall(text)), words),
            "procedural_hits": len(PROCEDURAL.findall(text)),
            "words_full": words}


def substance_score(c: dict) -> float:
    """Crude 0-5 score: reasoning language (max 2), citations (max 1.5), length (max 1.5),
    minus 1.5 for short procedural text (under 400 words with a procedural disposition)."""
    s = 2.0 * min(1.0, c["reasoning_per_1k"] / 8.0) + 1.5 * min(1.0, c["citations_per_1k"] / 10.0) \
        + 1.5 * min(1.0, c["words_full"] / 1500.0)
    if c["words_full"] < 400 and c["procedural_hits"]:
        s -= 1.5
    return round(max(0.0, s), 3)


# ============================================================ review excerpts
def review_excerpt(text: str, head: int = 3000, middle: int = 1500) -> str:
    """The first ``head`` chars plus a ``middle``-char excerpt from the middle (A4 reading rule)."""
    if len(text) <= head + middle:
        return text
    mid = len(text) // 2
    return text[:head] + "\n[... middle ...]\n" + text[mid - middle // 2: mid + middle // 2]
