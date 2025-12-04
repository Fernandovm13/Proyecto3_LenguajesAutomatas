import os
import unicodedata
from flask import Flask, render_template, request, send_from_directory, redirect, url_for

app = Flask(__name__, static_folder="static", template_folder="templates")

OUTPUT_FILENAME = "tokens_salida.txt"

# --- Reglas / alfabetos ---
STRONG = {"a", "e", "o", "á", "é", "ó"}
WEAK   = {"i", "u", "í", "ú"}
VOWELS = STRONG | WEAK
ACCENTS = {"á", "é", "í", "ó", "ú"}

DIGRAPHS = {"ch", "ll", "rr"}
ONSETS = {"pr","pl","br","bl","tr","dr","cr","cl","fr","fl","gr","gl","kr","kl"}

# ---------------- utilidades ----------------
def normalize(word: str) -> str:
    return unicodedata.normalize("NFC", word.strip().lower())

def tokenize(word: str):
    tokens = []
    i = 0
    while i < len(word):
        if i + 1 < len(word):
            pair = word[i:i+2]
            if pair in DIGRAPHS:
                tokens.append(pair)
                i += 2
                continue
        tokens.append(word[i])
        i += 1
    return tokens

def is_vowel(tok: str) -> bool:
    return tok in VOWELS

def is_strong(tok: str) -> bool:
    return tok in STRONG

def has_accent(tok: str) -> bool:
    return any(ch in ACCENTS for ch in tok)

# ---------------- separación (compacta) ----------------
def split_vowel_group(tokens, start):
    cuts = []
    j = start
    while j < len(tokens) and is_vowel(tokens[j]):
        j += 1
    length = j - start
    if length <= 1:
        return cuts, j
    if length == 2:
        a, b = tokens[start], tokens[start+1]
        if (is_strong(a) and is_strong(b)) or ((a in WEAK and has_accent(a)) or (b in WEAK and has_accent(b))):
            cuts.append(start)
        return cuts, j
    if length == 3:
        a, b, c = tokens[start], tokens[start+1], tokens[start+2]
        if (a in WEAK and b in STRONG and c in WEAK) and (not has_accent(a)) and (not has_accent(c)):
            return cuts, j
        if (is_strong(a) and is_strong(b)) or ((a in WEAK and has_accent(a)) or (b in WEAK and has_accent(b))):
            cuts.append(start)
        if (is_strong(b) and is_strong(c)) or ((b in WEAK and has_accent(b)) or (c in WEAK and has_accent(c))):
            cuts.append(start+1)
        return cuts, j
    for k in range(start, j-1):
        a, b = tokens[k], tokens[k+1]
        if (is_strong(a) and is_strong(b)) or ((a in WEAK and has_accent(a)) or (b in WEAK and has_accent(b))):
            cuts.append(k)
    return cuts, j

def split_between_vowels(tokens, v1_idx, v2_idx):
    cuts = []
    cons = tokens[v1_idx+1:v2_idx]
    m = len(cons)
    if m == 0:
        return cuts
    if m == 1:
        cuts.append(v1_idx)
        return cuts
    if m == 2:
        pair = "".join(cons)
        if pair in ONSETS or cons[1] in ("l","r"):
            cuts.append(v1_idx)
        else:
            cuts.append(v1_idx+1)
        return cuts
    last_two = "".join(cons[-2:])
    if last_two in ONSETS or cons[-1] in ("l","r"):
        cuts.append(v1_idx+1)
    else:
        cuts.append(v1_idx+2 if m >= 3 else v1_idx+1)
    return cuts

def analyze_word(word):
    w = normalize(word)
    if not w:
        return "", ["palabra vacía"]
    tokens = tokenize(w)
    n = len(tokens)
    cut_flags = [False] * (n - 1) if n > 1 else []

    i = 0
    while i < n:
        if is_vowel(tokens[i]):
            vowel_cuts, j = split_vowel_group(tokens, i)
            for c in vowel_cuts:
                if 0 <= c < n - 1:
                    cut_flags[c] = True
            i = j
        else:
            i += 1

    vowel_positions = [idx for idx, t in enumerate(tokens) if is_vowel(t)]
    for k in range(len(vowel_positions) - 1):
        v1 = vowel_positions[k]; v2 = vowel_positions[k+1]
        if v2 > v1 + 1:
            extra = split_between_vowels(tokens, v1, v2)
            for c in extra:
                if 0 <= c < n - 1:
                    cut_flags[c] = True

    # construir sílabas
    syllables = []
    current = tokens[0] if tokens else ""
    for idx in range(n - 1):
        if cut_flags[idx]:
            syllables.append(current)
            current = tokens[idx+1]
        else:
            current += tokens[idx+1]
    if current:
        syllables.append(current)

    separated = "-".join(syllables) if syllables else ""
    rules = []
    i = 0
    while i < n:
        if is_vowel(tokens[i]):
            j = i + 1
            while j < n and is_vowel(tokens[j]):
                j += 1
            length = j - i
            if length == 2:
                a,b = tokens[i], tokens[i+1]
                if (is_strong(a) and is_strong(b)) or ((a in WEAK and has_accent(a)) or (b in WEAK and has_accent(b))):
                    rules.append(f"Hiato:{a}{b}")
                else:
                    rules.append(f"Diptongo:{a}{b}")
            elif length == 3:
                a,b,c = tokens[i], tokens[i+1], tokens[i+2]
                if (a in WEAK and b in STRONG and c in WEAK) and not (has_accent(a) or has_accent(c)):
                    rules.append(f"Triptongo:{a}{b}{c}")
                else:
                    if (is_strong(a) and is_strong(b)) or ((a in WEAK and has_accent(a)) or (b in WEAK and has_accent(b))):
                        rules.append(f"Hiato:{a}{b}")
                    else:
                        rules.append(f"Diptongo:{a}{b}")
                    if (is_strong(b) and is_strong(c)) or ((b in WEAK and has_accent(b)) or (c in WEAK and has_accent(c))):
                        rules.append(f"Hiato:{b}{c}")
                    else:
                        rules.append(f"Diptongo:{b}{c}")
            i = j
        else:
            i += 1

    for dg in DIGRAPHS:
        if dg in "".join(tokens):
            rules.append(f"Dígraf:{dg}")

    for k in range(len(vowel_positions) - 1):
        v1 = vowel_positions[k]; v2 = vowel_positions[k+1]
        m = v2 - v1 - 1
        if m == 0:
            continue
        if m == 1:
            rules.append("VCV: consonante va con la sílaba siguiente")
        elif m == 2:
            pair = "".join(tokens[v1+1:v2])
            if pair in ONSETS or tokens[v1+2] in ("l","r"):
                rules.append(f"VCCV onset:{pair} (no separar)")
            else:
                rules.append(f"VCCV separar:{pair}")
        else:
            rules.append(f"Cluster consonántico:{''.join(tokens[v1+1:v2])}")

    if not rules:
        rules = ["Sin reglas particulares"]

    seen = set(); rules_u = []
    for r in rules:
        if r not in seen:
            rules_u.append(r); seen.add(r)

    return separated, rules_u

def write_output(results):

    if not results:
        if os.path.exists(OUTPUT_FILENAME):
            try:
                os.remove(OUTPUT_FILENAME)
            except Exception:
                pass
        return

    rows = []
    for w, sep, rules in results:
        rules_str = "; ".join(rules)
        rows.append([w, sep, rules_str])

    headers = ["Palabra", "Separación", "Reglas aplicadas"]
    cols = list(zip(*([headers] + rows)))
    widths = [max(len(str(cell)) for cell in col) for col in cols]

    sep_line = "+" + "+".join("-" * (w + 2) for w in widths) + "+\n"
    header_line = "|" + "|".join(" " + headers[i].ljust(widths[i]) + " " for i in range(len(headers))) + "|\n"

    with open(OUTPUT_FILENAME, "w", encoding="utf-8") as f:
        f.write(sep_line)
        f.write(header_line)
        f.write(sep_line)
        for row in rows:
            line = "|" + "|".join(" " + str(row[i]).ljust(widths[i]) + " " for i in range(len(row))) + "|\n"
            f.write(line)
        f.write(sep_line)

@app.route("/", methods=["GET","POST"])
def index():
    results = []
    msg = None
    file_generated = False

    if request.method == "POST":
        text = request.form.get("words", "")
        lines = [normalize(l) for l in text.splitlines() if l.strip()]
        if not lines:
            msg = "No se recibieron palabras. Por favor pega una o más palabras (una por línea)."
        else:
            for w in lines:
                sep, rules = analyze_word(w)
                results.append((w, sep, rules))
            write_output(results)
            file_generated = True
            msg = f"{len(results)} palabras procesadas y archivo generado."

    return render_template("index.html",
                           results=results,
                           message=msg,
                           file_generated=file_generated,
                           output_file=OUTPUT_FILENAME)

@app.route("/download/<path:filename>")
def download(filename):
    base = os.path.abspath(os.getcwd())
    full = os.path.join(base, filename)
    if os.path.exists(full):
        try:
            return send_from_directory(directory=base, path=filename, as_attachment=True)
        except Exception:
            return redirect(url_for("index"))
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
