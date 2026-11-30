from pathlib import Path
from typing import BinaryIO

from pypdf import PdfReader


DATA_DIR = Path(__file__).parent / "data"


def load_jds() -> list[dict[str, str]]:
    # Read each job description and keep its filename with the text.
    jds = []
    for path in sorted((DATA_DIR / "jds").glob("*.txt")):
        jds.append({"source": path.name, "text": path.read_text(encoding="utf-8")})
    return jds


def read_resume(path: str | Path | BinaryIO) -> str:
    # Join the text from every page of the PDF.
    reader = PdfReader(path)
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def chunk(text: str, size: int = 600, overlap: int = 100) -> list[str]:
    # Move forward by the chunk size minus the overlapping characters.
    if size <= 0 or overlap < 0 or overlap >= size:
        raise ValueError("size must be positive and overlap must be between 0 and size")

    step = size - overlap
    return [text[start : start + size] for start in range(0, len(text), step)]


if __name__ == "__main__":
    jds = load_jds()
    jd_chunks = [(jd["source"], part) for jd in jds for part in chunk(jd["text"])]

    print(f"Number of JDs: {len(jds)}")
    print(f"Total chunks: {len(jd_chunks)}")
    if jd_chunks:
        print(f"\nFirst chunk ({jd_chunks[0][0]}):")
        print(jd_chunks[0][1])

    resume_text = read_resume(DATA_DIR / "sample_resume.pdf")
    print("\nFirst 300 characters of resume:")
    print(resume_text[:300])
