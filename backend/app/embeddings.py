
from functools import lru_cache
from math import sqrt

from google import genai
from google.genai import types

from app.config import get_settings


# Dimensions identiques pour les documents et les questions.
EMBEDDING_DIMENSION = 768


@lru_cache(maxsize=1)
def _get_client(api_key: str) -> genai.Client:
    """Créer et réutiliser le client Gemini."""
    return genai.Client(api_key=api_key)


class EmbeddingService:
    """Service d'embeddings utilisant l'API Gemini."""

    def __init__(self) -> None:
        settings = get_settings()

        if not settings.llm_api_key:
            raise ValueError(
                "LLM_API_KEY est manquante. "
                "Configure la clé Gemini dans les variables d'environnement."
            )

        self._model = settings.embedding_model
        self._client = _get_client(settings.llm_api_key)

    def _normalize(self, values: list[float]) -> list[float]:
        """Normaliser le vecteur pour la recherche par similarité."""
        norm = sqrt(sum(value * value for value in values))

        if norm == 0:
            return values

        return [value / norm for value in values]

    def _embed(
        self,
        texts: list[str],
        task_type: str,
    ) -> list[list[float]]:
        """Générer les embeddings Gemini pour une liste de textes."""
        if not texts:
            return []

        response = self._client.models.embed_content(
            model=self._model,
            contents=texts,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=EMBEDDING_DIMENSION,
            ),
        )

        if not response.embeddings:
            raise RuntimeError(
                "Gemini n'a retourné aucun embedding."
            )

        vectors = [
            self._normalize(embedding.values)
            for embedding in response.embeddings
            if embedding.values
        ]

        if len(vectors) != len(texts):
            raise RuntimeError(
                "Le nombre d'embeddings retournés par Gemini "
                "ne correspond pas au nombre de textes envoyés."
            )

        return vectors

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Calculer les embeddings des passages du livre."""
        return self._embed(
            texts,
            task_type="RETRIEVAL_DOCUMENT",
        )

    def embed_query(self, text: str) -> list[float]:
        """Calculer l'embedding d'une question utilisateur."""
        vectors = self._embed(
            [text],
            task_type="RETRIEVAL_QUERY",
        )

        return vectors[0]
