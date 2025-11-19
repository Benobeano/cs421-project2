import re
from collections import defaultdict
import os


# Keypad mapping A..Z -> 2..9
L2D = {
    **{c: "2" for c in "ABC"},
    **{c: "3" for c in "DEF"},
    **{c: "4" for c in "GHI"},
    **{c: "5" for c in "JKL"},
    **{c: "6" for c in "MNO"},
    **{c: "7" for c in "PQRS"},
    **{c: "8" for c in "TUV"},
    **{c: "9" for c in "WXYZ"},
}

def letters_only_upper(s: str) -> str:
    return re.sub(r"[^A-Za-z]", "", s).upper()

def word_to_code(w: str) -> str | None:
    w = letters_only_upper(w)
    if not w:
        return None
    code = []
    for ch in w:
        if ch not in L2D:
            return None
        code.append(L2D[ch])
    return "".join(code)


# Build dictionary index from professor file

def build_index_from_zip(zip_path: str) -> dict[str, list[str]]:
    import zipfile
    code_to_words: dict[str, list[str]] = defaultdict(list)

    with zipfile.ZipFile(zip_path) as zf:
        
        docx_members = [m for m in zf.namelist() if m.lower().endswith(".docx")]
        txt_members  = [m for m in zf.namelist() if m.lower().endswith(".txt")]

        if docx_members:
            try:
                from docx import Document  
            except ImportError:
                print("NOTE: 'python-docx' not installed. Install with: pip install python-docx")
                
                docx_members = []

        # Parse DOCX files
        for name in docx_members:
            with zf.open(name) as fp:
                
                data = fp.read()
                from io import BytesIO
                doc = Document(BytesIO(data))
                for para in doc.paragraphs:
                    for token in para.text.split():
                        code = word_to_code(token)
                        if code:
                            code_to_words[code].append(letters_only_upper(token))

        # Parse TXT files
        for name in txt_members:
            with zf.open(name) as fp:
                content = fp.read().decode("utf-8", errors="ignore")
                # accept either line-separated or space-separated
                for token in re.split(r"\s+", content):
                    code = word_to_code(token)
                    if code:
                        code_to_words[code].append(letters_only_upper(token))

    return code_to_words



def has_zero_or_one(digits: str) -> bool:
    return "0" in digits or "1" in digits

def format_numeric_1_3_3_4(area: str, ex: str, num: str) -> str:
    return f"1-{area}-{ex}-{num}"

def print_all(lines: list[str]) -> bool:
    for line in lines:
        print(line)
    return bool(lines)


# Core query logic
# -
def query_phone(raw: str, code_to_words: dict[str, list[str]]) -> None:
    
    digits = re.sub(r"\D", "", raw)

    # Normalize: accept 10 digits, or 11 if leading '1'
    if len(digits) == 11 and digits[0] == "1":
        digits = digits[1:]
    if len(digits) != 10 or not digits.isdigit():
        print("Invalid phone number. Must be 10 digits (excluding leading 1).")
        return

    area, ex, num = digits[:3], digits[3:6], digits[6:]
    last7 = ex + num

    printed_any = False
    out = []

    # 10-digit word
    if not has_zero_or_one(digits) and digits in code_to_words:
        for w in code_to_words[digits]:
            out.append(f"1-{w}")
        if print_all(out):  
            return

    # 7-digit word
    out = []
    if not has_zero_or_one(last7) and last7 in code_to_words:
        for w7 in code_to_words[last7]:
            out.append(f"1-{area}-{w7}")
        if print_all(out):
            return

    # 3+4 word
    out = []
    ok3 = (not has_zero_or_one(ex)  and ex  in code_to_words)
    ok4 = (not has_zero_or_one(num) and num in code_to_words)
    if ok3 and ok4:
        for w3 in code_to_words[ex]:
            for w4 in code_to_words[num]:
                out.append(f"1-{area}-{w3}-{w4}")
        if print_all(out):
            return

    # only exchange (3)
    out = []
    if ok3:
        for w3 in code_to_words[ex]:
            out.append(f"1-{area}-{w3}-{num}")
        if print_all(out):
            return

    # only number (4)
    out = []
    if ok4:
        for w4 in code_to_words[num]:
            out.append(f"1-{area}-{ex}-{w4}")
        if print_all(out):
            return

    # fallback numeric
    print(format_numeric_1_3_3_4(area, ex, num))


# CLI
def main():
    # WORDS_ZIP_PATH = r"C:\Users\Tipto\Desktop\Current Classes\CS421 Alg. Analysis\Project\Project 2\words.zip"
    # Use os.path.join for cross-platform compatibility
    WORDS_ZIP_PATH = os.path.join("words_extracted", "words.zip")    

    code_to_words = build_index_from_zip(WORDS_ZIP_PATH)

    raw = input("Enter a 10-digit phone number (exclude leading 1; dashes allowed): ")
    query_phone(raw, code_to_words)

if __name__ == "__main__":
    main()
