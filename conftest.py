import os
import re
from pathlib import Path
from urllib.parse import urlsplit

import pytest


def pytest_addoption(parser):
    group = parser.getgroup("qa")
    group.addoption("--environment", choices=("dev", "stage", "prod"))
    group.addoption("--base-url", help="HTTP(S) URL of the page under test")
    group.addoption("--selenoid-url", help="Remote WebDriver endpoint, including /wd/hub")
    group.addoption("--browser", choices=("chrome", "firefox"))
    group.addoption("--browser-version", help="Browser version as listed in Selenoid")
    group.addoption("--headless", choices=("true", "false"))
    group.addoption("--resolution", help="Browser size as WIDTHxHEIGHT")


def setting(config, option, env_var, default=""):
    cli_value = config.getoption(option)
    if cli_value is not None:
        return cli_value
    return os.getenv(env_var, default).strip()


@pytest.fixture(scope="session")
def environment(pytestconfig):
    value = setting(pytestconfig, "--environment", "ENVIRONMENT", "dev")
    if value not in {"dev", "stage", "prod"}:
        raise pytest.UsageError("ENVIRONMENT must be dev, stage or prod")
    return value


def http_url(value, label):
    parsed = urlsplit(value)
    if (
        parsed.scheme not in {"http", "https"} or not parsed.hostname
        or parsed.username is not None or parsed.password is not None
    ):
        raise pytest.UsageError(f"{label} must be an HTTP(S) URL without credentials")
    return value


@pytest.fixture(scope="session")
def base_url(pytestconfig):
    value = setting(pytestconfig, "--base-url", "BASE_URL", "https://example.org/")
    return http_url(value, "BASE_URL")


@pytest.fixture(scope="session")
def browser_settings(pytestconfig):
    browser = setting(pytestconfig, "--browser", "BROWSER", "chrome")
    version = setting(pytestconfig, "--browser-version", "BROWSER_VERSION")
    headless = setting(pytestconfig, "--headless", "HEADLESS", "true").lower()
    resolution = setting(pytestconfig, "--resolution", "RESOLUTION", "1280x800")
    remote_url = setting(pytestconfig, "--selenoid-url", "SELENOID_URL")
    if browser not in {"chrome", "firefox"} or headless not in {"true", "false"}:
        raise pytest.UsageError("Choose chrome/firefox and headless true/false")
    if not re.fullmatch(r"[1-9][0-9]{2,3}x[1-9][0-9]{2,3}", resolution):
        raise pytest.UsageError("RESOLUTION must be WIDTHxHEIGHT, e.g. 1280x800")
    if remote_url:
        http_url(remote_url, "SELENOID_URL")
    print(f"browser={browser}, version={version or 'default'}, "
          f"headless={headless}, resolution={resolution}, remote={bool(remote_url)}")
    return browser, version, headless == "true", resolution, remote_url


def remote_credentials(remote_url):
    env_file = Path(os.getenv("SELENOID_ENV_FILE", Path(__file__).with_name(".env")))
    if not env_file.is_file():
        return None, None

    from dotenv import dotenv_values

    values = dotenv_values(env_file, interpolate=False)
    login = values.get("SELENOID_LOGIN")
    password = values.get("SELENOID_PASSWORD")
    if not login and not password:
        return None, None
    if not login or not password:
        raise pytest.UsageError("Set both SELENOID_LOGIN and SELENOID_PASSWORD in .env")
    if not remote_url.startswith("https://") or remote_url != values.get("SELENOID_AUTH_URL"):
        raise pytest.UsageError("SELENOID_URL must match the HTTPS SELENOID_AUTH_URL in .env")
    return login, password


@pytest.fixture(scope="session")
def driver(browser_settings):
    from selenium import webdriver
    from selenium.webdriver.remote.client_config import ClientConfig

    browser, version, headless, resolution, remote_url = browser_settings
    driver_class, options_class = {
        "chrome": (webdriver.Chrome, webdriver.ChromeOptions),
        "firefox": (webdriver.Firefox, webdriver.FirefoxOptions),
    }[browser]
    options = options_class()
    if headless:
        options.add_argument("--headless" if browser == "chrome" else "-headless")
    if version:
        options.browser_version = version

    if remote_url:
        login, password = remote_credentials(remote_url)
        options.set_capability("selenoid:options", {"screenResolution": f"{resolution}x24"})
        client_config = ClientConfig(remote_url, username=login, password=password, timeout=90)
        browser_driver = webdriver.Remote(
            command_executor=remote_url, options=options, client_config=client_config
        )
    else:
        browser_driver = driver_class(options=options)

    try:
        width, height = (int(value) for value in resolution.split("x"))
        browser_driver.set_window_size(width, height)
        browser_driver.set_page_load_timeout(30)
        yield browser_driver
    finally:
        browser_driver.quit()
