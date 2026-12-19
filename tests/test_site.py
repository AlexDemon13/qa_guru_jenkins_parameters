import pytest
from selenium.webdriver.common.by import By

pytestmark = pytest.mark.ui


def test_page_has_title(driver, base_url):
    driver.get(base_url)
    assert driver.title.strip(), "Page title is empty"


def test_page_has_visible_heading(driver, base_url):
    driver.get(base_url)
    headings = driver.find_elements(By.TAG_NAME, "h1")
    assert any(heading.is_displayed() and heading.text.strip() for heading in headings)
