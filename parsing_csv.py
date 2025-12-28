import csv
import logging
import os

import psycopg2
from dotenv import load_dotenv
from psycopg2 import sql


load_dotenv(dotenv_path='DB.env')
logging.basicConfig(level=logging.INFO, filename="log.log", filemode="w")


def get_db_connection():
    try:
        return psycopg2.connect(
            host=os.getenv('DB_HOST'),
            database=os.getenv('DB_NAME'),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD'),
            port=os.getenv('DB_PORT', '5432')
        )
    except Exception as e:
        logging.error(f"Ошибка подключения к БД: {e}")
        raise


def parse_drilling_blocks(file_path):
    """Парсинг файла Блоки бурения.csv"""
    with open(file_path, 'r', encoding='Macintosh') as f:
        reader = csv.DictReader(f)
        return [row for row in reader]


def parse_drilling_rigs(file_path):
    """Парсинг файла Буровые станки.csv"""
    with open(file_path, 'r', encoding='Macintosh') as f:
        reader = csv.DictReader(f)
        return [row for row in reader]


def parse_planned_holes(file_path):
    """Парсинг файла Проектные скважины.csv"""
    with open(file_path, 'r', encoding='Macintosh') as f:
        reader = csv.DictReader(f)
        return [row for row in reader]


def parse_actual_holes(file_path):
    """Парсинг файла Фактические скважины.csv"""
    with open(file_path, 'r', encoding='Macintosh') as f:
        reader = csv.DictReader(f)
        return [row for row in reader]


def clean_data(row):
    """Очистка и преобразование данных"""
    cleaned = {}
    for key, value in row.items():
        if value == '':
            cleaned[key] = None
        elif value.lower() in ('true', 't', 'да', 'yes'):
            cleaned[key] = True
        elif value.lower() in ('false', 'f', 'нет', 'no'):
            cleaned[key] = False
        else:
            cleaned[key] = value
    return cleaned


def insert_data(conn, table_name, data):
    if not data:
        logging.warning(f"Нет данных для вставки в таблицу {table_name}")
        return

    cleaned_data = [clean_data(row) for row in data]

    # Cписок колонок из первого элемента данных
    columns = cleaned_data[0].keys()

    query = sql.SQL("INSERT INTO {} ({}) VALUES ({})").format(
        sql.Identifier(table_name),
        sql.SQL(', ').join(map(sql.Identifier, columns)),
        sql.SQL(', ').join(sql.Placeholder() * len(columns))
    )

    with conn.cursor() as cur:
        logging.info(f"len data: {len(cleaned_data)}")
        values = [tuple(row.values()) for row in cleaned_data]

        cur.executemany(query, values)
        conn.commit()


def main():
    blocks_data = parse_drilling_blocks('Блоки бурения.csv')
    rigs_data = parse_drilling_rigs('Буровые станки.csv')
    planned_holes_data = parse_planned_holes('Проектные скважины.csv')
    actual_holes_data = parse_actual_holes('Фактические скважины.csv')

    conn = None

    try:
        conn = get_db_connection()

        insert_data(conn, 'DrillingBlocks', blocks_data)
        insert_data(conn, 'DrillingRigs', rigs_data)
        insert_data(conn, 'PlannedHoles', planned_holes_data)
        insert_data(conn, 'ActualHoles', actual_holes_data)

        logging.info("Successfully saved all data to database")

    except Exception as e:
        logging.error(f"Database error: {e}")
        if conn:
            conn.rollback()
    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    main()