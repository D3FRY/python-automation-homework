import allure
from selenium import webdriver

from pages import Calculator, CartPage, CheckoutPage, InventoryPage, LoginPage


@allure.title("Сложение с задержкой")
@allure.description("Проверка результата 7 + 8 через 45 секунд в Chrome.")
@allure.feature("Калькулятор")
@allure.severity(allure.severity_level.CRITICAL)
def test_calculator() -> None:
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,1100")
    with webdriver.Chrome(options=options) as driver:
        with allure.step("Открыть калькулятор и задать задержку 45 секунд"):
            calculator = Calculator(driver)
            calculator.open()
            calculator.set_delay(45)
        with allure.step("Набрать выражение 7 + 8 и дождаться результата"):
            for key in ("7", "+", "8", "="):
                calculator.press(key)
            value = calculator.result(timeout=60)
    with allure.step("Проверить сумму на дисплее"):
        assert value == "15"


@allure.title("Итоговая сумма заказа")
@allure.description("Проверка трёх товаров и суммы с налогом в Firefox.")
@allure.feature("Магазин")
@allure.severity(allure.severity_level.CRITICAL)
def test_purchase() -> None:
    products = [
        "Sauce Labs Backpack",
        "Sauce Labs Bolt T-Shirt",
        "Sauce Labs Onesie",
    ]
    with webdriver.Firefox() as driver:
        with allure.step("Войти в магазин как стандартный пользователь"):
            login = LoginPage(driver)
            login.open()
            login.login("standard_user", "secret_sauce")
        with allure.step("Добавить три товара и открыть корзину"):
            inventory = InventoryPage(driver)
            for product in products:
                inventory.add(product)
            inventory.open_cart()
        with allure.step("Сверить состав корзины с выбранными товарами"):
            cart = CartPage(driver)
            assert sorted(cart.items()) == sorted(products)
        with allure.step("Оформить заказ и прочитать сумму"):
            cart.checkout()
            checkout = CheckoutPage(driver)
            checkout.fill("Andrey", "Lapin", "101000")
            total = checkout.total()
    with allure.step("Проверить итоговую стоимость"):
        assert total == "$58.29"
