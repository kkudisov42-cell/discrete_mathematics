from __future__ import annotations

from typing import List


class InputValidationError(ValueError):
    pass


def binom(n: int, k: int) -> int: ...


def combination_to_rank(word: str, alphabet: List[str], k: int) -> int: ...


def parse_alphabet(raw: str) -> List[str]: ...


def parse_positive_int(raw: str, field_name: str, min_value: int = 0) -> int: ...


def rank_to_combination(rank: int, alphabet: List[str], k: int) -> str: ...


def run_mode(mode: str, alphabet: List[str], k: int) -> None: ...


def split_alphabet_tokens(cleaned: str) -> List[str]: ...


def validate_alphabet_tokens(tokens: List[str]) -> None: ...


def validate_combination_word(word: str, alphabet: List[str], k: int) -> List[int]: ...


def main() -> None:
    print("=== Генератор/индексатор сочетаний (0-based, лексикографический порядок) ===")
    try:
        raw_alphabet = input("Введите алфавит (Enter — по умолчанию 'abcdef'): ").strip()
        alphabet = parse_alphabet(raw_alphabet if raw_alphabet else "abcdef")
        n = len(alphabet)
        print(f"Используемый алфавит (n={n}): {''.join(alphabet)}")

        k = parse_positive_int(input("Введите длину сочетания k: "), "k", min_value=1)
        if k > n:
            raise InputValidationError(
                f"Длина сочетания k={k} не может превышать размер алфавита n={n}."
            )

        total = binom(n, k)
        print(f"Всего сочетаний C({n}, {k}) = {total}. Допустимые номера: 0 .. {total - 1}.")

        print("\nВыберите режим:")
        print("  1 — Сочетание (слово) -> номер")
        print("  2 — Номер -> сочетание (слово)")
        mode = input("Режим (1/2): ").strip()

        run_mode(mode, alphabet, k)
    except InputValidationError as err:
        print(f"[Ошибка ввода] {err}")
    except (EOFError, KeyboardInterrupt):
        print("\nВвод прерван пользователем.")


def binom(n: int, k: int) -> int:
    if k < 0 or k > n:
        return 0
    if k == 0 or k == n:
        return 1
    if k > n - k:
        k = n - k

    result = 1
    for i in range(1, k + 1):
        result = result * (n - k + i) // i
    return result


def combination_to_rank(word: str, alphabet: List[str], k: int) -> int:
    n = len(alphabet)
    indices = validate_combination_word(word, alphabet, k)

    rank = 0
    prev = -1
    for j, target_idx in enumerate(indices):
        rem_slots = k - j
        for candidate in range(prev + 1, target_idx):
            rem_after = n - candidate - 1
            if rem_after >= rem_slots - 1:
                rank += binom(rem_after, rem_slots - 1)
        prev = target_idx
    return rank


def parse_alphabet(raw: str) -> List[str]:
    cleaned = raw.strip()
    if not cleaned:
        raise InputValidationError(
            "Алфавит не может быть пустым. Введите хотя бы 2 различных символа, например: abcd"
        )

    tokens = split_alphabet_tokens(cleaned)
    validate_alphabet_tokens(tokens)
    return sorted(set(tokens))


def parse_positive_int(raw: str, field_name: str, min_value: int = 0) -> int:
    text = raw.strip()
    if not text:
        raise InputValidationError(f"Поле '{field_name}' не может быть пустым.")
    try:
        value = int(text)
    except ValueError as exc:
        raise InputValidationError(
            f"Поле '{field_name}' должно быть целым числом. Получено: '{raw}'."
        ) from exc

    if value < min_value:
        raise InputValidationError(
            f"Поле '{field_name}' должно быть не меньше {min_value}. Получено: {value}."
        )
    return value


def rank_to_combination(rank: int, alphabet: List[str], k: int) -> str:
    n = len(alphabet)
    total = binom(n, k)
    if not (0 <= rank < total):
        raise InputValidationError(
            f"Номер сочетания вне допустимого диапазона [0, {total - 1}] "
            f"(для n={n}, k={k} всего C({n},{k})={total} сочетаний). Получено: {rank}."
        )

    result: List[str] = []
    start = 0
    remaining_rank = rank

    for j in range(k):
        slots_left = k - j - 1
        for idx in range(start, n - slots_left):
            count_with_idx = binom(n - idx - 1, slots_left)
            if remaining_rank < count_with_idx:
                result.append(alphabet[idx])
                start = idx + 1
                break
            remaining_rank -= count_with_idx

    return "".join(result)


def run_mode(mode: str, alphabet: List[str], k: int) -> None:
    if mode == "1":
        word = input("Введите сочетание: ")
        rank = combination_to_rank(word, alphabet, k)
        print(f"Номер сочетания: {rank}")
        return

    if mode == "2":
        rank = parse_positive_int(input("Введите номер: "), "номер", min_value=0)
        word = rank_to_combination(rank, alphabet, k)
        print(f"Сочетание: {word}")
        return

    raise InputValidationError(f"Неверный режим '{mode}'. Выберите 1 или 2.")


def split_alphabet_tokens(cleaned: str) -> List[str]:
    if "," in cleaned:
        return [t.strip() for t in cleaned.split(",")]
    if " " in cleaned:
        return cleaned.split()
    return list(cleaned)


def validate_alphabet_tokens(tokens: List[str]) -> None:
    if any(t == "" for t in tokens):
        raise InputValidationError(
            "В алфавите обнаружен пустой элемент (лишняя запятая или разделитель)."
        )
    if any(len(t) != 1 for t in tokens):
        raise InputValidationError(
            "Каждый элемент алфавита должен быть ровно одним символом (например: abcd или a, b, c, d)."
        )
    unique_count = len(set(tokens))
    if unique_count < 2:
        raise InputValidationError(
            f"Алфавит должен содержать минимум 2 различных символа. Получено: {unique_count}."
        )


def validate_combination_word(word: str, alphabet: List[str], k: int) -> List[int]:
    cleaned = word.strip()
    if len(cleaned) != k:
        raise InputValidationError(
            f"Длина сочетания должна быть равна k={k}. Получено {len(cleaned)} символов ('{cleaned}')."
        )

    pos_map = {ch: idx for idx, ch in enumerate(alphabet)}
    indices: List[int] = []
    seen = set()

    for i, ch in enumerate(cleaned):
        if ch not in pos_map:
            allowed = "".join(alphabet)
            raise InputValidationError(
                f"Символ '{ch}' на позиции {i + 1} отсутствует в алфавите [{allowed}]."
            )
        if ch in seen:
            raise InputValidationError(
                f"В сочетании без повторений символ '{ch}' встречается повторно (позиция {i + 1})."
            )
        seen.add(ch)
        indices.append(pos_map[ch])

    if indices != sorted(indices):
        raise InputValidationError(
            f"Сочетание '{cleaned}' должно быть отсортировано в лексикографическом порядке "
            f"согласно алфавиту [{''.join(alphabet)}]."
        )

    return indices


if __name__ == "__main__":
    main()
