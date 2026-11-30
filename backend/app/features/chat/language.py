"""Detect the language of a chat message, including romanised Hindi/Marathi ("Hinglish")."""
import re

SCRIPTS = [("Hindi", "\u0900", "\u097F"), ("Bengali", "\u0980", "\u09FF"), ("Punjabi", "\u0A00", "\u0A7F"),
           ("Gujarati", "\u0A80", "\u0AFF"), ("Odia", "\u0B00", "\u0B7F"), ("Tamil", "\u0B80", "\u0BFF"),
           ("Telugu", "\u0C00", "\u0C7F"), ("Kannada", "\u0C80", "\u0CFF"), ("Malayalam", "\u0D00", "\u0D7F")]
MARATHI_DEV = {"आहे", "आहेत", "काय", "माझे", "माझ्या", "तुम्ही", "करा", "होते", "नाही", "मला", "कसे", "काढा"}
HINDI_DEV = {"है", "हैं", "क्या", "मेरा", "मेरी", "आप", "करें", "था", "थी", "मुझे", "कैसे", "नहीं"}
HINGLISH = set("mujhe kaise hai hain nahi nahin kya aur mera meri mere hoga milegi karein batao chahiye tha thi "
               "aapka hum tum woh yeh isko usko lekin kyunki isliye theek abhi phir bahut thoda zyada sirf bilkul "
               "zaroor samajh pata maloom jana dena lena karna rehna milna bolna sunna dekhna ne ko se par mein "
               "kiya gaya gayi jamanat girftar pulis".split())
MARATHI_ROMAN = set("aahe aahet nahi kay kuthe kasa kashi aplya mazha majha tumcha tyacha ithe tithe mala kara".split())
EMERGENCY = re.compile(r"\b(beat(ing|en)?|torture|torturing|threat(en)?|kill me|being arrested now|lock(ed)? up|"
                       r"assault|abduct|kidnap|rape|suicide)\b|मार|धमकी|मारपीट|ताड़ना|छळ", re.I)


def detect_language(text: str) -> dict:
    """Return {"language": "Hindi", "script": "native"|"roman"}."""
    for lang, lo, hi in SCRIPTS:
        if sum(1 for c in text if lo <= c <= hi) >= 2:
            if lang == "Hindi":
                words = set(re.findall(r"[^\s,.?!।;:'\"()]+", text))
                if len(words & MARATHI_DEV) > len(words & HINDI_DEV):
                    return {"language": "Marathi", "script": "native"}
            return {"language": lang, "script": "native"}
    words = set(re.findall(r"[a-z]+", text.lower()))
    m, h = len(words & MARATHI_ROMAN), len(words & HINGLISH)
    if m >= 2 or (m >= 1 and h == 0 and len(words & {"aahe", "aahet", "kay"})):
        return {"language": "Marathi", "script": "roman"}
    if h >= 1:
        return {"language": "Hindi", "script": "roman"}
    try:
        from langdetect import DetectorFactory, detect

        DetectorFactory.seed = 0
        code = detect(text)
        names = {"hi": "Hindi", "mr": "Marathi", "ta": "Tamil", "te": "Telugu", "bn": "Bengali", "gu": "Gujarati",
                 "kn": "Kannada", "ml": "Malayalam", "pa": "Punjabi"}
        return {"language": names.get(code, "English"), "script": "native" if code in names else "roman"}
    except Exception:
        return {"language": "English", "script": "roman"}


def looks_like_emergency(text: str) -> bool:
    return bool(EMERGENCY.search(text or ""))
