import os
import time
import uuid
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

APP_URL = os.getenv("APP_URL", "http://127.0.0.1:8088")
REMOTE_URL = os.getenv("SELENIUM_REMOTE_URL", "http://127.0.0.1:4444/wd/hub")


def main():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1440,1000")

    driver = webdriver.Remote(command_executor=REMOTE_URL, options=options)
    wait = WebDriverWait(driver, 30)

    try:
        driver.get(APP_URL)
        wait.until(EC.visibility_of_element_located((By.TAG_NAME, "h1")))
        assert "StudentHub" in driver.title, f"Unexpected page title: {driver.title}"
        assert "Dashboard" in driver.find_element(By.TAG_NAME, "h1").text

        email = f"selenium-{uuid.uuid4().hex[:10]}@example.com"
        driver.find_element(By.ID, "add-student-top").click()
        wait.until(EC.visibility_of_element_located((By.ID, "student-form")))
        driver.find_element(By.ID, "student-name").send_keys("Selenium Demo Student")
        driver.find_element(By.ID, "student-email").send_keys(email)
        driver.find_element(By.ID, "student-course").send_keys("DevOps Testing")
        driver.find_element(By.ID, "save-student").click()

        wait.until(EC.text_to_be_present_in_element((By.ID, "student-table-body"), email))
        print("SELENIUM TEST PASSED: dashboard loaded and a student record was created.")
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
