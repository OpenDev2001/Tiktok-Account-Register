import os
import logging

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import WebDriverException

import utils.common as utils_cm
import read_hotmail as rd_mail
import random, json, names, time, re
from datetime import datetime



def export_to_cookie_file(driver, email, acc_cookies_folder):

    driver.get("https://www.tiktok.com")
    time.sleep(5)
    logging.info('Start export and save cookie to file')
    full_path_json = str(acc_cookies_folder)+'/'+str(email)+'.json'
    try:
        cookies = driver.get_cookies()
        f = open(full_path_json, "w")
        f.write(json.dumps(cookies))
            
        f.close()
        logging.info('Cookie file successfully created.')
    except Exception as e:
        logging.info(e)

    return
   
def sign_up_with_hotmail(driver, user_email, user_passwd, access_token, LOG_FOLDER_PATH, DEFAULT_PASSWORD_FOR_ALL, fake_ip_address, captcha_service = 'rockcapt', log_file = False):
    logging.basicConfig(filename=log_file,format='%(asctime)s - %(message)s', level=logging.INFO)

    try:
        try:
            logging.info("Access the Tiktok sign-up with email")
            driver.get('https://www.tiktok.com/signup/phone-or-email/email')
            utils_cm.sleep_rnd(10,15)
        except WebDriverException as e:
            logging.info(f"WebDriver Error: {e}")
            return False
            
        try:
            # Select month
            utils_cm.sleep_rnd(3,5)
            month_dropdown = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable(
                    (By.XPATH, '//div[@aria-label="Month. Double-tap for more options"]')
                )
            )
            month_dropdown.click()
            utils_cm.sleep_rnd(2,5)
            month = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable(
                    (By.ID, f"Month-options-item-{random.randint(0, 11)}")
                )
            )
            month.click()
            
            # Select day
            utils_cm.sleep_rnd(3,5)
            day_dropdown = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable(
                    (By.XPATH, '//div[@aria-label="Day. Double-tap for more options"]')
                )
            )
            day_dropdown.click()
            utils_cm.sleep_rnd(2,5)
            day = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable(
                    (By.ID, f"Day-options-item-{random.randint(0, 28)}")
                )
            )
            day.click()
            
            # Select Year
            utils_cm.sleep_rnd(3,5)
            day_dropdown = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable(
                    (By.XPATH, '//div[@aria-label="Year. Double-tap for more options"]')
                )
            )
            day_dropdown.click()
            utils_cm.sleep_rnd(2,5)
            day = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable(
                    (By.ID, f"Year-options-item-{random.randint(20, 30)}")
                )
            )
            day.click()
        except:
            logging.info("Experiencing issues while filling in date of birth information.")
            return False
            
        try:
            # Email
            utils_cm.sleep_rnd(3,5)
            email_input = WebDriverWait(driver, 10).until(
                EC.visibility_of_element_located((By.NAME, "email"))
            )
            email_input.send_keys(user_email)
        except:
            logging.info("The email field is experiencing issues.")
            return False
        
        try:
            # Password
            utils_cm.sleep_rnd(3,5)
            password_input = WebDriverWait(driver, 10).until(
                EC.visibility_of_element_located(
                    (By.XPATH, '//input[@type="password" and @autocomplete="new-password"]')
                )
            )
            password_input.send_keys(DEFAULT_PASSWORD_FOR_ALL)
        except:
            logging.info("The Passwword field is experiencing issues.")
            return False
        
        try:
            # Send Code 
            send_code_btn = WebDriverWait(driver, 20).until(
                EC.element_to_be_clickable(
                    (By.XPATH, '//button[@data-e2e="send-code-button"]')
                )
            )
            driver.execute_script("arguments[0].click();", send_code_btn)
        except:
            logging.info("The Send code button is experiencing issues.")
            return False
        
        try:
            verify_code = False
            # Try getting the verification code 5 times. 
            for i in range(1,5):
                logging.info(str(i) + " sleep 10 second wait for verify code")
                time.sleep(10)
                verify_code = rd_mail.get_scribd_verify_link(user_email, user_passwd, access_token)
                logging.info("Verify code: "+str(verify_code))
                if verify_code:
                    code_input = driver.find_element(
                        By.XPATH, '//input[@placeholder="Enter 6-digit code"]'
                    )
                    code_input.send_keys(verify_code)
                    break          
            if not verify_code:
                logging.info('Verification code fail...!!!')
                return False
    
        except:
            logging.info('An error occurred while retrieving the verification code.')
            return False
        
        try:
            checkbox = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.ID, "email-consent"))
            )
            checkbox.click()

            utils_cm.sleep_rnd(3,5)
            next_btn = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable(
                    (By.XPATH, '//button[.//span[text()="Next"]]')
                )
            )
            next_btn.click()
        except:
            logging.info('Experiencing a problem sending data.')
            return False
        
        acc_cookies_folder = os.path.join(LOG_FOLDER_PATH, 'cookies')
        if not os.path.exists(acc_cookies_folder):
            os.makedirs(acc_cookies_folder)

        export_to_cookie_file(driver, str(user_email), acc_cookies_folder)
        
        current_time = datetime.now().strftime("%d/%m/%Y : %H/%M/%S")
        with open(LOG_FOLDER_PATH+'/tiktok_account.txt', 'a') as the_file:
            the_file.write(str(user_email) + '|' + DEFAULT_PASSWORD_FOR_ALL + "|" +str(verify_code) + '|' + fake_ip_address + '|' + current_time + '\n')
        
        logging.info('===================Reg acc Done========================')
        return True
    except:
        logging.info('Registration failed.')
        return False

