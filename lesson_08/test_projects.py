"""Тесты YouGile для отдельной учебной компании.

Установить python -m pip install pytest requests
Передать ключ API в YOUGILE_TOKEN без префикса Bearer.
Нужны права создания, изменения и удаления тестовых проектов.
Из корня выполнить python -m pytest lesson_08
"""

import os
from uuid import UUID, uuid4

import pytest
import requests


PROJECTS = "https://ru.yougile.com/api-v2/projects"


@pytest.fixture
def api():
    token = os.getenv("YOUGILE_TOKEN")
    if not token:
        pytest.skip("Задайте YOUGILE_TOKEN для тестовой компании")
    with requests.Session() as session:
        session.headers.update({"Authorization": f"Bearer {token}"})
        yield session


@pytest.fixture
def project(api):
    title = f"QA-{uuid4().hex[:12]}"
    response = api.post(PROJECTS, json={"title": title}, timeout=20)
    response.raise_for_status()
    project_id = str(UUID(response.json()["id"]))
    url = f"{PROJECTS}/{project_id}"
    try:
        assert response.status_code == 201
        yield url, title, project_id
    finally:
        cleanup = api.put(url, json={"deleted": True}, timeout=20)
        assert cleanup.status_code == 200
        assert cleanup.json()["id"] == project_id


def test_create_project(api, project):
    url, title, project_id = project
    created = api.get(url, timeout=20)
    assert created.status_code == 200
    assert created.json()["id"] == project_id
    assert created.json()["title"] == title


def test_update_project(api, project):
    url, title, project_id = project
    updated = title + "-new"
    result = api.put(url, json={"title": updated}, timeout=20)
    assert result.status_code == 200
    assert result.json()["id"] == project_id
    check = api.get(url, timeout=20)
    assert check.status_code == 200
    assert check.json()["title"] == updated


def test_get_project(api, project):
    url, title, project_id = project
    result = api.get(url, timeout=20)
    assert result.status_code == 200
    data = result.json()
    assert data["id"] == project_id
    assert data["title"] == title
    assert not data.get("deleted", False)


@pytest.mark.parametrize("method", ["POST", "PUT", "GET"])
def test_missing_authorization(method):
    url = PROJECTS if method == "POST" else f"{PROJECTS}/{uuid4()}"
    body = None if method == "GET" else {"title": "QA-test"}
    result = requests.request(method, url, json=body, timeout=20)
    assert result.status_code == 401
    assert result.json()["message"] == "Unauthorized"
