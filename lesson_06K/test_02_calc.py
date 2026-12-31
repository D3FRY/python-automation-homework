from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def test_calculator():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,1100")
    with webdriver.Chrome(options=options) as driver:
        driver.get(
            "https://bonigarcia.dev/selenium-webdriver-java/"
            "slow-calculator.html"
        )
        wait = WebDriverWait(driver, 60)
        delay = wait.until(EC.element_to_be_clickable((By.ID, "delay")))
        delay.clear()
        delay.send_keys("45")
        for key in ("7", "+", "8", "="):
            locator = (By.XPATH, f"//span[normalize-space()='{key}']")
            wait.until(EC.element_to_be_clickable(locator)).click()
        screen = (By.CSS_SELECTOR, ".screen")
        wait.until(EC.text_to_be_present_in_element(screen, "15"))
        assert driver.find_element(*screen).text == "15"
