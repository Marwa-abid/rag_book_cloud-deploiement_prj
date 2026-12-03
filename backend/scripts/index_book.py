
import argparse
import logging
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tqdm import tqdm

from app.config import get_settings
from app.ingestion import chunk_pages, extract_pages
from app.logging_config import configure_script_logging
from app.vectorstore import VectorStore

logger = logging.getLogger(__name__)

GEMINI_COLLECTION = "book_gemini"
BATCH_SIZE = 8
DELAY_BETWEEN_BATCHES = 5


def index_book(
    pdf_path: Path,
    collection_name: str = GEMINI_COLLECTION,
) -> tuple[int, float]:
    started_at = time.perf_counter()
    settings = get_settings()

    logger.info("Extraction du texte du PDF : %s", pdf_path)
    pages = extract_pages(pdf_path)

    chunks = chunk_pages(
        pages,
        settings.chunk_size,
        settings.chunk_overlap,
    )

    if not chunks:
        raise ValueError(f"No extractable text found in PDF: {pdf_path}")

    vector_store = VectorStore(collection_name=collection_name)

    existing_ids = vector_store.existing_ids()
    missing_chunks = [
        chunk for chunk in chunks if chunk.id not in existing_ids
    ]

    logger.info("Nombre total de passages : %d", len(chunks))
    logger.info("Passages déjà indexés : %d", len(existing_ids))
    logger.info("Passages restants : %d", len(missing_chunks))
    logger.info("Collection cible : %s", collection_name)

    if not missing_chunks:
        logger.info("Tous les passages sont déjà indexés.")
        return len(chunks), time.perf_counter() - started_at

    total_batches = (len(missing_chunks) + BATCH_SIZE - 1) // BATCH_SIZE

    for start in tqdm(
        range(0, len(missing_chunks), BATCH_SIZE),
        total=total_batches,
        desc="Indexation Gemini",
        unit="batch",
    ):
        batch = missing_chunks[start : start + BATCH_SIZE]
        vector_store.add_chunks(batch)

        # Pause supplémentaire entre les lots du script.
        # vectorstore.py applique également sa propre pause.
        if start + BATCH_SIZE < len(missing_chunks):
            time.sleep(DELAY_BETWEEN_BATCHES)

    elapsed_seconds = time.perf_counter() - started_at

    logger.info(
        "Nombre final de passages dans la collection : %d",
        vector_store.count(),
    )

    return len(chunks), elapsed_seconds


def main() -> None:
    configure_script_logging()

    parser = argparse.ArgumentParser(
        description="Index a PDF book using Gemini embeddings."
    )

    parser.add_argument(
        "pdf_path",
        type=Path,
        help="Path to the PDF to index",
    )

    parser.add_argument(
        "--collection",
        type=str,
        default=GEMINI_COLLECTION,
        help="ChromaDB collection name",
    )

    args = parser.parse_args()

    chunk_count, elapsed_seconds = index_book(
        args.pdf_path,
        collection_name=args.collection,
    )

    logger.info(
        "Traitement terminé : %d passages en %.2f secondes.",
        chunk_count,
        elapsed_seconds,
    )


if __name__ == "__main__":
    main()
