from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def test_dynamic_loading(tmp_path):
    """Проверить результат динамической загрузки и сохранить снимок."""
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,900")
    with webdriver.Chrome(options=options) as driver:
        driver.get("https://the-internet.herokuapp.com/dynamic_loading/2")
        wait = WebDriverWait(driver, 30)
        start = (By.CSS_SELECTOR, "#start button")
        wait.until(EC.element_to_be_clickable(start)).click()
        result = (By.CSS_SELECTOR, "#finish h4")
        wait.until(EC.visibility_of_element_located(result))
        wait.until(EC.text_to_be_present_in_element(result, "Hello World!"))
        screenshot = tmp_path / "dynamic_loading.png"
        assert driver.save_screenshot(str(screenshot))
        assert driver.find_element(*result).text == "Hello World!"
