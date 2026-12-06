__all__ = ["DivisionMatcher", "get_sentence_transformer"]

import functools

from sentence_transformers import SentenceTransformer

from common.types import DivisionId

_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
# ниже этого порога сходство тега с тендером считается случайным совпадением
# (откалибровано вручную: нерелевантные тексты дают максимум ~0.36, релевантные — от ~0.59)
MATCH_THRESHOLD = 0.45
# максимальное количество подразделений, сопоставляемых с одним тендером
MAX_MATCHES = 3


@functools.cache
def get_sentence_transformer() -> SentenceTransformer:
    return SentenceTransformer(_MODEL_NAME)


class DivisionMatcher:
    def __init__(self, tags_by_division: dict[DivisionId, list[str]]) -> None:
        self._model = get_sentence_transformer()

        self._division_ids: list[DivisionId] = []
        all_tags: list[str] = []
        for division_id, tags in tags_by_division.items():
            for tag in tags:
                self._division_ids.append(division_id)
                all_tags.append(tag)

        self._tag_embeddings = self._model.encode(all_tags, normalize_embeddings=True) if all_tags else None

    def match(self, text: str) -> list[tuple[DivisionId, float]]:
        """Топ подходящих подразделений для текста, не более MAX_MATCHES, с лучшим
        скорингом каждого (по максимуму среди его тегов), прошедших MATCH_THRESHOLD."""
        if self._tag_embeddings is None:
            return []

        text_embedding = self._model.encode([text], normalize_embeddings=True)
        similarities = (text_embedding @ self._tag_embeddings.T)[0]

        best_score_by_division: dict[DivisionId, float] = {}
        for division_id, score in zip(self._division_ids, similarities, strict=True):
            score = float(score)
            if score >= MATCH_THRESHOLD and score > best_score_by_division.get(division_id, -1.0):
                best_score_by_division[division_id] = score

        return sorted(best_score_by_division.items(), key=lambda item: item[1], reverse=True)[:MAX_MATCHES]
