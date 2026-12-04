"""Text helpers for the website, copied from Labs_1-3_and_Improvements.ipynb.

- normalize(): exactly as in Lab 1 section 2.4 (quotes and broken apostrophes).
- clean_input(): the general parts of the 2.4 cleaning (links, cut-off "http", @handles,
  empty brackets) for text pasted by a user. Dataset-specific source names (Reuters,
  Inquirer...) are not removed here because users can paste anything.
- detect_language(): exactly as in section 0 / Lab 3 L3.6 (Filipino function-word share).
Apply clean_input(text) BEFORE model.predict_proba([text]).
"""
import re

QUOTES = str.maketrans({"‘": "'", "’": "'", "‛": "'", "`": "'",
                        "“": '"', "”": '"', "„": '"'})
LINKS = r"https?://\S+|www\.\S+|\b\S+\.(?:com|org|net|gov|ph|ly|co)/\S*"
DANGLING_HTTP = r"\bhttps?\b:?"


def normalize(s):
    s = str(s).translate(QUOTES)
    s = re.sub(r"\b(\w+n) t\b", r"\1't", s)                                    # don t -> don't
    s = re.sub(r"\b(i|you|we|they) (m|re|ve|ll|d)\b", r"\1'\2", s, flags=re.I)  # they re -> they're
    s = re.sub(r"\b(\w+) s\b", r"\1's", s)                                     # Trump s -> Trump's
    return s


def strip_patterns(s, patterns, flags=re.I):
    for p in patterns:
        s = re.sub(p, " ", s, flags=flags)
    return re.sub(r"\s+", " ", s).strip()


INPUT_PATTERNS = [
    r"pic\.twitter\.com/\S+",
    LINKS,
    DANGLING_HTTP,
    r"@\w+",
    r"@",
    r"[\(\[]\s*[\)\]]",
]


def clean_input(text):
    return strip_patterns(normalize(text), INPUT_PATTERNS)


FIL_WORDS = {"ang", "ng", "sa", "na", "mga", "ay", "si", "ni", "nang", "hindi", "ito", "siya", "niya", "kay",
             "naman", "lang", "pa", "po", "rin", "din", "ko", "mo", "kami", "tayo", "sila", "nila", "kanyang",
             "ngayon", "dahil", "pero", "kung", "para", "noong", "upang", "daw", "umano", "ayon", "yung",
             "natin", "nito", "iyon", "dito", "doon", "bilang"}
_TOKEN = re.compile(r"[a-zA-Z]+")


def filipino_share(text):
    words = _TOKEN.findall(str(text).lower())
    return sum(w in FIL_WORDS for w in words) / max(len(words), 1)


def detect_language(text):
    """Under 3% = English, 3-15% = Taglish, 15%+ = Filipino (decided Nov 10)."""
    s = filipino_share(text)
    return "English" if s < 0.03 else ("Filipino" if s >= 0.15 else "Taglish")
