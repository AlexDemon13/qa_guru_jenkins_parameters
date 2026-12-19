# Параметризация Jenkins и pytest

## Локальный запуск

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

ENVIRONMENT=stage pytest . -s -m 'not ui'
pytest . -s -m 'not ui' --environment=stage
ENVIRONMENT=dev pytest . -s -m 'not ui' --environment=stage
pytest . -s --environment=stage --browser=chrome --headless=true --resolution=1280x800
```

В первых трёх командах в консоли должно быть `environment=stage`. Явный аргумент pytest имеет приоритет над переменной окружения. Без `-m 'not ui'` выполняются также проверки веб-страницы. По умолчанию для них используется example.org. Для другого сайта передайте URL страницы с непустыми `title` и видимым `h1`.

Для Selenoid скопируйте `.env.example` в `.env`. Заполните `SELENOID_AUTH_URL` полным HTTPS-адресом учебного Selenoid с `/wd/hub`, затем добавьте логин и пароль. Передайте этот же адрес в `--selenoid-url`. Версию берите из списка браузеров Selenoid для выбранного браузера. Если поле версии пустое, Selenoid выберет свою версию по умолчанию.

```bash
pytest . -s --environment=stage --base-url=https://example.org/ \
  --selenoid-url=https://your-selenoid.example/wd/hub \
  --browser=firefox --headless=false --resolution=1440x900
```

## Две сборки Jenkins

Создайте два задания типа **Pipeline**. Для каждого выберите **Pipeline script from SCM → Git**, укажите адрес этого репозитория и ветку `*/main`.

| Имя задания | Script Path | Параметры |
| --- | --- | --- |
| `alexdemon13_python_properties_no_test` | `Jenkinsfile.parameters` | Список `ENVIRONMENT`, поле `RUN_LABEL`, чекбокс `SHOW_DETAILS` |
| `alexdemon13_python_properties_simple_tests` | `Jenkinsfile` | Списки `ENVIRONMENT`, `BROWSER`, `RESOLUTION`. Поля `BASE_URL`, `SELENOID_URL`, `BROWSER_VERSION`. Чекбокс `HEADLESS` |

Для второй сборки добавьте содержимое заполненного `.env` в Jenkins как **Credentials → Secret file** с ID `qa-guru-selenoid-dotenv`. Pipeline временно передаст pytest путь к этому файлу. Агенту нужен label `python`, доступ к Selenoid и возможность установить зависимости.

Первый запуск регистрирует параметры из Jenkinsfile. В тестовой сборке он остановится на запросе `SELENOID_URL`, если адрес ещё не задан. После этого откройте **Build with Parameters**.

1. В первой сборке задайте `stage`, `smoke-check`, включите `SHOW_DETAILS`. В следующем прогоне выберите `dev`, `regression-check` и снимите галочку. Сравните **Console Output**.
2. Во второй сборке укажите URL Selenoid и запустите `stage / chrome / 1280x800 / HEADLESS=true`. В **Console Output** проверьте параметры, в **Test Result** ожидаются три теста. Для второго прогона смените браузер или выберите другое разрешение и снимите `HEADLESS`. При смене браузера перепроверьте версию.
