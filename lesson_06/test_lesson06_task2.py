"""Проверка двух сессий GitFlic.

Перед pytest задайте для N = 1 и 2 переменные GITFLIC_USER_N_COOKIES
(JSON-массив cookie действующей сессии) и GITFLIC_USER_N_PROFILE_URL
(полный URL профиля на https://gitflic.ru). Значения храните локально.
"""

import json
import os
from urllib.parse import urlsplit

import pytest
from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait


def account(number):
    prefix = f"GITFLIC_USER_{number}_"
    data = os.getenv(prefix + "COOKIES")
    profile = os.getenv(prefix + "PROFILE_URL")
    if not data or not profile:
        pytest.skip(f"Задайте {prefix}COOKIES и {prefix}PROFILE_URL")
    url = urlsplit(profile)
    if url.scheme != "https" or url.netloc != "gitflic.ru" or not url.path:
        pytest.fail("Укажите HTTPS-ссылку на профиль GitFlic")
    cookies = json.loads(data)
    if not isinstance(cookies, list) or not cookies:
        pytest.fail("Ожидается непустой массив cookie")
    return cookies, profile


def open_profile(driver, cookies, profile):
    driver.get("https://gitflic.ru/")
    allowed = {"name", "value", "path", "secure", "httpOnly"}
    for item in cookies:
        driver.add_cookie({k: v for k, v in item.items() if k in allowed})
    driver.refresh()
    for item in cookies:
        current = driver.get_cookie(item["name"])
        if not current or current["value"] != item["value"]:
            pytest.fail("Cookie не применены или сессия истекла")
    driver.get(profile)
    expected = profile.rstrip("/")
    WebDriverWait(driver, 20).until(
        lambda d: d.current_url.rstrip("/") == expected
    )
    return driver.current_url.rstrip("/")


def test_session_storage_auth():
    first, second = account(1), account(2)
    assert first[0] != second[0], "Нужны две разные сессии"
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    with webdriver.Chrome(options=options) as driver:
        first_url = open_profile(driver, *first)
        driver.delete_all_cookies()
        assert not driver.get_cookies()
        second_url = open_profile(driver, *second)
        assert first_url != second_url
