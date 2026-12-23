from selenium import webdriver
from selenium.webdriver.common.by import By


def test_form_submission():
    driver = webdriver.Chrome()
    driver.get("https://httpbin.qa-territory.online/forms/post")
    form_url = driver.current_url

    driver.find_element(By.NAME, "custname").send_keys("Андрей")
    driver.find_element(
        By.XPATH, "//button[normalize-space()='Submit']"
    ).click()

    assert driver.current_url != form_url
    assert "/forms/post/submitted" in driver.current_url

    driver.quit()
