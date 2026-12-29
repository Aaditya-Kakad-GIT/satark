import re

# one card per scam type: warning words, and why they matter
CARDS = {
    "kyc_bank_update": (["kyc", "blocked", "suspended", "pan", "verify"],
                        "Banks do not ask you to fix KYC through a link in a message."),
    "courier_customs": (["parcel", "courier", "customs", "delivery", "address"],
                        "Fake parcel messages ask for a small fee or your details."),
    "digital_arrest": (["arrest", "police", "cbi", "warrant", "video call"],
                       "Police do not arrest anyone over a video call or ask for money."),
    "electricity_bill": (["electricity", "power", "disconnect", "bill", "tonight"],
                         "Threats to cut power tonight are used to rush you."),
    "job_task": (["job", "task", "part time", "earn", "telegram"],
                 "Easy money for small online tasks often ends in asking you to pay."),
    "loan_app": (["loan", "instant", "approved", "emi", "app"],
                 "Unknown loan apps can misuse your contacts and charge heavily."),
    "prize_lottery": (["won", "winner", "prize", "lottery", "claim"],
                      "You cannot win a lottery you never entered."),
}

def find_flags(message):
    text = message.lower()      # blank 1: make "KYC" and "kyc" look the same
    words = {w for keywords, _ in CARDS.values() for w in keywords}
    # \b means "whole word only", so "pan" is not found inside "company"
    return sorted(w for w in words if re.search(rf"\b{re.escape(w)}\b", text))

def explain(message, scam_type, band):
    if band == "low":         # blank 2: which band means "no scam pattern found"?
        return "No known scam pattern was found. This does not mean the message is safe."
    flags = find_flags(message)
    parts = []
    if flags:
        quoted = ", ".join(f'"{w}"' for w in flags[:3])
        parts.append(f"Warning words in this message: {quoted}.")
    else:
        parts.append("The wording looks like messages seen in scams.")
    if scam_type in CARDS:
        parts.append(CARDS[scam_type][1])
    return " ".join(parts)

DISCLAIMER = "Satark can miss scams. If money or an OTP is involved, call 1930."

NEXT_STEPS = [
    "Do not click links, share an OTP or send money.",
    "Check with the company using the number on its official website or app.",
    "If you lost money, call 1930 and report at cybercrime.gov.in.",
    "Report the message on Chakshu at sancharsaathi.gov.in.",
]