# Students may type Arabic-Indic (U+0660..U+0669) or Extended Arabic-Indic (U+06F0..U+06F9)
# digits, and add spaces, dashes or invisible direction marks.
_DIGIT_TRANSLATION = str.maketrans(
    "\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669"
    "\u06f0\u06f1\u06f2\u06f3\u06f4\u06f5\u06f6\u06f7\u06f8\u06f9",
    "01234567890123456789",
)
_SEPARATORS = str.maketrans("", "", " -\u00a0\u200e\u200f")


def normalize_access_code(raw: str) -> str:
    return raw.translate(_DIGIT_TRANSLATION).translate(_SEPARATORS)
