"""Arruma o texto lido pelo OCR. Só texto: não sabe de onde ele veio."""
import re


def join_lines(lines):
    """Junta a frase que só quebrou porque acabou a largura. Cada linha é
    (texto, esquerda, direita, largura da primeira palavra)."""
    if not lines:
        return ""
    left = min(line[1] for line in lines)
    right = max(line[2] for line in lines)
    out = lines[0][0]
    for (text, _, end, _), (following, _, _, first_word) in zip(lines, lines[1:]):
        is_prose = len(text.split()) >= 5 and end - left > 0.7 * (right - left)
        next_word_fits = end + first_word < right
        starts_item = re.match(r"[^\w\s(\"'“‘$]|\d+[.)]\s", following)
        same_sentence = text[-1] not in ".:;!?{}" or following[0].islower()
        is_code = re.search(r"[={}<>;|]|\(\)", text)
        joins = is_prose and not is_code and not next_word_fits and not starts_item and same_sentence
        out += (" " if joins else "\n") + following
    return out


def fix_digits(text):
    """Desfaz as trocas mais comuns do OCR: 1.3.o -> 1.3.0, 14h3ô -> 14h30 e "0 Overdraw" -> "o Overdraw"."""
    zeros, ones = "eêoôóOQ", "lI|"

    def number(match):
        word = match.group()
        digits = sum(char.isdigit() for char in word)
        has_separator = re.search(rf"[\d{zeros}{ones}][.,:/h][\d{zeros}{ones}]", word)
        is_scientific = re.fullmatch(r"\d+([.,]\d+)?e\d+", word)
        is_long = len(word) >= 4 and digits >= 1
        if not digits or is_scientific or not (has_separator or is_long):
            return word
        return re.sub(f"[{ones}]", "1", re.sub(f"[{zeros}]", "0", word))

    number_like = rf"[\d{zeros}{ones}][\d.,:/h{zeros}{ones}]*"
    text = re.sub(rf"(?<=\d\.) [{zeros}](?=[.,]|$)", lambda m: m.group().strip(), text, flags=re.M)
    text = re.sub(rf"(?<![\w.,:/@-]){number_like}(?![\w@/-])", number, text)
    # "0" sozinho antes de palavra no singular é o artigo; "0 erros" e "0 km" ficam como estão
    article = r"0(?= [A-Za-zÀ-ÿ][a-zà-ÿ]+[a-rt-zà-ÿ]\b)"
    return re.sub(rf"(?<!\S){article}", lambda m: "o" if _before_article(text[:m.start()]) else "0", text)


def _before_article(before):
    previous = before.split(" ")[-2] if before.endswith(" ") and before.strip() else ""
    return not previous or re.fullmatch(r"[a-zà-ÿ]+|\d+h\d*", previous) is not None
