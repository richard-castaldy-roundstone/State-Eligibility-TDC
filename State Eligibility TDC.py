from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.firefox import GeckoDriverManager
import time as time_module
from dotenv import load_dotenv
import os
import yagmail
import traceback
load_dotenv()
APP_USERNAME = os.getenv("APP_USERNAME")
APP_PASSWORD2 = os.getenv("APP_PASSWORD")
EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
RECIPIENT_EMAIL = os.getenv("EMAIL_USERNAME")
def force_click_checkbox(driver, value):
    try:
        checkbox = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, f"input.MultiSampleIdCheckbox[value='{value}']"))
        )
        label = checkbox.find_element(By.XPATH, "./ancestor::label")
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", label)
        driver.execute_script("arguments[0].click();", label)
    except Exception as e:
        print(f"Failed to click checkbox for '{value}': {e}")
        raise
def click_all_states_checkbox(driver, all_value):
    try:
        checkbox = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, f"input.MultiSampleIdCheckbox[value='{all_value}']"))
        )
        label = checkbox.find_element(By.XPATH, "./ancestor::label")
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", label)
        driver.execute_script("arguments[0].click();", label)
    except Exception as e:
        print(f"Failed to click checkbox for '{all_value}': {e}")
        raise
def click_small_states_checkbox(driver, small_value):
    try:
        checkbox = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, f"input.MultiSampleIdCheckbox[value='{small_value}']"))
        )
        label = checkbox.find_element(By.XPATH, "./ancestor::label")
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", label)
        driver.execute_script("arguments[0].click();", label)
    except Exception as e:
        print(f"Failed to click checkbox for '{small_value}': {e}")
        raise
def send_failure_email(script_name, error_message):
    """Sends an email with failure details using yagmail."""
    if not all([EMAIL_ADDRESS, EMAIL_PASSWORD, RECIPIENT_EMAIL]):
        print("Email configuration missing. Cannot send failure email.")
        return
    subject = f" Automated Report Script FAILED: {script_name} (After {MAX_RETRIES} Retries)"
    body = f"""
    The scheduled Python script failed after multiple retries.
    **Script:** {script_name}
    **Time of Failure:** {time_module.ctime()}
    **Error Details (Traceback):**
    ```
    {error_message}
    ```
    Please investigate the error message and run the script manually if necessary.
    """
    try:
        yag = yagmail.SMTP(EMAIL_ADDRESS, EMAIL_PASSWORD)
        yag.send(to=RECIPIENT_EMAIL, subject=subject, contents=body)
        print(f"Failure email sent to {RECIPIENT_EMAIL}")
    except Exception as e:
        print(f"FATAL: Failed to send email: {e}. Check yagmail/SMTP credentials.")
def report(url, login_url, username, password, report_id, login_type='LoginTypeCorporate', columns=5, state_list=None, all_list=None, small_list=None):
    firefox_options = Options()
    firefox_options.add_argument("--headless")
    firefox_options.add_argument("--no-sandbox")
    firefox_options.add_argument("--disable-dev-shm-usage")
    service = Service(GeckoDriverManager().install())
    driver = None
    try:
        print("Attempting to launch Firefox WebDriver...")
        driver = webdriver.Firefox(service=service, options=firefox_options)
        driver.get(login_url)
        wait = WebDriverWait(driver, 60)
        username_input = wait.until(EC.presence_of_element_located((By.NAME, 'ctl00$maincontent$Username')))
        password_input = driver.find_element(By.NAME, 'ctl00$maincontent$Password')
        username_input.send_keys(username)
        password_input.send_keys(password)
        driver.find_element(By.NAME, 'ctl00$maincontent$LoginButton').click()
        driver.get(f'{url}/LoginSetType.aspx')
        wait.until(EC.presence_of_element_located((By.NAME, '__VIEWSTATE')))
        driver.find_element(By.NAME, 'ctl00$maincontent$LoginType').send_keys(login_type)
        driver.find_element(By.NAME, 'ctl00$maincontent$LoginButton').click()
        driver.get(f'{url}/reports/LoansReport.aspx?reportid={report_id}')
        wait.until(EC.presence_of_element_located((By.NAME, '__VIEWSTATE')))
        WebDriverWait(driver, 60).until(EC.element_to_be_clickable((By.NAME, 'ctl00$maincontent$CustomerCustomFieldsRepeater$ctl00$CustomerCustomFieldDropdown$checkboxMode'))).click()
        WebDriverWait(driver, 60).until(EC.element_to_be_clickable((By.XPATH, '//input[@class="MultiSampleIdCheckbox" and @value="N/A"]'))).click()
        WebDriverWait(driver, 60).until(EC.element_to_be_clickable((By.NAME, 'ctl00$maincontent$CustomerStates$checkboxMode'))).click()
        time_module.sleep(5)
        if state_list:
            for state in state_list:
                force_click_checkbox(driver, state)
        driver.execute_script("arguments[0].click();", WebDriverWait(driver, 60).until(
            EC.presence_of_element_located((By.NAME, 'ctl00$maincontent$ShowFullReport'))))
        report_button = WebDriverWait(driver, 60).until(
        EC.presence_of_element_located((By.NAME, 'ctl00$maincontent$Button')))
        driver.execute_script("arguments[0].scrollIntoView(true);", report_button)
        driver.execute_script("arguments[0].click();", report_button)
        time_module.sleep(15)
        WebDriverWait(driver, 60).until(EC.presence_of_element_located((By.XPATH, '//input[@type="checkbox" and @onclick="allUpdateCustomerCustomFieldCheckboxesClicked(this)"]'))).click()
        driver.find_element(By.NAME, 'ctl00$maincontent$CustomerCustomFieldId').send_keys('State Eligibility')
        driver.find_element(By.NAME, 'ctl00$maincontent$UpdateCustomerCustomFieldsRepeater$ctl01$CustomerCustomFieldDropdown').send_keys('N/A')
        WebDriverWait(driver, 60).until(EC.element_to_be_clickable((By.NAME, 'ctl00$maincontent$ctl1014'))).click()
        WebDriverWait(driver, 30).until(EC.element_to_be_clickable((By.XPATH, '//div[@id="modalWindow"]//a[@class="AButton close modal-link" and @data-value="ok"]'))).click()
        time_module.sleep(5)
        WebDriverWait(driver, 60).until(EC.element_to_be_clickable((By.NAME, 'ctl00$maincontent$CustomerCustomFieldsRepeater$ctl00$CustomerCustomFieldDropdown$checkboxMode'))).click()
        driver.find_element(By.NAME, 'ctl00$maincontent$CustomerCustomFieldsRepeater$ctl00$CustomerCustomFieldDropdown$SingleValue').send_keys('N/A')
        if all_list:
            for state in all_list:
                force_click_checkbox(driver, state)
        time_module.sleep(5)
        driver.find_element(By.NAME, 'ctl00$maincontent$Button').click()
        time_module.sleep(15)
        WebDriverWait(driver, 60).until(EC.presence_of_element_located((By.XPATH, '//input[@type="checkbox" and @onclick="allUpdateCustomerCustomFieldCheckboxesClicked(this)"]'))).click()
        driver.find_element(By.NAME, 'ctl00$maincontent$CustomerCustomFieldId').send_keys('State Eligibility')
        driver.find_element(By.NAME, 'ctl00$maincontent$UpdateCustomerCustomFieldsRepeater$ctl01$CustomerCustomFieldDropdown').send_keys('Customer State Not Allowed')
        WebDriverWait(driver, 60).until(EC.element_to_be_clickable((By.NAME, 'ctl00$maincontent$ctl1014'))).click()
        WebDriverWait(driver, 30).until(EC.element_to_be_clickable((By.XPATH, '//div[@id="modalWindow"]//a[@class="AButton close modal-link" and @data-value="ok"]'))).click()
        time_module.sleep(5)
        driver.find_element(By.NAME, 'ctl00$maincontent$CustomerCustomFieldsRepeater$ctl00$CustomerCustomFieldDropdown$SingleValue').send_keys('Customer State Not Allowed')
        if small_list:
            for state in small_list:
                force_click_checkbox(driver, state)
        driver.find_element(By.NAME, 'ctl00$maincontent$Button').click()
        time_module.sleep(15)
        WebDriverWait(driver, 60).until(EC.presence_of_element_located((By.XPATH, '//input[@type="checkbox" and @onclick="allUpdateCustomerCustomFieldCheckboxesClicked(this)"]'))).click()
        driver.find_element(By.NAME, 'ctl00$maincontent$CustomerCustomFieldId').send_keys('State Eligibility')
        driver.find_element(By.NAME, 'ctl00$maincontent$UpdateCustomerCustomFieldsRepeater$ctl01$CustomerCustomFieldDropdown').send_keys('Customer State Not Allowed / Bad Recovery State')
        WebDriverWait(driver, 60).until(EC.element_to_be_clickable((By.NAME, 'ctl00$maincontent$ctl1014'))).click()
        WebDriverWait(driver, 30).until(EC.element_to_be_clickable((By.XPATH, '//div[@id="modalWindow"]//a[@class="AButton close modal-link" and @data-value="ok"]'))).click()
        time_module.sleep(5)
        return True
    except Exception as e:
        full_error = traceback.format_exc()
        print(f"Report execution failed with a critical error:\n{full_error}")
        return full_error
    finally:
        if driver:
            try:
                driver.quit()
            except Exception as e:
                print(f"Error during driver quit: {e}")
MAX_RETRIES = 3
tdc1_states = ['AK', 'AR', 'CT', 'DC', 'IL', 'MA', 'MD', 'ME', 'MN', 'NC', 'NH', 'NJ', 'NM', 'NY', 'PA', 'SC', 'VA', 'VT', 'WV']
tdc2_states = ['NM',]
all_states = ['AK', 'AL', 'AR', 'AS', 'AZ', 'CA', 'CO', 'CT', 'DC', 'DE', 'FL', 'FM', 'GA', 'GU', 'HI', 'IA', 'ID', 'IL', 'IN', 'KS', 'KY',
              'LA', 'MA', 'MD', 'ME', 'MH', 'MI', 'MN', 'MO', 'MP', 'MS', 'MT', 'NC', 'ND', 'NE', 'NH', 'NJ', 'NM', 'NV', 'NY', 'OH', 'OK', 'OR', 'PA',
              'PR', 'PW', 'RI', 'SC', 'SD', 'TN', 'TX', 'UT', 'VA', 'VI', 'VT', 'WA', 'WI', 'WV', 'WY']
tdc_report_id = 120
tdc_url = 'https://www.todaycash.net/plm.net'
tdc_login_url = 'https://www.todaycash.net/plm.net/LoginPage.aspx'
report_config = {
    "name": "TDC",
    "url": tdc_url,
    "login_url": tdc_login_url,
    "username": APP_USERNAME,
    "password": APP_PASSWORD2,
    "report_id": tdc_report_id,
    "state_list": tdc1_states,
    "all_list": all_states,
    "small_list": tdc2_states,
}
report_name = report_config["name"]
print(f"--- Starting {report_name} report execution ---")
final_result = None
for attempt in range(MAX_RETRIES):
    print(f"Attempt {attempt + 1} of {MAX_RETRIES} for {report_name}...")
    result = report(
        report_config["url"],
        report_config["login_url"],
        report_config["username"],
        report_config["password"],
        report_config["report_id"],
        state_list=report_config["state_list"],
        all_list=report_config["all_list"],
        small_list=report_config["small_list"]
    )
    if result is True:
        final_result = True
        print(f" {report_name} complete on attempt {attempt + 1}")
        break
    else:
        final_result = result
        print(f" {report_name} failed on attempt {attempt + 1}. Retrying in 5 seconds...")
        time_module.sleep(5)
if final_result is not True:
    print(f" {report_name} failed after {MAX_RETRIES} attempts. Sending email notification.")
    send_failure_email(f"Report: {report_name}", final_result)
else:
    print(f" All execution complete for {report_name}.")