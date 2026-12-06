__all__ = ["ExtractedEntity", "NerExtractor", "get_ner_extractor"]

import functools
import re
from typing import NamedTuple

from transformers import AutoModelForTokenClassification, AutoTokenizer, pipeline

_MODEL_NAME = "Babelscape/wikineural-multilingual-ner"
_STRIDE = 50
# допустимый разрыв между соседними сущностями одного типа, которые NER
# разрезал на границе stride-чанка (пробелы, дефисы, кавычки)
_MERGE_GAP_RE = re.compile(r"^[\s\-–—«»\"']*$")


class ExtractedEntity(NamedTuple):
    type: str
    text: str
    start: int
    end: int
    score: float


class NerExtractor:
    def __init__(self) -> None:
        tokenizer = AutoTokenizer.from_pretrained(_MODEL_NAME)
        model = AutoModelForTokenClassification.from_pretrained(_MODEL_NAME)
        self._pipeline = pipeline(
            "ner",
            model=model,
            tokenizer=tokenizer,
            aggregation_strategy="simple",
            stride=_STRIDE,
        )

    def extract(self, text: str) -> list[ExtractedEntity]:
        raw_entities = self._pipeline(text)
        entities = [
            ExtractedEntity(
                type=entity["entity_group"],
                text=text[entity["start"] : entity["end"]],
                start=entity["start"],
                end=entity["end"],
                score=entity["score"],
            )
            for entity in sorted(raw_entities, key=lambda e: e["start"])
        ]
        entities = self._merge_split_entities(entities, text)
        return [self._close_unmatched_quote(entity, text) for entity in entities]

    @staticmethod
    def _close_unmatched_quote(entity: ExtractedEntity, text: str) -> ExtractedEntity:
        # модель часто не включает закрывающую кавычку в границы сущности
        # (например 'ООО «Газпромнефть-БМ' вместо 'ООО «Газпромнефть-БМ»')
        if entity.text.count("«") > entity.text.count("»") and text[entity.end : entity.end + 1] == "»":
            return entity._replace(text=entity.text + "»", end=entity.end + 1)
        return entity

    @staticmethod
    def _merge_split_entities(entities: list[ExtractedEntity], text: str) -> list[ExtractedEntity]:
        merged: list[ExtractedEntity] = []
        for entity in entities:
            previous = merged[-1] if merged else None
            if previous is None:
                merged.append(entity)
                continue

            gap = text[previous.end : entity.start]
            # одна и та же сущность разрезана на chunk-границе (пробел/дефис/кавычка между частями)
            same_type_split = previous.type == entity.type and _MERGE_GAP_RE.match(gap)
            # слово разрезано токенизатором внутри себя (без зазора вовсе), агрегатор мог
            # пометить куски разными типами — например 'Но' (LOC) + 'ябрьск' (MISC) = 'Ноябрьск'
            mid_word_split = gap == ""

            if same_type_split or mid_word_split:
                merged.pop()
                # тип берём от первой части — в BIO-разметке именно она (B-тег)
                # определяет тип сущности, последующие куски лишь продолжают её
                merged.append(
                    ExtractedEntity(
                        type=previous.type,
                        text=text[previous.start : entity.end],
                        start=previous.start,
                        end=entity.end,
                        score=min(previous.score, entity.score),
                    )
                )
            else:
                merged.append(entity)
        return merged

    @staticmethod
    def find_after_label(
        entities: list[ExtractedEntity],
        text: str,
        label: str,
        entity_type: str,
        window: int = 80,
    ) -> ExtractedEntity | None:
        best: ExtractedEntity | None = None
        best_distance: int | None = None

        for label_match in re.finditer(re.escape(label), text):
            label_end = label_match.end()
            for entity in entities:
                if entity.type != entity_type:
                    continue
                distance = entity.start - label_end
                if 0 <= distance <= window and (best_distance is None or distance < best_distance):
                    best_distance, best = distance, entity

        return best


@functools.cache
def get_ner_extractor() -> NerExtractor:
    return NerExtractor()
