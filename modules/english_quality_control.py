"""American English quality control for narration scripts.

Stages (see config/american_english_style_guide.md):
  A. Grammar           — mechanics + lexicon patterns (+ LanguageTool if installed)
  B. Native fluency    — literal-translation patterns, repetition, duplicate sentences
  C. Spoken quality    — sentence/paragraph length, unspeakable symbols, formal words, readability
  D. Tone              — clichés, empty motivation, preachiness, exclamation density
  E. Pronunciation     — dictionary terms, abbreviations, foreign-looking names, heteronyms
  F. Final review      — 0–100 scores, suggested corrections, approval status

Honest limits: the rule engine catches common, well-defined problems. It cannot judge
meaning, subtle grammar, or emotional tone. Therefore a script is never marked
READY_FOR_HUMAN_APPROVAL until an editor review (LLM or human, see script_review.py)
has also been recorded. Nothing is ever auto-approved.
"""
from __future__ import annotations

import json
import re
import shutil
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterable

import yaml

from modules.common import CONFIG_DIR, atomic_write_text, get_logger, now_iso, save_version, settings, write_json
from modules.script_format import Script, load_script, parse_script, render_script

log = get_logger("english_qc")

CATEGORIES = ("grammar", "naturalness", "american", "spoken", "tone", "pronunciation")
CATEGORY_LABELS = {
    "grammar": "Grammar",
    "naturalness": "Naturalness (native fluency)",
    "american": "American English",
    "spoken": "Spoken fluency",
    "tone": "Tone",
    "pronunciation": "Pronunciation (100 = no risk)",
}
SEVERITY_WEIGHT = {"critical": 30.0, "major": 8.0, "minor": 3.0, "info": 0.5}
SEVERITY_ORDER = {"critical": 0, "major": 1, "minor": 2, "info": 3}

STATUS_BLOCKED = "BLOCKED"                          # critical issue present
STATUS_NEEDS_REVISION = "NEEDS_REVISION"            # a score below target or open major issues
STATUS_AWAITING_EDITOR = "AWAITING_EDITOR_REVIEW"   # rules passed; LLM/human editor pass pending
STATUS_READY = "READY_FOR_HUMAN_APPROVAL"           # all automated + editor checks passed

ABBREVIATIONS = {"mr", "mrs", "ms", "dr", "st", "jr", "sr", "vs", "prof", "mt", "no"}
DOUBLED_OK = {"that", "had", "is", "do", "very", "bye", "knock", "no", "so", "really", "far"}
STOPWORDS = set("""a an the and or but if then so of to in on at by for with from as is are was
were be been being it its it's this that these those i you he she we they me him her us them my
your his our their what which who whom whose when where why how not no do does did have has had
just very can could would should will shall may might must there here than too also into out up
down over about after before again more most some any all each every one other such only own same
both few nor because while until through during again further once don't didn't doesn't can't
won't isn't aren't wasn't weren't i'm you're we're they're i've you've we've they've i'd you'd
he'd she'd we'd they'd i'll you'll he'll she'll we'll they'll that's what's there's let's like
even still really maybe something someone people time way thing things know feel felt said""".split())

# Words starting with a vowel letter but a consonant sound, and vice versa.
A_BEFORE = ("uni", "use", "usu", "uti", "ure", "eu", "ewe", "one", "once", "ubiq", "ufo", "uk")
AN_BEFORE_PREFIX = ("hour", "honest", "honor", "honour", "heir")
LETTER_VOWEL_SOUND = set("aefhilmnorsx")  # letters whose *name* starts with a vowel sound


@dataclass
class Issue:
    category: str
    severity: str
    message: str
    excerpt: str = ""
    suggestion: str = ""
    paragraph: int | None = None
    rule: str = ""
    auto_fixed: bool = False


@dataclass
class QCReport:
    script_title: str
    script_path: str | None
    checked_at: str
    word_count: int
    estimated_duration_s: float
    scores: dict[str, float]
    pronunciation_risk: float
    target_score: float
    status: str
    status_reasons: list[str]
    coverage: list[str]
    editor_review: str
    stats: dict[str, Any]
    issues: list[Issue] = field(default_factory=list)
    auto_corrections: list[dict] = field(default_factory=list)
    pronunciation_notes: list[dict] = field(default_factory=list)

    def counts(self) -> dict[str, int]:
        c = Counter(i.severity for i in self.issues if not i.auto_fixed)
        return {s: c.get(s, 0) for s in SEVERITY_WEIGHT}

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["issue_counts"] = self.counts()
        return d


# ------------------------------------------------------------------ text helpers
WORD_RE = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)*")


def split_sentences(text: str) -> list[str]:
    """Split narration into sentences, keeping common abbreviations intact."""
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    pieces = re.split(r"(?<=[.!?])\s+|(?<=[.!?][\"”’)])\s+", text)
    out: list[str] = []
    for piece in pieces:
        if out:
            prev = out[-1]
            last_word = re.findall(r"([A-Za-z.]+)\.$", prev)
            if (last_word and last_word[0].lower().rstrip(".") in ABBREVIATIONS) or \
                    (piece[:1].islower()) or piece.startswith("[S") or re.search(r"\b(?:e\.g|i\.e)\.$", prev):
                out[-1] = f"{prev} {piece}"
                continue
        out.append(piece)
    return [s for s in out if s.strip()]


def words(text: str) -> list[str]:
    return WORD_RE.findall(text)


def syllables(word: str) -> int:
    w = word.lower().strip("'’")
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    return max(1, len(re.findall(r"[aeiouy]{1,2}", w)))


def flesch_reading_ease(text: str) -> float:
    sents = split_sentences(text)
    ws = words(text)
    if not sents or not ws:
        return 100.0
    syl = sum(syllables(w) for w in ws)
    return round(206.835 - 1.015 * (len(ws) / len(sents)) - 84.6 * (syl / len(ws)), 1)


def match_case(src: str, repl: str) -> str:
    if src.isupper() and len(src) > 1:
        return repl.upper()
    if src[:1].isupper():
        return repl[:1].upper() + repl[1:]
    return repl


def needs_an(next_word: str) -> bool | None:
    """True if 'an' is correct before next_word, False if 'a', None if unsure."""
    w = next_word.strip("\"'“”‘’(").lower()
    if not w:
        return None
    raw = next_word.strip("\"'“”‘’(")
    if raw.isupper() and len(raw) <= 5 and raw.isalpha() and (len(raw) > 1 or raw != "A"):  # letter names: "a U.S. city"
        return raw[0].lower() in LETTER_VOWEL_SOUND
    if w.startswith(AN_BEFORE_PREFIX):
        return True
    if w.startswith(("unin", "unim", "unid", "unaw", "unab", "unac", "unaf")):
        return True  # "an uninformed", "an unaware"
    if w.startswith(A_BEFORE):
        return False  # "a university", "a European", "a one-time"
    if w[0].isdigit():
        return w.startswith(("8", "11", "18")) or None
    return w[0] in "aeiou"


# ------------------------------------------------------------------ the checker
class EnglishQC:
    """Rule-based American English checker. Stateless per call; reuse freely."""

    def __init__(self, lexicon: dict | None = None, pron_dict: dict | None = None,
                 cfg: dict | None = None, content_rules: dict | None = None):
        self.lex = lexicon or yaml.safe_load((CONFIG_DIR / "english_lexicon.yaml").read_text(encoding="utf-8"))
        self.pron = pron_dict or json.loads((CONFIG_DIR / "pronunciation_dictionary.json").read_text(encoding="utf-8"))
        self.cfg = cfg or settings().get("english_qc", {})
        self.rules = content_rules or yaml.safe_load((CONFIG_DIR / "content_rules.yaml").read_text(encoding="utf-8"))
        self.target = float(self.cfg.get("target_score", 90))
        self._build()
        self._languagetool = None
        self._lt_status = "not attempted"

    # -- compile lexicon --------------------------------------------------------
    def _build(self) -> None:
        spell: dict[str, str] = {}
        for stem in self.lex.get("ise_stems", []):
            for suf in self.lex.get("ise_suffixes", []):
                spell[stem + suf] = stem + suf.replace("is", "iz", 1)
        for stem in self.lex.get("our_stems", []):
            for suf in self.lex.get("our_suffixes", []):
                spell[stem + suf] = stem + suf.replace("our", "or", 1)
        spell.update({k.lower(): v for k, v in (self.lex.get("british_spellings") or {}).items()})
        self.spellings = spell
        self.spell_re = re.compile(r"\b(" + "|".join(sorted(map(re.escape, spell), key=len, reverse=True)) + r")\b",
                                   re.IGNORECASE)
        self.pref = {k.lower(): v for k, v in (self.lex.get("american_preferences") or {}).items()}
        self.patterns = [(re.compile(p["re"], re.IGNORECASE), p) for p in self.lex.get("patterns", [])]
        self.pron_entries = {e["term"].lower(): e for e in self.pron.get("entries", [])}
        self.cap_ok = {w.lower() for w in self.lex.get("capitalized_ok", [])}

    @staticmethod
    def _phrase_re(phrases: Iterable[str]) -> re.Pattern:
        return re.compile(r"(?<![\w-])(" + "|".join(sorted((re.escape(p) for p in phrases), key=len, reverse=True))
                          + r")(?![\w-])", re.IGNORECASE)

    # -- public API ---------------------------------------------------------------
    def check_script(self, script: Script, editor_issues: list[Issue] | None = None,
                     editor_review: str = "pending", editor_scores: dict[str, float] | None = None) -> QCReport:
        issues: list[Issue] = []
        pron_notes: dict[str, dict] = {}
        risk_points = 0.0
        all_sentences: list[tuple[int, str]] = []

        for p in script.paragraphs:
            text = p.text
            sents = split_sentences(text)
            all_sentences += [(p.index, s) for s in sents]
            issues += self._grammar_mechanics(text, p.index)
            issues += self._lexicon_patterns(text, p.index)
            issues += self._american(text, p.index)
            issues += self._spoken(text, sents, p.index, p.word_count)
            issues += self._tone_phrases(text, p.index)
            issues += self._content(text, p.raw, sents, p.index)
            pi, pts = self._pronunciation(text, sents, p.index, pron_notes)
            issues += pi
            risk_points += pts

        issues += self._script_level(script, all_sentences)
        issues += self._languagetool_issues(script)
        if editor_issues:
            issues += editor_issues

        n_words = max(script.word_count, 1)
        scores = self._score(issues, n_words)
        risk = round(min(100.0, risk_points), 1)
        scores["pronunciation"] = round(100.0 - risk, 1)
        for cat, val in (editor_scores or {}).items():  # conservative: the lower of rules vs. editor
            if cat in scores:
                scores[cat] = round(min(scores[cat], val), 1)

        status, reasons = self._decide(scores, issues, editor_review)
        coverage = [
            f"Rule engine: {len(self.patterns)} grammar/fluency patterns, {len(self.spellings)} British spellings, "
            f"{len(self.pron_entries)} pronunciation entries",
            f"LanguageTool: {self._lt_status}",
            f"Editor review (LLM or human): {editor_review}",
        ]
        sent_lengths = [len(words(s)) for _, s in all_sentences] or [0]
        stats = {
            "paragraphs": len(script.paragraphs),
            "sentences": len(all_sentences),
            "avg_sentence_words": round(sum(sent_lengths) / max(len(sent_lengths), 1), 1),
            "longest_sentence_words": max(sent_lengths),
            "flesch_reading_ease": flesch_reading_ease(script.narration_text),
            "sections": script.sections,
        }
        issues.sort(key=lambda i: (SEVERITY_ORDER[i.severity], i.paragraph if i.paragraph is not None else -1))
        wpm = float(settings().get("script", {}).get("words_per_minute", 150))
        return QCReport(
            script_title=script.title,
            script_path=str(script.source_path) if script.source_path else None,
            checked_at=now_iso(), word_count=script.word_count,
            estimated_duration_s=round(script.estimated_seconds(wpm), 1),
            scores=scores, pronunciation_risk=risk, target_score=self.target,
            status=status, status_reasons=reasons, coverage=coverage, editor_review=editor_review,
            stats=stats, issues=issues, pronunciation_notes=list(pron_notes.values()),
        )

    def check_text(self, text: str, title: str = "Untitled") -> QCReport:
        return self.check_script(parse_script(f"---\ntitle: {json.dumps(title)}\n---\n{text}"))

    # -- A. grammar mechanics -----------------------------------------------------
    def _grammar_mechanics(self, text: str, pi: int) -> list[Issue]:
        out: list[Issue] = []
        for m in re.finditer(r"\b(\w+)\s+\1\b", text, re.IGNORECASE):
            if m.group(1).lower() not in DOUBLED_OK:
                out.append(Issue("grammar", "major", "Repeated word.", m.group(0), m.group(1), pi, "doubled_word"))
        for m in re.finditer(r"\b(a|an)\s+([A-Za-z0-9][\w'-]*)", text, re.IGNORECASE):
            art, nxt = m.group(1).lower(), m.group(2)
            want_an = needs_an(nxt)
            if want_an is None:
                continue
            if want_an and art == "a" or (not want_an and art == "an"):
                fix = ("an " if want_an else "a ") + nxt
                out.append(Issue("grammar", "major", "Article does not match the next sound (a/an).",
                                 m.group(0), match_case(m.group(1), fix), pi, "a_an"))
        for m in re.finditer(r"(?<![\w'’])i(?![\w'’])", text):
            out.append(Issue("grammar", "major", 'Pronoun "I" must be capitalized.', m.group(0), "I", pi, "lowercase_i"))
        for m in re.finditer(r"\s+([,.;:!?])(?!\.)", text):
            out.append(Issue("grammar", "minor", "Space before punctuation.", m.group(0), m.group(1), pi, "space_before_punct"))
        for m in re.finditer(r"([,;:!?])([A-Za-z])", text):
            out.append(Issue("grammar", "minor", "Missing space after punctuation.", m.group(0),
                             f"{m.group(1)} {m.group(2)}", pi, "space_after_punct"))
        for m in re.finditer(r"[!?]{2,}|,,|\.{4,}", text):
            out.append(Issue("grammar", "minor", "Repeated punctuation.", m.group(0), "", pi, "repeated_punct"))
        for s in split_sentences(text):
            first = s.lstrip("\"'“‘(—– ")
            if first[:1].islower():
                out.append(Issue("grammar", "minor", "Sentence should start with a capital letter.", s[:40], "", pi, "sentence_case"))
        if text.count('"') % 2 or text.count("“") != text.count("”") or text.count("(") != text.count(")"):
            out.append(Issue("grammar", "major", "Unbalanced quotation marks or parentheses.", text[:60], "", pi, "unbalanced"))
        if text and text[-1] not in ".!?\"”’…—":
            out.append(Issue("grammar", "minor", "Paragraph does not end with punctuation.", text[-40:], "", pi, "terminal_punct"))
        return out

    def _lexicon_patterns(self, text: str, pi: int) -> list[Issue]:
        out = []
        for rx, p in self.patterns:
            for m in rx.finditer(text):
                sugg = m.expand(p["fix"]) if "\\" in p["fix"] else p["fix"]
                out.append(Issue(p["cat"], p["sev"], p["why"], m.group(0), sugg, pi, "pattern:" + rx.pattern[:40]))
        return out

    # -- American English ---------------------------------------------------------
    def _american(self, text: str, pi: int) -> list[Issue]:
        out = []
        for m in self.spell_re.finditer(text):
            us = match_case(m.group(0), self.spellings[m.group(0).lower()])
            out.append(Issue("american", "major", "British spelling.", m.group(0), us, pi, "british_spelling"))
        for w, us in self.pref.items():
            for m in re.finditer(rf"\b{re.escape(w)}\b", text, re.IGNORECASE):
                out.append(Issue("american", "info", "American English usually prefers the shorter form.",
                                 m.group(0), match_case(m.group(0), us), pi, "us_preference"))
        vocab = self.lex.get("british_vocabulary") or {}
        if vocab:
            for m in self._phrase_re(vocab).finditer(text):
                out.append(Issue("american", "minor", "British vocabulary.", m.group(0),
                                 vocab[m.group(0).lower()], pi, "british_vocab"))
        return out

    # -- C. spoken quality --------------------------------------------------------
    def _spoken(self, text: str, sents: list[str], pi: int, n_words: int) -> list[Issue]:
        out = []
        warn = int(self.cfg.get("max_sentence_words_warn", 24))
        err = int(self.cfg.get("max_sentence_words_error", 32))
        for s in sents:
            n = len(words(s))
            if n > err:
                out.append(Issue("spoken", "major", f"Sentence is {n} words — too long to follow by ear (> {err}).",
                                 s[:80] + "…", "Split into two or three sentences.", pi, "sentence_length"))
            elif n > warn:
                out.append(Issue("spoken", "minor", f"Sentence is {n} words (> {warn}). Consider splitting.",
                                 s[:80] + "…", "", pi, "sentence_length"))
            if s.count(",") >= 5:
                out.append(Issue("spoken", "minor", "Many commas — the listener may lose the thread.", s[:80] + "…",
                                 "Simplify or split.", pi, "comma_density"))
        if n_words > int(self.cfg.get("max_paragraph_words", 110)):
            out.append(Issue("spoken", "minor", f"Paragraph is {n_words} words; keep segments under "
                             f"{self.cfg.get('max_paragraph_words', 110)} so they can be regenerated individually.",
                             text[:60] + "…", "Split the paragraph.", pi, "paragraph_length"))
        symbol_rules = [
            (r";", "major", "Semicolons can't be heard. Use a period or a dash.", "."),
            (r"\([^)]*\)", "major", "Parentheses can't be spoken. Rewrite as part of the sentence.", ""),
            (r"\[[^\]]*\]", "major", "Bracketed text would be read aloud.", ""),
            (r"(?<=\w)/(?=\w)", "minor", "Slashes are ambiguous when spoken (and/or?).", "and / or"),
            (r"%", "minor", "Spell out 'percent'.", "percent"),
            (r"&", "minor", "Spell out 'and'.", "and"),
            (r"[#@*_~^|<>{}]", "minor", "Symbol may be read aloud or skipped.", ""),
            (r"\b(?:e\.g\.|i\.e\.|etc\.|vs\.|approx\.)", "major", "Abbreviation sounds awkward in narration.",
             "for example / that is / and so on / versus"),
        ]
        for rx, sev, msg, sugg in symbol_rules:
            for m in re.finditer(rx, text, re.IGNORECASE):
                out.append(Issue("spoken", sev, msg, m.group(0), sugg, pi, "symbol"))
        for m in re.finditer(r"\b\d[\d,.]*\b", text):
            tok = m.group(0)
            if re.fullmatch(r"(1[5-9]|20)\d\d", tok):  # a year reads naturally
                continue
            out.append(Issue("spoken", "minor", "Numeral — consider writing it as the narrator should say it.",
                             tok, "e.g. 'about thirty'", pi, "numeral"))
        formal = self.lex.get("formal_words") or {}
        if formal:
            for m in self._phrase_re(formal).finditer(text):
                out.append(Issue("spoken", "minor", "Formal/written word; sounds stiff when spoken.",
                                 m.group(0), formal[m.group(0).lower()], pi, "formal_word"))
        return out

    # -- D. tone ------------------------------------------------------------------
    def _tone_phrases(self, text: str, pi: int) -> list[Issue]:
        out = []
        for key, sev, msg in (("cliches_major", "major", "Cliché / empty motivational phrase (banned by style guide)."),
                              ("cliches_minor", "minor", "Overused or AI-sounding phrase.")):
            phrases = self.lex.get(key) or []
            if phrases:
                for m in self._phrase_re(phrases).finditer(text):
                    out.append(Issue("tone", sev, msg, m.group(0), "Show it through a specific moment instead.", pi, key))
        return out

    # -- content / editorial ------------------------------------------------------
    def _content(self, text: str, raw: str, sents: list[str], pi: int) -> list[Issue]:
        out = []
        markers = self.rules.get("claim_markers") or []
        raw_sents = split_sentences(re.sub(r"\s+", " ", raw))
        if markers:
            rx = self._phrase_re(markers)
            for s in raw_sents:
                m = rx.search(s)
                if m:
                    if re.search(r"\[S\d+", s):
                        continue
                    out.append(Issue("tone", "critical",
                                     "Research claim without a source tag. Add [S#] linked to the research report, "
                                     "qualify it, or remove it.", s[:90], "", pi, "unsourced_claim"))
        terms = self.rules.get("sensitive_clinical_terms") or []
        if terms:
            for m in self._phrase_re(terms).finditer(text):
                out.append(Issue("tone", "minor", "Clinical term — use precisely, never as a label or diagnosis.",
                                 m.group(0), "", pi, "clinical_term"))
        care = self.rules.get("care_topics") or []
        if care:
            for m in self._phrase_re(care).finditer(text):
                out.append(Issue("tone", "info", "Sensitive topic — add a care/resources line to the description.",
                                 m.group(0), "", pi, "care_topic"))
        return out

    # -- E. pronunciation ---------------------------------------------------------
    def _pronunciation(self, text: str, sents: list[str], pi: int, notes: dict) -> tuple[list[Issue], float]:
        out: list[Issue] = []
        pts = 0.0
        low = text.lower()
        for term, e in self.pron_entries.items():
            if re.search(rf"(?<![\w-]){re.escape(term)}(?![\w-])", low):
                if term not in notes:
                    alias_used = bool(e.get("apply_alias")) and bool(e.get("alias"))
                    notes[term] = {"term": e["term"], "alias": e.get("alias"), "ipa": e.get("ipa"),
                                   "alias_applied_for_tts": alias_used, "notes": e.get("notes", "")}
                    pts += 1.0 if alias_used else 2.0
                    out.append(Issue("pronunciation", "info",
                                     "Known term — " + ("TTS alias will be applied." if alias_used
                                                        else "listen to confirm the TTS says it correctly."),
                                     e["term"], e.get("alias", ""), pi, "dictionary_term"))
        # Unknown acronyms
        for m in re.finditer(r"\b[A-Z]{2,6}s?\b", text):
            tok = m.group(0).rstrip("s") if m.group(0).endswith("s") and m.group(0)[:-1].isupper() else m.group(0)
            if tok.lower() in self.pron_entries or tok.lower() in self.cap_ok or tok == "I":
                continue
            key = f"acr:{tok}"
            if key not in notes:
                notes[key] = {"term": tok, "alias": None, "ipa": None, "alias_applied_for_tts": False,
                              "notes": "Unknown abbreviation — add to pronunciation_dictionary.json"}
                pts += 10
                out.append(Issue("pronunciation", "minor", "Abbreviation not in the pronunciation dictionary.",
                                 tok, "Spell out, or add an alias such as 'C. B. T.'", pi, "unknown_acronym"))
        # Capitalized words mid-sentence that look non-English
        for s in sents:
            toks = words(s)
            for t in toks[1:]:
                if not t[:1].isupper() or t.isupper() or t.lower() in self.cap_ok or t.lower() in self.pron_entries:
                    continue
                if re.search(r"(cz|sz|zs|cs|tz|ij|kh|zh|dj|ae|oe|aa|q[^u]|[^aeiouy\W]{4,}|^x|ph[^aeiouy])", t.lower()) or \
                        re.search(r"[^\x00-\x7F]", t):
                    key = f"name:{t}"
                    if key not in notes:
                        notes[key] = {"term": t, "alias": None, "ipa": None, "alias_applied_for_tts": False,
                                      "notes": "Possible difficult name — verify and add to dictionary"}
                        pts += 12
                        out.append(Issue("pronunciation", "minor", "Name may be mispronounced by TTS.", t,
                                         "Add to pronunciation_dictionary.json with an alias.", pi, "difficult_name"))
        # Heteronyms (once per distinct word per script)
        het = set(self.lex.get("heteronyms") or [])
        for t in words(text):
            tl = t.lower()
            if tl in het:
                key = f"het:{tl}"
                if key not in notes:
                    notes[key] = {"term": tl, "alias": None, "ipa": None, "alias_applied_for_tts": False,
                                  "notes": "Heteronym — listen to confirm the intended pronunciation"}
                    pts += 1  # common words; context usually resolves them (info-level)
                    out.append(Issue("pronunciation", "info", "Heteronym: two pronunciations exist.", t,
                                     "Listen for this word in the narration.", pi, "heteronym"))
        for m in re.finditer(r"\d[\d,.]*|[%&/]", text):  # per number/symbol, not per digit
            pts += 0.5 if re.fullmatch(r"(1[5-9]|20)\d\d", m.group(0)) else 1.5  # years read naturally
        return out, pts

    # -- script-level checks ------------------------------------------------------
    def _script_level(self, script: Script, sents: list[tuple[int, str]]) -> list[Issue]:
        out: list[Issue] = []
        # Duplicate sentences
        seen: dict[str, int] = {}
        for pi, s in sents:
            key = re.sub(r"\W+", " ", s.lower()).strip()
            if len(key.split()) >= 5:
                if key in seen:
                    out.append(Issue("naturalness", "major", "Sentence repeated verbatim.", s[:80], "", pi, "duplicate_sentence"))
                seen[key] = pi
        # Three consecutive sentences starting with the same word
        for i in range(2, len(sents)):
            firsts = [words(sents[j][1])[:1] for j in (i - 2, i - 1, i)]
            if all(firsts) and len({f[0].lower() for f in firsts}) == 1 and firsts[0][0].lower() not in {"and", "but"}:
                out.append(Issue("naturalness", "minor", f"Three sentences in a row start with '{firsts[0][0]}'.",
                                 sents[i][1][:60], "Vary the openings (unless it's deliberate repetition).",
                                 sents[i][0], "repeated_opener"))
        # Same content word repeated 3+ times within ~60 words
        toks: list[tuple[int, str]] = [(pi, w.lower()) for pi, s in sents for w in words(s)]
        flagged: set[str] = set()
        for i, (pi, w) in enumerate(toks):
            if w in STOPWORDS or len(w) < 5 or w in flagged:
                continue
            window = [t for _, t in toks[i:i + 60]]
            if window.count(w) >= 3:
                flagged.add(w)
                out.append(Issue("naturalness", "minor", f"'{w}' is used {window.count(w)} times in a short span.",
                                 w, "Use a synonym or restructure.", pi, "word_repetition"))
        # Density checks
        text = script.narration_text
        n = max(len(words(text)), 1)
        scale = n / 500.0
        excl = text.count("!")
        if excl > max(2, 2 * scale):
            out.append(Issue("tone", "minor", f"{excl} exclamation marks — risks sounding dramatic.", "!",
                             "Let the words carry the emotion.", None, "exclamation_density"))
        preachy = self.lex.get("preachy_markers") or []
        if preachy:
            hits = self._phrase_re(preachy).findall(text)
            if len(hits) > max(3, 3 * scale):
                out.append(Issue("tone", "minor", f"{len(hits)} directive phrases ('you should/must/need to') — "
                                 "risks sounding preachy.", ", ".join(sorted(set(h.lower() for h in hits))),
                                 "Invite instead of instruct.", None, "preachy"))
        absolutes = self.lex.get("absolutes") or []
        if absolutes:
            hits = self._phrase_re(absolutes).findall(text)
            if len(hits) > max(4, 4 * scale):
                out.append(Issue("tone", "minor", f"{len(hits)} absolutes (always/never/everyone).",
                                 ", ".join(sorted(set(h.lower() for h in hits))), "Prefer 'often', 'many of us'.",
                                 None, "absolutes"))
        passive = re.findall(r"\b(?:am|is|are|was|were|be|been|being)\s+(?:\w+ed|known|seen|given|taken|made|told|"
                             r"shown|done|left|held|kept|found|built|caught|brought|written|forgotten|hidden|broken|chosen)\b",
                             text, re.IGNORECASE)
        if sents and len(passive) / len(sents) > 0.2:
            out.append(Issue("spoken", "minor", f"Passive voice in about {len(passive)} of {len(sents)} sentences.",
                             "", "Prefer active verbs: who did what.", None, "passive_voice"))
        fre = flesch_reading_ease(text)
        if fre < 60:
            out.append(Issue("spoken", "minor" if fre >= 45 else "major",
                             f"Reading ease is {fre} (target ≥ 60 for narration).", "",
                             "Shorter sentences and plainer words.", None, "readability"))
        # Structure
        expected = (self.rules.get("short_structure") if script.format == "short"
                    else self.rules.get("long_form_structure")) or []
        missing = [s for s in expected if s not in script.sections]
        if missing and script.format in ("long", "short") and len(script.paragraphs) > 3:
            out.append(Issue("tone", "minor", f"Script is missing structure sections: {', '.join(missing)}.", "",
                             "See config/templates.", None, "structure"))
        if script.paragraphs:
            opener = script.paragraphs[0].text.lower()
            if re.match(r"^(hi|hello|hey|welcome|today|in this video|have you ever wondered)", opener):
                out.append(Issue("tone", "major", "Opens with a generic introduction instead of a human moment.",
                                 script.paragraphs[0].text[:60], "Start inside a specific moment.", 0, "generic_opening"))
        return out

    # -- optional LanguageTool ----------------------------------------------------
    def _languagetool_issues(self, script: Script) -> list[Issue]:
        mode = str(self.cfg.get("use_languagetool", "auto")).lower()
        if mode in ("false", "no", "off"):
            self._lt_status = "disabled in settings"
            return []
        try:
            if self._languagetool is None:
                import language_tool_python  # type: ignore
                self._languagetool = language_tool_python.LanguageTool("en-US")
        except Exception as exc:  # not installed / cannot download / no Java
            self._lt_status = f"unavailable ({type(exc).__name__}) — grammar coverage is rule-based only"
            return []
        out: list[Issue] = []
        for p in script.paragraphs:
            for m in self._languagetool.check(p.text):
                cat = getattr(m, "category", "") or ""
                if cat in ("TYPOS",) and m.matchedText and m.matchedText.lower() in self.pron_entries:
                    continue
                sev = "major" if cat in ("GRAMMAR", "TYPOS", "CONFUSED_WORDS") else "minor"
                out.append(Issue("grammar" if sev == "major" else "naturalness", sev, m.message,
                                 m.matchedText or "", ", ".join(m.replacements[:3]), p.index,
                                 "languagetool:" + (m.ruleId or "")))
        self._lt_status = "ran (en-US)"
        return out

    # -- F. scoring & status ------------------------------------------------------
    def _score(self, issues: list[Issue], n_words: int) -> dict[str, float]:
        factor = min(1.0, max(0.35, 500.0 / n_words))
        scores = {}
        for cat in CATEGORIES:
            if cat == "pronunciation":
                continue
            pen = 0.0
            for i in issues:
                if i.category != cat or i.auto_fixed:
                    continue
                w = SEVERITY_WEIGHT[i.severity]
                pen += w if i.severity == "critical" else w * factor
            scores[cat] = round(max(0.0, 100.0 - pen), 1)
        return scores

    def _decide(self, scores: dict[str, float], issues: list[Issue], editor_review: str) -> tuple[str, list[str]]:
        open_issues = [i for i in issues if not i.auto_fixed]
        crit = [i for i in open_issues if i.severity == "critical"]
        reasons = []
        if crit:
            reasons.append(f"{len(crit)} critical issue(s) must be fixed.")
            return STATUS_BLOCKED, reasons
        low = [CATEGORY_LABELS[c] + f" {s}" for c, s in scores.items() if s < self.target]
        majors = [i for i in open_issues if i.severity == "major"]
        if low:
            reasons.append("Below target (" + str(int(self.target)) + "): " + "; ".join(low))
        if majors:
            reasons.append(f"{len(majors)} major issue(s) open.")
        if low or majors:
            return STATUS_NEEDS_REVISION, reasons
        if editor_review != "complete":
            reasons.append("Automated checks passed. An editor review (LLM via script_review.py, or a human) is "
                           "still required before human approval.")
            return STATUS_AWAITING_EDITOR, reasons
        reasons.append("All automated and editor checks passed. Waiting for explicit human approval.")
        return STATUS_READY, reasons

    # -- safe auto-corrections ----------------------------------------------------
    def autocorrect(self, script: Script) -> tuple[Script, list[dict]]:
        """Apply only meaning-preserving mechanical fixes. Returns (new_script, changes)."""
        changes: list[dict] = []
        new = parse_script(render_script(script))
        new.source_path = script.source_path
        for p in new.paragraphs:
            before = p.raw

            def spell(m: re.Match) -> str:
                us = match_case(m.group(0), self.spellings[m.group(0).lower()])
                changes.append({"paragraph": p.index, "rule": "british_spelling", "before": m.group(0), "after": us})
                return us

            t = self.spell_re.sub(spell, p.raw)

            def dedupe(m: re.Match) -> str:
                if m.group(1).lower() in DOUBLED_OK:
                    return m.group(0)
                changes.append({"paragraph": p.index, "rule": "doubled_word", "before": m.group(0), "after": m.group(1)})
                return m.group(1)

            t = re.sub(r"\b(\w+)\s+\1\b", dedupe, t, flags=re.IGNORECASE)
            for rx, repl, rule in ((r"(?<![\w'’\[])i(?![\w'’\]])", "I", "lowercase_i"),
                                   (r"\balot\b", "a lot", "alot"),
                                   (r"[ \t]+([,.;:!?])(?!\.)", r"\1", "space_before_punct"),
                                   (r"[ \t]{2,}", " ", "double_space")):
                def sub(m: re.Match, repl=repl, rule=rule) -> str:
                    out = m.expand(repl)
                    changes.append({"paragraph": p.index, "rule": rule, "before": m.group(0), "after": out})
                    return out
                t = re.sub(rx, sub, t)
            p.raw = t
            if t != before:
                log.info("autocorrect paragraph %s", p.index)
        return new, changes


# ------------------------------------------------------------------ report output
def report_markdown(r: QCReport) -> str:
    target = r.target_score
    lines = [f"# English Quality Report — {r.script_title}", "",
             f"- **Status:** `{r.status}`"]
    lines += [f"  - {x}" for x in r.status_reasons]
    lines += [f"- Checked: {r.checked_at}",
              f"- Words: {r.word_count} · Estimated narration: {r.estimated_duration_s/60:.1f} min",
              f"- Editor review: {r.editor_review}", "",
              "## Scores (0–100, target ≥ %d)" % target, "", "| Category | Score | Result |", "|---|---|---|"]
    for cat in CATEGORIES:
        s = r.scores.get(cat, 0)
        lines.append(f"| {CATEGORY_LABELS[cat]} | {s} | {'PASS' if s >= target else 'BELOW TARGET'} |")
    lines += ["", f"**Pronunciation risk score:** {r.pronunciation_risk} / 100 (lower is better)", "",
              "## Statistics", ""]
    lines += [f"- {k.replace('_', ' ').capitalize()}: {v}" for k, v in r.stats.items()]
    lines += ["", "## Coverage (what was actually checked)", ""] + [f"- {c}" for c in r.coverage]
    open_issues = [i for i in r.issues if not i.auto_fixed]
    c = r.counts()
    lines += ["", f"## Issues — {c['critical']} critical · {c['major']} major · {c['minor']} minor · {c['info']} info", ""]
    if not open_issues:
        lines.append("_No open issues._")
    for sev in ("critical", "major", "minor", "info"):
        group = [i for i in open_issues if i.severity == sev]
        if not group:
            continue
        lines += [f"### {sev.capitalize()}", ""]
        for i in group:
            loc = f"¶{i.paragraph + 1}" if i.paragraph is not None else "script"
            sug = f" → _{i.suggestion}_" if i.suggestion else ""
            exc = f" “{i.excerpt}”" if i.excerpt else ""
            lines.append(f"- [{loc}] **{CATEGORY_LABELS[i.category].split(' (')[0]}** — {i.message}{exc}{sug}")
        lines.append("")
    if r.auto_corrections:
        lines += ["## Automatic corrections applied (meaning-preserving)", ""]
        lines += [f"- ¶{x['paragraph'] + 1} `{x['rule']}`: “{x['before']}” → “{x['after']}”" for x in r.auto_corrections]
        lines.append("")
    if r.pronunciation_notes:
        lines += ["## Pronunciation notes for narration", "", "| Term | TTS alias | IPA | Alias applied | Note |",
                  "|---|---|---|---|---|"]
        for n in r.pronunciation_notes:
            lines.append(f"| {n['term']} | {n.get('alias') or ''} | {n.get('ipa') or ''} | "
                         f"{'yes' if n.get('alias_applied_for_tts') else 'no'} | {n.get('notes') or ''} |")
    return "\n".join(lines).rstrip() + "\n"


def run_english_qc(script_path: Path | str, out_dir: Path | str | None = None,
                   editor_review_path: Path | str | None = None, autocorrect: bool = True,
                   editor_revisions_applied: bool = False) -> tuple[QCReport, Path | None]:
    """Run QC on a script file. Keeps the original, writes a corrected version and reports.

    Returns (report, corrected_script_path_or_None). The report describes the corrected
    version (if any corrections were made); auto-fixed items are listed separately.
    """
    from modules.script_review import load_editor_review  # local import avoids a cycle

    script_path = Path(script_path)
    out_dir = Path(out_dir) if out_dir else script_path.parent / "qc"
    out_dir.mkdir(parents=True, exist_ok=True)
    qc = EnglishQC()
    script = load_script(script_path)

    original_copy = out_dir / f"{script_path.stem}.original.md"
    if not original_copy.exists():
        shutil.copy2(script_path, original_copy)

    corrected_path = None
    changes: list[dict] = []
    if autocorrect:
        fixed, changes = qc.autocorrect(script)
        if changes:
            fixed.meta = {**fixed.meta, "derived_from": script_path.name, "corrected_by": "english_qc autocorrect"}
            corrected_path = save_version(out_dir, f"{script_path.stem}.corrected", render_script(fixed))
            script = load_script(corrected_path)

    editor_issues, editor_state, editor_scores = (load_editor_review(editor_review_path, editor_revisions_applied)
                                                  if editor_review_path else ([], "pending", {}))
    report = qc.check_script(script, editor_issues=editor_issues, editor_review=editor_state,
                             editor_scores=editor_scores)
    report.auto_corrections = changes
    write_json(out_dir / "english_qc_report.json", report.to_dict())
    atomic_write_text(out_dir / "english_qc_report.md", report_markdown(report))
    log.info("English QC %s: %s scores=%s", script_path.name, report.status, report.scores)
    return report, corrected_path
