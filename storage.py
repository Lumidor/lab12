"""Чтение и запись data.json. Здесь нет консольных диалогов."""

import json
import os
import tempfile

from logic import validate_records


class StorageError(Exception):
    """Файл существует, но его нельзя использовать (кодировка, JSON, структура)."""


def load_records(path):
    """Загружает и полностью проверяет список записей из JSON (UTF-8).

    Возвращает список записей. Если файла нет — бросает FileNotFoundError
    (вызывающий код решает, начинать ли с пустого списка). Если файл повреждён,
    в неверной кодировке или с неверной структурой — бросает StorageError
    с понятной причиной. Файл при этом никогда не изменяется.
    """
    with open(path, "rb") as file:
        raw = file.read()

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as error:
        raise StorageError(f"файл не в кодировке UTF-8: {error}") from error

    try:
        records = json.loads(text)
    except json.JSONDecodeError as error:
        raise StorageError(f"повреждённый JSON: {error}") from error

    errors = validate_records(records)
    if errors:
        raise StorageError("неверная структура данных: " + "; ".join(errors))
    return records


def save_records(path, records):
    """Записывает список в JSON (UTF-8, кириллица без экранирования).

    Запись атомарная: сначала временный файл рядом, затем замена, поэтому при
    ошибке старый файл остаётся целым. Возвращает True при успехе.
    При ошибке записи бросает OSError.
    """
    directory = os.path.dirname(os.path.abspath(path))
    fd, temp_path = tempfile.mkstemp(dir=directory, prefix=".data-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as file:
            json.dump(records, file, ensure_ascii=False, indent=2)
            file.write("\n")
        os.replace(temp_path, path)
    except BaseException:
        try:
            os.unlink(temp_path)
        except OSError:
            pass
        raise
    return True
