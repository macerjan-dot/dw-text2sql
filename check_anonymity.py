"""Checks files before they go to reviewers or into the anonymous repository.

    python check_anonymity.py                          # this folder
    python check_anonymity.py ../paper.docx ../paper.pdf
    python check_anonymity.py --words "Surname,Institution,City"

The words to look for are given on the command line or in a local file anonymity_words.txt (one per line).
They are deliberately not stored in this script, because the script itself goes into the repository.

Looks for e-mail addresses, words that may identify the author or the data owner (list below plus --words),
files that must never be shared (settings with keys, the anonymization key, the source database) and,
for .docx/.pdf, the author fields in the file metadata. Prints what it finds; nothing is changed."""
import argparse, os, re, sys, zipfile

FORBIDDEN_FILES = re.compile(r"(anonymity_words\.txt$|postavke\.(ps1|sh)$|models\.json$|kljuc|key.*\.(csv|json|xlsx)$|\.env$|\.(bak|dump|backup|mdb|accdb|dbf)$)", re.I)
TEXT_EXT = (".tex", ".bib", ".xml", ".py", ".sql", ".md", ".html", ".txt", ".csv", ".json", ".sh", ".ps1", ".dot", ".svg")

def scan_text(path, text, words, hits):
    for w in words:
        for m in re.finditer(re.escape(w), text):
            line = text.count("\n", 0, m.start()) + 1
            hits.append(f"{path}:{line}: '{w}'")
            break
    for m in re.finditer(r"[\w.+-]+@[\w-]+\.[\w.]+", text):
        hits.append(f"{path}: e-mail address {m.group(0)}")

def docx_meta(path, hits):
    with zipfile.ZipFile(path) as z:
        core = z.read("docProps/core.xml").decode("utf-8", "ignore") if "docProps/core.xml" in z.namelist() else ""
        app = z.read("docProps/app.xml").decode("utf-8", "ignore") if "docProps/app.xml" in z.namelist() else ""
        body = z.read("word/document.xml").decode("utf-8", "ignore")
    for tag in ("dc:creator", "cp:lastModifiedBy"):
        m = re.search(f"<{tag}>(.*?)</{tag}>", core)
        if m and m.group(1).strip():
            hits.append(f"{path}: metadata {tag} = '{m.group(1)}'")
    m = re.search("<Company>(.*?)</Company>", app)
    if m and m.group(1).strip():
        hits.append(f"{path}: metadata Company = '{m.group(1)}'")
    if "w:author=" in body:
        hits.append(f"{path}: contains tracked changes or comments with author names")
    return re.sub(r"<[^>]+>", " ", body)

def pdf_meta(path, hits):
    data = open(path, "rb").read().decode("latin-1")
    for key in ("Author", "Creator", "Producer"):
        m = re.search(r"/" + key + r"\s*\((.*?)\)", data)
        if m and m.group(1).strip() and key == "Author":
            hits.append(f"{path}: PDF metadata Author = '{m.group(1)}'")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="*", default=["."])
    ap.add_argument("--words", default="", help="comma-separated extra words, e.g. your surname and institution")
    a = ap.parse_args()
    words = [w.strip() for w in a.words.split(",") if w.strip()]
    if os.path.exists("anonymity_words.txt"):
        words += [w.strip() for w in open("anonymity_words.txt", encoding="utf-8") if w.strip()]
    if not words:
        print("Note: no words given (--words or anonymity_words.txt); only e-mails, metadata and forbidden files are checked.")
    hits = []
    files = []
    for p in a.paths:
        if os.path.isdir(p):
            for root, dirs, fs in os.walk(p):
                dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
                files += [os.path.join(root, f) for f in fs]
        else:
            files.append(p)
    for f in files:
        name = os.path.basename(f)
        if FORBIDDEN_FILES.search(name):
            hits.append(f"{f}: this file must not be shared")
        try:
            if f.lower().endswith(".docx"):
                scan_text(f, docx_meta(f, hits), words, hits)
            elif f.lower().endswith(".pdf"):
                pdf_meta(f, hits)
                try:                                   # text of the PDF, if pdftotext (poppler) is installed
                    import subprocess
                    txt = subprocess.run(["pdftotext", f, "-"], capture_output=True, text=True).stdout
                    scan_text(f, txt, words, hits)
                except FileNotFoundError:
                    hits.append(f"{f}: PDF text not checked (install poppler's pdftotext), only metadata")
            elif f.lower().endswith(TEXT_EXT):
                scan_text(f, open(f, encoding="utf-8", errors="ignore").read(), words, hits)
        except Exception as e:
            hits.append(f"{f}: could not be read ({e})")
    if hits:
        print("Check these before sharing:")
        print("\n".join("  " + h for h in hits))
        sys.exit(1)
    print(f"{len(files)} files checked, nothing found.")

if __name__ == "__main__":
    main()
