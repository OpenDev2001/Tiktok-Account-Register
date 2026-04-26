import time, random
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import email
import re, os
import requests
import html
from bs4 import BeautifulSoup
import html
from selenium_stealth import stealth

Email = "alexandermendezezvz@hotmail.com"
Passwd =  "xymHb2fNuE"

refresh_token = "M.C501_BAY.0.U.-Cvxu8BQ9fvEmdqf7pVB5BrvIeZ2JJxHmbYH!jWjIGzl7!tNKMhWw2A3Xs4CZhpVn8kweu2CeF1PxL6nvNPZpthNMkVA3wRRGm9lnbsD7xnKbMK0KjYbQ6!uux19KbITCO8Eawb!IPQ!qyuR83AsBKGvRgaEb3FhTv2N8YMjgomKY*Y!*F1cgK44NILmzf2LdU1qEsMEb4RpowdlOFE6KpiMnkS8!vPnT*Jx2psJuMIGBTCabBxHfe!iw8mVcapni7!L5ANDs*!RrJtCCMO!4OYIcN5W5jqVi4BnG87cYfaWgq2UAZ26uCbDNNRNmqdvDe4A6S*gR0tqVmhMDCxQJzqOWrgj8DAQGqqc*DDibsLF1YqJ3rjlwUj9ZkYBQ8pRXQg$$"
client_id = "9e5f94bc-e8a4-4e73-b8be-63364c29d753"

password_default = "12672001.NgocAnh"
    
def init_driver():
    options = uc.ChromeOptions()

    profile_path = r"D:\tmp\profile"
    os.makedirs(profile_path, exist_ok=True)
    options.add_argument(f"--user-data-dir={profile_path}")

    prefs = {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False
    }
    options.add_experimental_option("prefs", prefs)

    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-notifications")
    options.add_argument("--lang=en-US")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    options.add_argument(
        "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    )

    options.binary_location = r"E:\Main_Code\deal_code\assets\chrome_driver\111\chrome.exe"

    driver = uc.Chrome(
        options=options,
        version_main=111,
        use_subprocess=True
    )

    stealth(driver,
        languages=["en-US", "en"],
        vendor="Google Inc.",
        platform="Win32",
        webgl_vendor="Intel Inc.",
        renderer="Intel Iris OpenGL Engine",
        fix_hairline=True,
    )

    driver.implicitly_wait(10)
    driver.set_page_load_timeout(30)

    return driver

def get_access_token(refresh_token, client_id):
    token_url = 'https://login.microsoftonline.com/common/oauth2/v2.0/token'
    data = {
        'client_id': client_id,
        'scope': 'https://graph.microsoft.com/.default',
        'refresh_token': refresh_token,  
        'grant_type': 'refresh_token'
    }

    response = requests.post(token_url, data=data)

    if response.status_code == 200:
        access_token = response.json()['access_token']
        # print("Access Token:", access_token)
        return access_token
    else:
        print("Error:", response.text)
        return None
    
def search_emails_tiktok_graph_api(access_token, sender, keyword, receiver):
    try:
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }

        url = "https://graph.microsoft.com/v1.0/me/messages?$top=10&$orderby=receivedDateTime desc"

        response = requests.get(url, headers=headers)
        if response.status_code != 200:
            print("Graph API Error:", response.status_code, response.text)
            return None

        messages = response.json().get("value", [])

        for msg in messages:
            from_address = msg.get("from", {}).get("emailAddress", {}).get("address", "").lower()
            if from_address != sender.lower():
                continue

            subject = msg.get("subject", "").lower()
            if keyword.lower() not in subject:
                continue

            to_recipients = msg.get("toRecipients", [])
            to_emails = [r.get("emailAddress", {}).get("address", "").lower() for r in to_recipients]
            if receiver.lower() not in to_emails:
                continue

            content_type = msg.get("body", {}).get("contentType", "")
            body_content = msg.get("body", {}).get("content", "")

            if content_type.lower() == "html":
                soup = BeautifulSoup(body_content, "html.parser")
                # print(soup.get_text(strip=True))
                return soup.get_text(strip=True)

            else:
                return html.unescape(body_content)

        print("No matching emails found.")
        return None

    except Exception as e:
        print("Error:", str(e))
        return None
 
def get_tiktok_verify_code(username, password, access_token):
    sender = "noreply@account.tiktok.com"
    keyword = "Verification Code"
    try:
        email_text = search_emails_tiktok_graph_api(access_token, sender, keyword, username)
        # print(email_text)
        if email_text:
            str_code = str_code = re.search(r"TikTok:(\d{6})", email_text)
            if str_code:
                return str_code.group(1)
        return False
    except Exception as e:
        print("Error : Get Tiktik verify code:", str(e))
        return False 
   
def register_tiktok(driver):
    # time.sleep(60)
    driver.get("https://www.tiktok.com/signup/phone-or-email/email")
    try:
        # Select month
        time.sleep(10)
        month_dropdown = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable(
                (By.XPATH, '//div[@aria-label="Month. Double-tap for more options"]')
            )
        )
        month_dropdown.click()
        time.sleep(3)
        month = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable(
                (By.ID, f"Month-options-item-{random.randint(0, 11)}")
            )
        )
        month.click()
        
        # Select day
        time.sleep(10)
        day_dropdown = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable(
                (By.XPATH, '//div[@aria-label="Day. Double-tap for more options"]')
            )
        )
        day_dropdown.click()
        time.sleep(3)
        day = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable(
                (By.ID, f"Day-options-item-{random.randint(0, 28)}")
            )
        )
        day.click()
        
        # Select Year
        time.sleep(10)
        day_dropdown = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable(
                (By.XPATH, '//div[@aria-label="Year. Double-tap for more options"]')
            )
        )
        day_dropdown.click()
        time.sleep(3)
        day = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable(
                (By.ID, f"Year-options-item-{random.randint(20, 30)}")
            )
        )
        day.click()
        
        try:
            # Email
            time.sleep(3)
            email_input = WebDriverWait(driver, 10).until(
                EC.visibility_of_element_located((By.NAME, "email"))
            )
            email_input.send_keys(Email)
        except:
            print("Email fail")
        
        # Password
        time.sleep(3)
        password_input = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located(
                (By.XPATH, '//input[@type="password" and @autocomplete="new-password"]')
            )
        )

        password_input.send_keys(password_default)
        
        try:
            
            time.sleep(5)
            # Send Code 
            send_code_btn = WebDriverWait(driver, 20).until(
                EC.element_to_be_clickable(
                    (By.XPATH, '//button[@data-e2e="send-code-button"]')
                )
            )
            driver.execute_script("arguments[0].click();", send_code_btn)
        except:
            print("Send Code Fail....!!!")
        
        time.sleep(30)
        
        Access_token = get_access_token(refresh_token, client_id)
        code = get_tiktok_verify_code(Email, Passwd, Access_token)
        
        print(Access_token)
        print(code)
        
        code_input = driver.find_element(
            By.XPATH, '//input[@placeholder="Enter 6-digit code"]'
        )
        code_input.send_keys(code)
        
        time.sleep(5)
        checkbox = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "email-consent"))
        )
        checkbox.click()

        time.sleep(5)
        next_btn = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable(
                (By.XPATH, '//button[.//span[text()="Next"]]')
            )
        )
        next_btn.click()

    except:
        print("ERR")
        pass

    time.sleep(10000)
    

    
def run():
    driver = init_driver()
    register_tiktok(driver)
    
run()
# Access_token = get_access_token(refresh_token, client_id)

# print("Verify Code: " + get_tiktok_verify_code(Email, Passwd, Access_token))