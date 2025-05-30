import os
import re
import fitz  # PyMuPDF
from email import policy
from email.parser import BytesParser
import mailbox
from tqdm import tqdm

# === Emphasize important repair terms by bolding them for markdown ===
def emphasize_keywords(text):
    keywords = [
        "torque", "oil", "pressure", "voltage", "fuse", "tighten", "coolant",
        "specification", "specs", "connector", "remove", "install", "replace",
        "rotate", "align", "diagnostic", "sensor", "spark", "filter", "belt"
    ]
    for word in keywords:
        pattern = r'\b(' + re.escape(word) + r')\b'
        text = re.sub(pattern, r'**\1**', text, flags=re.IGNORECASE)
    return text

# === Detect section headings by looking for large and bold text ===
def detect_headings(page):
    headings = []
    blocks = page.get_text("dict")["blocks"]
    for block in blocks:
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                if span["size"] > 14 and span["flags"] & 2:  # large + bold font
                    headings.append(span["text"].strip())
    return list(dict.fromkeys(headings))  # remove duplicates

# === Estimate image count on the page (for annotating image-heavy pages) ===
def count_images(page):
    images = page.get_images(full=True)
    return len(images)

# === Extract, label, and format one PDF into structured, enriched chunks ===
def extract_pdf_text_with_metadata(fpath):
    texts = []
    doc = fitz.open(fpath)

    for i, page in enumerate(doc):
        try:
            page_text = page.get_text()
            headings = detect_headings(page)
            image_count = count_images(page)
            is_image_heavy = image_count >= 3

            formatted = emphasize_keywords(page_text)

            # Compose chunk label header
            metadata_header = f"📄 **{os.path.basename(fpath)}**, **Page {i+1}**"
            if headings:
                metadata_header += f"\n### Section: *{'; '.join(headings)}*"
            if is_image_heavy:
                metadata_header += "\n🖼️ This page contains multiple images."

            labeled = f"{metadata_header}\n\n{formatted}"
            texts.append((os.path.basename(fpath), labeled))

        except Exception as e:
            print(f"\u274c Error parsing page {i+1} of {fpath}: {e}")

    return texts

# === Generic loader function for PDFs, TXT, EML, MBOX ===
def load_texts_from_folder(folder):
    texts = []

    for root, _, files in os.walk(folder):
        for fname in files:
            fpath = os.path.join(root, fname)

            # === PDF Parsing with heading, figure, and image detection ===
            if fname.endswith(".pdf"):
                try:
                    pdf_chunks = extract_pdf_text_with_metadata(fpath)
                    texts.extend(pdf_chunks)
                except Exception as e:
                    print(f"\u274c Error reading PDF {fname}: {e}")

            # === Plain .txt files ===
            elif fname.endswith(".txt"):
                try:
                    with open(fpath, "r", encoding="utf-8") as f:
                        content = f.read()
                        texts.append((fname, content))
                except Exception as e:
                    print(f"\u274c Error reading TXT {fname}: {e}")

            # === Single .eml email files ===
            elif fname.endswith(".eml"):
                try:
                    with open(fpath, "rb") as f:
                        msg = BytesParser(policy=policy.default).parse(f)
                        subject = msg["subject"] or "No Subject"
                        body = msg.get_body(preferencelist=('plain', 'html'))
                        content = body.get_content() if body else "No Body"
                        full_text = f"Subject: {subject}\n\n{content}"
                        texts.append((fname, full_text))
                except Exception as e:
                    print(f"⚠️ Failed to parse .eml: {fpath} ({e})")

            # === .mbox email archives ===
            elif fname.endswith(".mbox"):
                try:
                    mbox = mailbox.mbox(fpath)
                    for msg in tqdm(mbox, desc=f"📂 Reading {fname}"):
                        try:
                            subject = msg["subject"] or "No Subject"
                            if msg.is_multipart():
                                body = ""
                                for part in msg.walk():
                                    if part.get_content_type() == "text/plain":
                                        body += part.get_payload(decode=True).decode(errors="ignore")
                            else:
                                body = msg.get_payload(decode=True).decode(errors="ignore")
                            full_text = f"Subject: {subject}\n\n{body}"
                            texts.append((fname, full_text))
                        except Exception as e:
                            print(f"⚠️ Failed to parse message in {fname}: {e}")
                except Exception as e:
                    print(f"\u274c Error reading MBOX {fname}: {e}")

    print(f"📦 Total documents loaded from {folder}: {len(texts)}")
    return texts
