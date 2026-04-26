import os, sys, time, requests, json, logging

import tiktok_register as tiktok_register
import read_hotmail as read_hotmail

import undetected_chromedriver as uc
import utils.proxy_extension as prory_ext
import utils.proxy as proxy
import utils.common as cm

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains

#========== CONFIG ==========
WIN_ROW = 3  
WIN_COL = 3
POSITION = 11

PROXY_PORT = 1

CAPTCHA_SERVICE = os.getenv("CAPTCHA_SERVICE")

# Buy Hotmail
API_KEY = os.getenv("API_KEY")
BASE_URL = os.getenv("API_BASE_URL")
API_BUY_ACCOUNT = f"{BASE_URL}?apikey={API_KEY}&accountcode=HOTMAIL&quantity=1"

CHROME_VERSION = 131
DEFAULT_PASSWORD_FOR_ALL = os.getenv("DEFAULT_PASSWORD_FOR_ALL")
CHANGE_PROXY_TIME = 1

ROOT_FOLDER_PATH = os.path.abspath(os.path.join(os.getcwd(), os.pardir))
FOLDER_REGACC_PATH = r"E:\Main_Code\log\regacc"

PROXY_INFO = proxy.get_proxy_data(PROXY_PORT)[0]

# ========== PATH_TO_EXTENSION ==========
PATH_TO_EXTENSION = os.path.join(ROOT_FOLDER_PATH, "extensions")

#========== LOG ==========
LOG_FOLDER_PATH = os.path.join(ROOT_FOLDER_PATH, "logs")

script_name = os.path.splitext(os.path.basename(sys.argv[0]))[0]
LOG_FILE = os.path.join(LOG_FOLDER_PATH, f"{script_name}_log.txt")

#========== FOLDER_REAGCC =========
TIKTOK_LOG_FOLDER = os.path.join(FOLDER_REGACC_PATH, "tiktok")
cm.create_directory_if_missing(TIKTOK_LOG_FOLDER)

HOTMAIL_OUTPUT_FILE_SUCCESS =  os.path.join(FOLDER_REGACC_PATH, "hotmail_success.txt")
HOTMAIL_OUTPUT_FILE_FAIL = os.path.join(FOLDER_REGACC_PATH, "hotmail_fail.txt")


#========= START ====================
def create_driver(WIN_ROW, WIN_COL, POSITION, CHROME_VERSION, CAPTCHA_TYPE, ROOT_FOLDER_PATH, PATH_TO_EXTENSION, PROXY_INFO):
    browser_config_paths = cm.get_browser_configuration_paths(ROOT_FOLDER_PATH, CHROME_VERSION)
    PATH_TO_CHROME_EXE = browser_config_paths['chrome_exe']
    PATH_TO_CHROME_DRIVER = browser_config_paths['chrome_driver']
    UBLOCk_ORIGN_PATH = browser_config_paths['ublock_orign_path']

    USER_AGENT = cm.get_random_user_agent(ROOT_FOLDER_PATH, CHROME_VERSION) # Get any user agent at random from the user agent list tôi 
    
    options = uc.ChromeOptions()
    options.binary_location = PATH_TO_CHROME_EXE

    proxy_extension = prory_ext.ProxyExtension(*PROXY_INFO)
    options.add_argument(f"--load-extension={proxy_extension.directory},{PATH_TO_EXTENSION}\\{CAPTCHA_TYPE},{UBLOCk_ORIGN_PATH}")
    prefs = {"credentials_enable_service": False,"profile.password_manager_enabled": False,"profile.managed_default_content_settings.images": 2}
    options.add_experimental_option("prefs", prefs) 
    options.add_argument("--no-default-browser-check")
    options.add_argument("--no-first-run")
    options.add_argument("--ignore-certificate-errors")
    options.add_argument("--disable-logging")
    options.add_argument("--disable-login-animations")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--lang=en")
    options.add_argument("--no-default-browser-check")
    options.add_argument("--no-first-run")
    options.add_argument("--disable-web-security")
    options.add_argument('--disable-infobars')
    options.add_argument("--simulate-outdated-no-au='Tue, 31 Dec 2099 23:59:59 GMT'")
    options.add_argument("--proxy-bypass-list=captcha69.com")
    # options.add_argument("--user-data-dir="+str(r'E:\Assets\chrome_profile_dir\tranviettoan19672001@gmail.com'))
    options.add_argument(f"--user-agent={USER_AGENT}")

    driver = uc.Chrome(options=options, driver_executable_path = PATH_TO_CHROME_DRIVER, version_main= int(CHROME_VERSION))
    p_x, p_y, s_width, s_height = cm.generate_screen_position(WIN_ROW, WIN_COL, POSITION)
    driver.set_window_size(s_width, s_height)
    driver.set_window_position(p_x, p_y)

    driver.get('chrome://settings/')
    driver.execute_script('chrome.settingsPrivate.setDefaultZoom(0.3);')
    
    return driver

def close_driver(driver):
    try:
        driver.close()
        time.sleep(15)
    except:
        pass
    try:
        driver.quit()
        time.sleep(15)
    except:
        pass
    time.sleep(20)
    
def delete_cache(driver):
    driver.execute_script("window.open('')") 
    driver.switch_to.window(
        driver.window_handles[-1]
    )  
    driver.get("chrome://settings/clearBrowserData") 
    keys = (
        Keys.TAB + Keys.ENTER
    ) 
    actions = ActionChains(driver)
    actions.send_keys(keys)
    time.sleep(2)
    logging.info("Performing Actions!")
    actions.perform()
    return

def close_all_except_current_tab(driver):
    all_tab_list = driver.window_handles
    current_tab = driver.current_window_handle
    for window in all_tab_list:
        if window != current_tab:
            driver.switch_to.window(window)
            driver.close()

    driver.switch_to.window(current_tab)
    
def buy_a_new_account():
    logging.info('Try a buy new account')
    reponse = requests.get(API_BUY_ACCOUNT)
    data = json.loads(reponse.text)
    try:
        return [str(data['Data']['Accounts'][0]['Email']), str(data['Data']['Accounts'][0]['Password']), str(data['Data']['Accounts'][0]['RefreshToken']) , str(data['Data']['Accounts'][0]['ClientId'])]
    except:
        return []
    
def run(driver, email, passwd, access_token, index):
    tiktok_success = 0

    logging.info("Try register with : " + str(email) + " passwd: " + str(passwd))
    is_valid_user = read_hotmail.check_user_graph_api(access_token)
    if not is_valid_user:
        logging.info("-- Email can not read .. exit")
        with open(HOTMAIL_OUTPUT_FILE_FAIL, "a") as file:
            file.write(str(email) + "|" + str(passwd) + "\n")
        return tiktok_success
    
    with open(HOTMAIL_OUTPUT_FILE_SUCCESS, "a") as file:
        file.write(str(email) + "|" + str(passwd) + "\n")

    if index % CHANGE_PROXY_TIME == 0:
        try:
            logging.info('Changing IP address')
            while True:
                ip_change_success = proxy.change_ip_address_no1(PROXY_PORT)
                # ip_change_success = proxy.change_ip_address_vinacloud(PROXY_PORT) 
                
                if ip_change_success:
                    logging.info("IP changed successfully!")
                    break
                else:
                    logging.info("IP change failed. Retrying in 60 seconds...")
                    time.sleep(60)

        except Exception as e:
            logging.error(f"Unexpected error during IP change: {e}")
            time.sleep(60)
            if driver:
                try:
                    driver.quit()
                    logging.info("WebDriver has been quit due to unexpected IP change error.")
                except Exception as quit_e:
                    logging.warning(f"Error quitting driver: {quit_e}")
                sys.exit(1)

    try:
        driver.get("https://ipinfo.io/ip")
        el = driver.find_element(by=By.TAG_NAME, value="body")
        fake_ip_address = el.text
        logging.info("My public IP address is: {}".format(fake_ip_address))
    except:
        fake_ip_address = "1.1.1.1"
        time.sleep(60)

    logging.info( "Starting register new ... with \nEmail: " + str(email)  + "\nPasswd: "  + str(passwd) + "\nAccess_token: "+ str(access_token))
    
    logging.info("STEP 1 ---------- REG SCRIBD --------------")
    max_try_reg_scribd = 0
    close_all_except_current_tab(driver)
    while max_try_reg_scribd < 3:
        max_try_reg_scribd += 1
        is_signup = tiktok_register.sign_up_with_hotmail(driver, email, passwd, access_token, TIKTOK_LOG_FOLDER, DEFAULT_PASSWORD_FOR_ALL, fake_ip_address, CAPTCHA_SERVICE, LOG_FILE)
        if is_signup:
            tiktok_success = 1
            logging.info("REG TIKTOK DONE...!")
            break
            
    delete_cache(driver)
    close_all_except_current_tab(driver)
    
    logging.info("Sleep 30-60 second for continue")
    cm.sleep_rnd(30, 60) 
    logging.info("**************************************************")
           
    return tiktok_success


max_try_account         = 10
index                   = 0
total_tiktok_succees    = 0

check_run_max_time      = 0

driver = create_driver(WIN_ROW, WIN_COL, POSITION, CHROME_VERSION, CAPTCHA_SERVICE, ROOT_FOLDER_PATH, PATH_TO_EXTENSION, PROXY_INFO)

while index < max_try_account:
    while True:
        try:
            email, email_passwd, refresh_token, client_id = buy_a_new_account()
            access_token = read_hotmail.get_access_token(refresh_token, client_id)    
            break
        except:
            logging.info('Buy fail .. sleep 10s to continue')
            time.sleep(10)
    logging.info('Buy completed !')
    
    index += 1
    
    tiktok_success =  run(driver, email, email_passwd, access_token, index)
    
    total_tiktok_succees += tiktok_success

    check_run_result = tiktok_success
    if check_run_result == 0:
        check_run_max_time += 1
    else:
        check_run_max_time = 0
        
    #Regacc will pause after failing x times.
    if check_run_max_time >= 5: 
        sys.exit()

logging.info('Completed all ' + str(max_try_account) +  ' acc !')
sys.exit()