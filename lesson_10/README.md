# Отчёт Allure для UI-тестов

В каталоге lesson_10 находятся объекты страниц и два теста. Калькулятор запускается в Chrome, магазин в Firefox. Нужны Python 3.10+, оба браузера и доступ к учебным сайтам. Для просмотра установите Java и Allure CLI 2.

Команды из корня репозитория в активированном окружении Python

```sh
python -m pip install selenium pytest allure-pytest
python -m pytest lesson_10 --alluredir=allure-results --clean-alluredir
allure serve allure-results
```

Для сохранения HTML-отчёта выполните `allure generate allure-results -o allure-report --clean`, затем `allure open allure-report`. Результаты и отчёт остаются локально.

