from openai import OpenAI

from .config import Settings

_BATCH = 64


def make_client(settings: Settings) -> OpenAI:
    return OpenAI(api_key=settings.api_key, base_url=settings.base_url)


def embed(texts: list[str], settings: Settings) -> list[list[float]]:
    client = make_client(settings)
    vectors: list[list[float]] = []
    for i in range(0, len(texts), _BATCH):
        response = client.embeddings.create(model=settings.embedding_model, input=texts[i : i + _BATCH])
        vectors.extend(item.embedding for item in response.data)
    return vectors
