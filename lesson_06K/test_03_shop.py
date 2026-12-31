from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def test_shop():
    with webdriver.Firefox() as driver:
        driver.get("https://www.saucedemo.com/")
        wait = WebDriverWait(driver, 15)

        def control(name):
            return wait.until(EC.element_to_be_clickable((By.ID, name)))

        control("user-name").send_keys("standard_user")
        control("password").send_keys("secret_sauce")
        control("login-button").click()
        for item in ("backpack", "bolt-t-shirt", "onesie"):
            control(f"add-to-cart-sauce-labs-{item}").click()
        basket = (By.CLASS_NAME, "shopping_cart_link")
        wait.until(EC.element_to_be_clickable(basket)).click()
        control("checkout").click()
        control("first-name").send_keys("Andrey")
        control("last-name").send_keys("Lapin")
        control("postal-code").send_keys("101000")
        control("continue").click()
        total = wait.until(EC.visibility_of_element_located(
            (By.CLASS_NAME, "summary_total_label")
        )).text
    assert total == "Total: $58.29"
