import re
from dataclasses import dataclass
from typing import Iterator

from pythainlp.corpus import thai_words
from pythainlp.tokenize import word_tokenize
from rapidfuzz import fuzz, process

from app.schemas.text_schema import ChangeItem, CheckItem, CheckResponse, CorrectResponse


THAI_WORD_SET: set[str] = set(thai_words())
THAI_WORD_LIST: tuple[str, ...] = tuple(THAI_WORD_SET)
CUSTOM_CORRECTIONS: dict[str, str] = {
    "ไทนฃย": "ไทย",
    "มหาลัย": "มหาวิทยาลัย",
    "อนุมติ": "อนุมัติ",
}
MIN_SIMILARITY_SCORE = 75
AUTO_CORRECT_SCORE = 90
THAI_TOKEN_PATTERN = re.compile(r"[ก-๙]")


@dataclass(frozen=True)
class SuggestionResult:
    suggestions: list[str]
    top_score: float


@dataclass(frozen=True)
class CustomMatch:
    start: int
    end: int
    source: str
    replacement: str


def _should_check_token(token: str) -> bool:
    return bool(token.strip()) and bool(THAI_TOKEN_PATTERN.search(token))


def _get_suggestions(word: str) -> SuggestionResult:
    if word in CUSTOM_CORRECTIONS:
        custom_suggestion = CUSTOM_CORRECTIONS[word]
        extracted = process.extract(
            word,
            THAI_WORD_LIST,
            scorer=fuzz.WRatio,
            limit=5,
            score_cutoff=MIN_SIMILARITY_SCORE,
        )
        suggestions = [custom_suggestion]
        suggestions.extend(
            candidate for candidate, score, _ in extracted if candidate != custom_suggestion
        )
        return SuggestionResult(suggestions=suggestions[:5], top_score=100.0)

    extracted = process.extract(
        word,
        THAI_WORD_LIST,
        scorer=fuzz.WRatio,
        limit=5,
        score_cutoff=MIN_SIMILARITY_SCORE,
    )
    suggestions = [candidate for candidate, score, _ in extracted]
    top_score = extracted[0][1] if extracted else 0.0
    return SuggestionResult(suggestions=suggestions, top_score=top_score)


def _find_custom_matches(text: str) -> list[CustomMatch]:
    matches: list[CustomMatch] = []
    occupied = [False] * len(text)

    for source, replacement in sorted(
        CUSTOM_CORRECTIONS.items(), key=lambda item: len(item[0]), reverse=True
    ):
        start_index = text.find(source)
        while start_index != -1:
            end_index = start_index + len(source)
            if not any(occupied[start_index:end_index]):
                matches.append(
                    CustomMatch(
                        start=start_index,
                        end=end_index,
                        source=source,
                        replacement=replacement,
                    )
                )
                for index in range(start_index, end_index):
                    occupied[index] = True
            start_index = text.find(source, start_index + 1)

    matches.sort(key=lambda match: match.start)
    return matches


def _iter_text_segments(text: str) -> Iterator[tuple[str, CustomMatch | None]]:
    cursor = 0
    for match in _find_custom_matches(text):
        if cursor < match.start:
            yield text[cursor:match.start], None
        yield match.source, match
        cursor = match.end

    if cursor < len(text):
        yield text[cursor:], None


def _check_segment(segment: str) -> list[CheckItem]:
    items: list[CheckItem] = []
    for token in word_tokenize(segment, engine="newmm"):
        if not _should_check_token(token):
            continue
        if token in THAI_WORD_SET:
            continue

        suggestion_result = _get_suggestions(token)
        if not suggestion_result.suggestions:
            continue

        items.append(
            CheckItem(
                word=token,
                suggestions=suggestion_result.suggestions,
                message="อาจสะกดผิด",
            )
        )
    return items


def _correct_segment(segment: str) -> tuple[str, list[ChangeItem]]:
    corrected_tokens: list[str] = []
    changes: list[ChangeItem] = []

    for token in word_tokenize(segment, engine="newmm"):
        replacement = token
        should_replace = False

        if _should_check_token(token) and token not in THAI_WORD_SET:
            suggestion_result = _get_suggestions(token)
            if suggestion_result.suggestions and suggestion_result.top_score > AUTO_CORRECT_SCORE:
                replacement = suggestion_result.suggestions[0]
                should_replace = True

        corrected_tokens.append(replacement)

        if should_replace and replacement != token:
            changes.append(ChangeItem(from_word=token, to=replacement))

    return "".join(corrected_tokens), changes


def check_text(text: str) -> CheckResponse:
    items: list[CheckItem] = []

    for segment, custom_match in _iter_text_segments(text):
        if custom_match is not None:
            items.append(
                CheckItem(
                    word=custom_match.source,
                    suggestions=[custom_match.replacement],
                    message="อาจสะกดผิด",
                )
            )
            continue

        items.extend(_check_segment(segment))

    return CheckResponse(original_text=text, items=items)


def correct_text(text: str) -> CorrectResponse:
    corrected_parts: list[str] = []
    changes: list[ChangeItem] = []

    for segment, custom_match in _iter_text_segments(text):
        if custom_match is not None:
            corrected_parts.append(custom_match.replacement)
            changes.append(ChangeItem(from_word=custom_match.source, to=custom_match.replacement))
            continue

        corrected_segment, segment_changes = _correct_segment(segment)
        corrected_parts.append(corrected_segment)
        changes.extend(segment_changes)

    corrected_text = "".join(corrected_parts)
    return CorrectResponse(
        original_text=text,
        corrected_text=corrected_text,
        changes=changes,
    )