"""Консольное меню: план учебных занятий (вариант 1)."""

import sys
from pathlib import Path

import logic
import storage

DATA_PATH = Path(__file__).resolve().with_name("data.json")
UNIT = "ч"

MENU = """
=== План учебных занятий ===
1. Показать записи
2. Добавить запись
3. Найти записи
4. Изменить статус
5. Удалить запись
6. Показать статистику
7. Сохранить данные
8. Выйти"""


def format_record(record):
    status = "выполнено" if record["completed"] else "не выполнено"
    return (
        f"ID {record['id']} | {record['title']} | {record['category']} | "
        f"{record['amount']} {UNIT} | {status}"
    )


def print_records(records):
    if not records:
        print("Нет записей")
        return
    for record in sorted(records, key=lambda item: item["id"]):
        print(format_record(record))


def ask_id():
    """Спрашивает ID; возвращает int или None, если ввод не число."""
    text = input("Введите ID: ").strip()
    if text.isascii() and text.isdigit():
        return int(text)
    print("ID должен быть целым положительным числом.")
    return None


def show_records(records):
    print_records(records)


def add_record(records):
    while True:
        title = input("Название: ").strip()
        if title:
            break
        print("Название не должно быть пустым. Повторите ввод.")
    while True:
        category = input("Категория: ").strip()
        if category:
            break
        print("Категория не должна быть пустой. Повторите ввод.")
    while True:
        try:
            amount = logic.parse_amount(input(f"Запланированные часы ({UNIT}): "))
            break
        except ValueError as error:
            print(f"Ошибка: {error}. Повторите ввод.")
    record = logic.add_record(records, title, category, amount)
    print(f"Запись добавлена: {format_record(record)}")


def find_records(records):
    query = input("Часть названия: ")
    try:
        found = logic.find_records(records, query)
    except ValueError as error:
        print(f"Ошибка: {error}.")
        return
    if found:
        print_records(found)
    else:
        print("Ничего не найдено.")


def change_status(records):
    record_id = ask_id()
    if record_id is None:
        return
    record = logic.get_record(records, record_id)
    if record is None:
        print(f"Запись с ID {record_id} не найдена. Данные не изменены.")
        return
    print(format_record(record))
    while True:
        answer = input("Новый статус (1 — выполнено, 2 — не выполнено): ").strip()
        if answer in ("1", "2"):
            break
        print("Введите 1 или 2.")
    logic.set_completed(records, record_id, answer == "1")
    print("Статус изменён.")


def delete_record(records):
    record_id = ask_id()
    if record_id is None:
        return
    if logic.get_record(records, record_id) is None:
        print(f"Запись с ID {record_id} не найдена. Список не изменён.")
        return
    answer = input(f"Удалить запись {record_id}? Введите «да» для подтверждения: ")
    if answer.strip().casefold() == "да":
        logic.delete_record(records, record_id)
        print("Запись удалена.")
    else:
        print("Удаление отменено.")


def show_statistics(records):
    stats = logic.statistics(records)
    print(f"Всего записей: {stats['total']}")
    print(f"Выполнено: {stats['completed']}")
    print(f"Не выполнено: {stats['not_completed']}")
    print(f"Сумма часов: {stats['total_amount']} {UNIT}")
    print("По категориям:")
    if not stats["by_category"]:
        print("  (нет категорий)")
    for name, total in stats["by_category"].items():
        print(f"  {name}: {total} {UNIT}")


def save_data(records):
    """Сохраняет данные; возвращает True только после успешной записи."""
    try:
        storage.save_records(DATA_PATH, records)
    except OSError as error:
        print(f"Не удалось сохранить данные: {error}")
        return False
    print("Данные сохранены.")
    return True


def exit_program(records):
    """Возвращает True, если программу можно завершать."""
    while True:
        answer = input("Сохранить текущие данные? (да/нет): ").strip().casefold()
        if answer == "да":
            return save_data(records)
        if answer == "нет":
            return True
        print("Введите «да» или «нет».")


def load_initial():
    """Загружает данные. Возвращает список или None, если запуск надо прервать."""
    try:
        records = storage.load_records(DATA_PATH)
    except FileNotFoundError:
        print("Файл data.json не найден, начинаем с пустого списка.")
        return []
    except storage.StorageError as error:
        print(f"Ошибка во входном файле data.json: {error}")
        print("Запуск прекращён, файл не изменён.")
        return None
    except OSError as error:
        print(f"Не удалось прочитать data.json: {error}")
        print("Запуск прекращён, файл не изменён.")
        return None
    print(f"Загружено записей: {len(records)}")
    return records


ACTIONS = {
    "1": show_records,
    "2": add_record,
    "3": find_records,
    "4": change_status,
    "5": delete_record,
    "6": show_statistics,
    "7": save_data,
}


def main():
    records = load_initial()
    if records is None:
        return 1
    try:
        while True:
            print(MENU)
            choice = input("Выберите пункт: ").strip()
            if choice == "8":
                if exit_program(records):
                    print("До свидания!")
                    return 0
            elif choice in ACTIONS:
                ACTIONS[choice](records)
            else:
                print("Неизвестная команда. Выберите пункт от 1 до 8.")
    except (EOFError, KeyboardInterrupt):
        print("\nВвод прерван, выход без сохранения.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
