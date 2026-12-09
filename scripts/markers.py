"""Hand-written lists of free causal markers, one list per MECI language.

Each entry is a tuple of lowercase tokens. A token that ends in "*" matches
by prefix, which covers inflected verb forms.

The Turkish and Urdu lists were written from reference grammars and have not
been checked by a speaker. Treat numbers built on them as provisional.
"""

MARKERS = {
    "en": [
        ("because",), ("because", "of"), ("due", "to"), ("owing", "to"),
        ("thanks", "to"), ("therefore",), ("thus",), ("hence",),
        ("consequently",), ("as", "a", "result"), ("as", "a", "consequence"),
        ("so", "that"), ("caus*",), ("led", "to"), ("lead*", "to"),
        ("result*", "in"), ("result*", "from"), ("trigger*",),
        ("prompt*",), ("spark*",), ("forc*",), ("prevent*",),
    ],
    "da": [
        ("fordi",), ("eftersom",), ("idet",), ("derfor",), ("dermed",),
        ("således",), ("grundet",), ("pga",), ("pga.",),
        ("på", "grund", "af"), ("som", "følge", "af"), ("som", "resultat",),
        ("skyld*",), ("medfør*",), ("forårsag*",), ("før*", "til"),
        ("resulter*", "i"), ("udløs*",), ("tving*",), ("tvung*",),
        ("forhindr*",),
    ],
    "es": [
        ("porque",), ("ya", "que"), ("puesto", "que"), ("dado", "que"),
        ("debido", "a"), ("debido", "al"), ("a", "causa", "de"),
        ("por", "causa", "de"), ("por", "lo", "que"), ("por", "lo", "tanto"),
        ("por", "tanto"), ("por", "eso"), ("por", "ello"), ("así", "que"),
        ("como", "resultado"), ("como", "consecuencia"),
        ("a", "consecuencia", "de"), ("a", "raíz", "de"), ("gracias", "a"),
        ("caus*",), ("provoc*",), ("ocasion*",), ("llev*", "a"),
        ("conduj*", "a"), ("result*", "en"), ("desencaden*",),
        ("oblig*",), ("impid*",), ("imped*",),
    ],
    "tr": [
        ("çünkü",), ("zira",), ("nedeniyle",), ("sebebiyle",),
        ("yüzünden",), ("dolayı",), ("dolayısıyla",), ("ötürü",),
        ("sonucu",), ("sonucunda",), ("neticesinde",), ("sayesinde",),
        ("bu", "nedenle"), ("bu", "yüzden"), ("bu", "sebeple"),
        ("böylece",), ("neden", "ol*"), ("sebep", "ol*"), ("yol", "aç*"),
        ("sonuçlan*",), ("zorla*",), ("zorun*",), ("engelle*",),
    ],
    "ur": [
        ("کیونکہ",), ("کیوں", "کہ"), ("چونکہ",), ("چنانچہ",), ("لہذا",),
        ("لہٰذا",), ("اس", "لیے"), ("اس", "لئے"), ("اسلئے",),
        ("وجہ", "سے"), ("باعث",), ("سبب",), ("نتیجے", "میں"),
        ("نتیجہ",), ("بدولت",), ("جس", "سے"), ("مجبور",),
    ],
}


def _match_at(tokens, i, pattern):
    if i + len(pattern) > len(tokens):
        return False
    for j, p in enumerate(pattern):
        t = tokens[i + j]
        if p.endswith("*"):
            if not t.startswith(p[:-1]):
                return False
        elif t != p:
            return False
    return True


def find(tokens, lang):
    """Return the marker patterns found in a token list."""
    lowered = [t.replace("İ", "i").replace("I", "ı").lower() if lang == "tr"
               else t.lower() for t in tokens]
    hits = []
    for pattern in MARKERS[lang]:
        for i in range(len(lowered)):
            if _match_at(lowered, i, pattern):
                hits.append(" ".join(pattern))
                break
    return hits
