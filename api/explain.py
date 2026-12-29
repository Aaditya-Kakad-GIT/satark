import re

DISCLAIMER = "Satark can miss scams. If money or an OTP is involved, call 1930."

# one card per scam type: warning words, why it matters, what to do
CARDS = {
    "kyc_bank_update": {
        "words": ["kyc", "blocked", "suspended", "pan", "verify", "केवाईसी", "ब्लॉक", "बंद"],
        "why": "Banks do not ask you to fix KYC through a random message.",
        "step": "Check your account only in your bank's official app or at a branch.",
    },
    "courier_customs": {
        "words": ["parcel", "courier", "customs", "delivery", "address", "पार्सल", "कूरियर", "कुरिअर"],
        "why": "Fake parcel messages ask for a small fee or your details.",
        "step": "Track the parcel only on the courier's official website.",
    },
    "digital_arrest": {
        "words": ["arrest", "police", "cbi", "warrant", "video call", "गिरफ्तार", "पुलिस", "पोलीस", "अटक"],
        "why": "Police do not arrest anyone over a video call or ask for money.",
        "step": "Hang up, and tell a family member before doing anything.",
    },
    "electricity_bill": {
        "words": ["electricity", "power", "disconnect", "bill", "tonight", "बिजली", "वीज"],
        "why": "Threats to cut power tonight are used to rush you.",
        "step": "Check your bill only in your electricity provider's official app or office.",
    },
    "job_task": {
        "words": ["job", "task", "part time", "earn", "telegram", "नौकरी", "नोकरी"],
        "why": "Easy money for small online tasks often ends in asking you to pay.",
        "step": "Never pay a deposit or fee to get work.",
    },
    "loan_app": {
        "words": ["loan", "instant", "approved", "emi", "app", "लोन", "कर्ज"],
        "why": "Unknown loan apps can misuse your contacts and charge heavily.",
        "step": "Do not install the app or give it access to your contacts and photos.",
    },
    "prize_lottery": {
        "words": ["won", "winner", "prize", "lottery", "claim", "लॉटरी", "इनाम", "बक्षीस"],
        "why": "You cannot win a lottery you never entered.",
        "step": "Do not pay any fee to claim a prize.",
    },
}

# things redact.py marks in the message: (pattern, reason, step)
SIGNS = [
    (r"<URL>", "It asks you to open a link.",
     "Do not open the link."),
    (r"<PHONE>", "It gives a phone number to contact.",
     "Do not call that number. Use the one on the official website."),
    (r"<UPI>", "It contains a UPI ID.",
     "Do not send money to that UPI ID."),
    (r"(?i)\botp\b|<OTP>|ओटीपी", "It mentions an OTP or code.",
     "Never share an OTP with anyone."),
    (r"(?i)₹|\brs\.?\s?\d|\binr\b|\bfee\b|\bpay\b|रुपये|रुपए", "It talks about money.",
     "Do not pay anything until you have checked with the official source."),
]


def has_word(text, word):
    if word.isascii():
        # whole word only, so "pan" is not found inside "company"
        return re.search(rf"\b{re.escape(word)}\b", text) is not None
    return word in text


def find_flags(message, scam_type):
    text = message.lower()
    if scam_type in CARDS:
        words = CARDS[scam_type]["words"]
    else:
        words = [w for card in CARDS.values() for w in card["words"]]
    return [w for w in words if has_word(text, w)]


def explain(message, scam_type, band):
    """Return (explanation, next_steps) for an already redacted message."""
    signs = [(why, step) for pattern, why, step in SIGNS if re.search(pattern, message)]
    steps = [step for _, step in signs]

    if band == "Low":
        explanation = "No known scam pattern was found. This does not mean the message is safe."
        steps.append("If you are unsure, check with the sender through official contact details.")
        return explanation, steps

    parts = []
    flags = find_flags(message, scam_type)
    if flags:
        quoted = ", ".join(f'"{w}"' for w in flags[:3])
        parts.append(f"Warning words in this message: {quoted}.")
    else:
        parts.append("The wording looks like messages seen in scams.")
    parts.extend(why for why, _ in signs)

    if scam_type in CARDS:
        parts.append(CARDS[scam_type]["why"])
        steps.append(CARDS[scam_type]["step"])
    else:
        steps.append("Check with the company through its official website or app.")

    steps.append("If you already paid or shared details, call 1930 and report at cybercrime.gov.in.")
    steps.append("Report the message on Chakshu at sancharsaathi.gov.in.")
    return " ".join(parts), steps