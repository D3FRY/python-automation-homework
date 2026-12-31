"""Запуск на учебной БД с таблицей subject или subjects.

Установить python -m pip install pytest sqlalchemy psycopg2-binary
Задать переменную окружения DATABASE_URL со строкой подключения
postgresql+psycopg2://USER:PASSWORD@localhost:5432/DATABASE
Выполнить python -m pytest lesson_09 из корня проекта.
"""

import os
from uuid import uuid4

import pytest
from sqlalchemy import MetaData, Table, create_engine, func, inspect, select


@pytest.fixture
def db():
    url = os.getenv("DATABASE_URL")
    if not url:
        pytest.skip("Для учебной БД задайте DATABASE_URL")
    engine = create_engine(url)
    try:
        with engine.connect() as conn:
            transaction = conn.begin()
            try:
                schema = inspect(conn)
                name = "subjects" if schema.has_table("subjects") else (
                    "subject"
                )
                table = Table(name, MetaData(), autoload_with=conn)
                columns = table.c
                key = columns.get("subject_id", columns.get("id"))
                title = columns.get("subject_title", columns.get("title"))
                if key is None or title is None:
                    pytest.fail("Проверьте структуру таблицы предметов")
                yield conn, table, key, title
            finally:
                transaction.rollback()
    finally:
        engine.dispose()


def add_subject(db):
    conn, table, key, title = db
    label = "QA_" + uuid4().hex[:10]
    values = {title.name: label}
    if key.server_default is None and key.identity is None:
        values[key.name] = (conn.scalar(select(func.max(key))) or 0) + 1
    query = table.insert().values(**values).returning(key)
    return conn.execute(query).scalar_one(), label


def read_title(db, subject_id):
    conn, _, key, title = db
    return conn.scalar(select(title).where(key == subject_id))


def test_add_subject(db):
    subject_id, label = add_subject(db)
    assert read_title(db, subject_id) == label


def test_edit_subject(db):
    conn, table, key, title = db
    subject_id, label = add_subject(db)
    new_label = label + "_v2"
    change = table.update().where(key == subject_id)
    result = conn.execute(change.values({title.name: new_label}))
    assert result.rowcount == 1
    assert read_title(db, subject_id) == new_label


def test_delete_subject(db):
    conn, table, key, _ = db
    subject_id, label = add_subject(db)
    assert read_title(db, subject_id) == label
    result = conn.execute(table.delete().where(key == subject_id))
    assert result.rowcount == 1
    assert conn.scalar(select(key).where(key == subject_id)) is None
