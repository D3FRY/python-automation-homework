import json
import os
from urllib.parse import urlparse

from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait


GITFLIC_HOME_URL = "https://gitflic.ru/"
COOKIE_FIELDS = {
    "name",
    "value",
    "path",
    "domain",
    "secure",
    "httpOnly",
    "expiry",
    "sameSite",
}


def _load_cookies(environment_name):
    raw_cookies = os.getenv(environment_name)
    if not raw_cookies:
        raise RuntimeError(
            f"Set {environment_name} to a JSON array of cookies from a real account."
        )

    cookies = json.loads(raw_cookies)
    if not isinstance(cookies, list) or not cookies:
        raise ValueError(f"{environment_name} must be a non-empty JSON array.")

    for cookie in cookies:
        if (
            not isinstance(cookie, dict)
            or not cookie.get("name")
            or "value" not in cookie
        ):
            raise ValueError(
                f"Every cookie in {environment_name} needs a name and value."
            )

    return cookies


def _load_profile_url(environment_name):
    profile_url = os.getenv(environment_name)
    if not profile_url:
        raise RuntimeError(f"Set {environment_name} to the account profile URL.")

    parsed_url = urlparse(profile_url)
    hostname = (parsed_url.hostname or "").lower()
    if parsed_url.scheme != "https" or not (
        hostname == "gitflic.ru" or hostname.endswith(".gitflic.ru")
    ):
        raise ValueError("Profile URLs must use HTTPS on gitflic.ru.")

    return profile_url


def _install_cookies_and_refresh(driver, cookies):
    driver.get(GITFLIC_HOME_URL)
    for cookie in cookies:
        cookie_domain = (cookie.get("domain") or "gitflic.ru")
        cookie_domain = cookie_domain.lstrip(".").lower()
        if cookie_domain != "gitflic.ru" and not cookie_domain.endswith(
            ".gitflic.ru"
        ):
            raise ValueError("Only gitflic.ru cookies can be installed.")

        driver.add_cookie(
            {key: value for key, value in cookie.items() if key in COOKIE_FIELDS}
        )

    driver.refresh()
    WebDriverWait(driver, 10).until(
        lambda browser: browser.execute_script("return document.readyState")
        == "complete"
    )

    applied_cookies = {
        (cookie["name"], cookie["value"])
        for cookie in driver.get_cookies()
    }
    expected_cookies = {
        (cookie["name"], cookie["value"]) for cookie in cookies
    }
    assert expected_cookies <= applied_cookies, (
        "The account cookies were not applied."
    )


def test_session_cookie_auth_switches_between_users():
    user_1_cookies = _load_cookies("GITFLIC_USER_1_COOKIES")
    user_2_cookies = _load_cookies("GITFLIC_USER_2_COOKIES")
    user_1_profile = _load_profile_url("GITFLIC_USER_1_PROFILE_URL")
    user_2_profile = _load_profile_url("GITFLIC_USER_2_PROFILE_URL")

    driver = webdriver.Chrome()
    try:
        _install_cookies_and_refresh(driver, user_1_cookies)
        driver.get(user_1_profile)
        user_1_url = driver.current_url

        driver.delete_all_cookies()
        assert driver.get_cookies() == []

        _install_cookies_and_refresh(driver, user_2_cookies)
        driver.get(user_2_profile)
        user_2_url = driver.current_url

        assert user_1_url != user_2_url
    finally:
        driver.quit()
