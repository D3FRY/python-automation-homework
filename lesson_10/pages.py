from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class Page:
    def __init__(self, driver: WebDriver) -> None:
        """Сохранить драйвер текущей сессии и настроить ожидание."""
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)

    def control(self, name: str) -> WebElement:
        """Найти доступный элемент по идентификатору."""
        return self.wait.until(EC.element_to_be_clickable((By.ID, name)))


class Calculator(Page):
    def open(self) -> None:
        """Открыть калькулятор с настраиваемой задержкой."""
        self.driver.get(
            "https://bonigarcia.dev/selenium-webdriver-java/"
            "slow-calculator.html"
        )

    def set_delay(self, seconds: int) -> None:
        """Заменить интервал ожидания в секундах."""
        field = self.control("delay")
        field.clear()
        field.send_keys(str(seconds))

    def press(self, key: str) -> None:
        """Нажать клавишу с заданной подписью."""
        target = (By.XPATH, f"//span[normalize-space()='{key}']")
        self.wait.until(EC.element_to_be_clickable(target)).click()

    def result(self, timeout: int) -> str:
        """Дождаться окончания расчёта и прочитать дисплей."""
        screen = (By.CLASS_NAME, "screen")
        wait = WebDriverWait(self.driver, timeout)
        wait.until(EC.invisibility_of_element_located((By.ID, "spinner")))
        return wait.until(EC.visibility_of_element_located(screen)).text


class LoginPage(Page):
    def open(self) -> None:
        """Открыть страницу авторизации магазина."""
        self.driver.get("https://www.saucedemo.com/")

    def login(self, user: str, password: str) -> None:
        """Заполнить форму и войти."""
        self.control("user-name").send_keys(user)
        self.control("password").send_keys(password)
        self.control("login-button").click()


class InventoryPage(Page):
    def add(self, product: str) -> None:
        """Добавить товар по его названию."""
        slug = product.lower().replace(" ", "-")
        self.control(f"add-to-cart-{slug}").click()

    def open_cart(self) -> None:
        """Перейти в корзину из каталога."""
        target = (By.CLASS_NAME, "shopping_cart_link")
        self.wait.until(EC.element_to_be_clickable(target)).click()


class CartPage(Page):
    def items(self) -> list[str]:
        """Вернуть названия всех товаров в корзине."""
        locator = (By.CLASS_NAME, "inventory_item_name")
        items = self.wait.until(EC.visibility_of_all_elements_located(locator))
        return [item.text for item in items]

    def checkout(self) -> None:
        """Перейти к оформлению заказа."""
        self.control("checkout").click()


class CheckoutPage(Page):
    def fill(self, first: str, last: str, postal_code: str) -> None:
        """Ввести данные покупателя и открыть сводку заказа."""
        self.control("first-name").send_keys(first)
        self.control("last-name").send_keys(last)
        self.control("postal-code").send_keys(postal_code)
        self.control("continue").click()

    def total(self) -> str:
        """Прочитать итоговую сумму с учётом налога."""
        locator = (By.CLASS_NAME, "summary_total_label")
        label = self.wait.until(EC.visibility_of_element_located(locator))
        return label.text.removeprefix("Total: ").strip()
