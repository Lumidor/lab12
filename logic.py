"""Логика плана учебных занятий: проверка, добавление, поиск, статус,
удаление и статистика. Модуль не работает с файлами и консолью.

Запись — словарь с ключами id, title, category, amount, completed.
amount — запланированные часы (целое число >= 0).
"""

REQUIRED_KEYS = ("id", "title", "category", "amount", "completed")


def validate_records(records):
    """Проверяет список записей, ничего не изменяя.

    Возвращает список строк с описанием ошибок; пустой список — данные верны.
    Дополнительные ключи в записях допускаются и не проверяются.
    """
    if not isinstance(records, list):
        return ["корень JSON должен быть списком"]

    errors = []
    seen_ids = set()
    for index, record in enumerate(records, start=1):
        prefix = f"запись №{index}"
        if not isinstance(record, dict):
            errors.append(f"{prefix}: запись должна быть словарём")
            continue

        missing = [key for key in REQUIRED_KEYS if key not in record]
        if missing:
            errors.append(f"{prefix}: нет ключей {', '.join(missing)}")
            continue

        record_id = record["id"]
        if type(record_id) is not int or record_id <= 0:
            errors.append(f"{prefix}: id должен быть положительным целым")
        elif record_id in seen_ids:
            errors.append(f"{prefix}: повторяющийся id {record_id}")
        else:
            seen_ids.add(record_id)

        for key in ("title", "category"):
            value = record[key]
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{prefix}: {key} должно быть непустой строкой")

        amount = record["amount"]
        if type(amount) is not int or amount < 0:
            errors.append(f"{prefix}: amount должен быть целым числом >= 0")

        if type(record["completed"]) is not bool:
            errors.append(f"{prefix}: completed должно быть true или false")

    return errors
