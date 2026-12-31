import platform

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def test_form():
    fields = {
        "first-name": "Иван",
        "last-name": "Петров",
        "address": "Ленина, 55-3",
        "e-mail": "test@skypro.com",
        "phone": "+7985899998787",
        "city": "Москва",
        "country": "Россия",
        "job-position": "QA",
        "company": "SkyPro",
    }
    browser = webdriver.Safari if platform.system() == "Darwin" else (
        webdriver.Edge
    )
    with browser() as driver:
        driver.get(
            "https://bonigarcia.dev/selenium-webdriver-java/"
            "data-types.html"
        )
        wait = WebDriverWait(driver, 15)
        for name, value in fields.items():
            field = wait.until(EC.element_to_be_clickable((By.NAME, name)))
            field.send_keys(value)
        driver.find_element(By.NAME, "zip-code").clear()
        driver.find_element(By.CSS_SELECTOR, "button[type=submit]").click()
        for name in [*fields, "zip-code"]:
            result = wait.until(EC.visibility_of_element_located(
                (By.ID, name)
            ))
            color = "danger" if name == "zip-code" else "success"
            assert f"alert-{color}" in result.get_attribute("class").split()
