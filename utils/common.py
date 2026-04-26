import os
import sys
import random
import time
import logging
import requests
from screeninfo import get_monitors

def generate_screen_position(win_row, win_col, position):
    monitors = get_monitors()
    if len(monitors) == 2:
        monitor = monitors[1]
    else:
        monitor = monitors[0]

    screen_width = monitor.width
    screen_height = monitor.height

    w_width = screen_width/win_col
    w_height = screen_height/win_row

    for i in range(1, win_col+1):
        for j in range(1, win_row+1):
            tmp = int(str(j)+str(i))
            if position == tmp:
                p_x = (i-1) * w_width
                p_y = (j-1)* w_height
                return [p_x, p_y, w_width, w_height]

def create_directory_if_missing(FOLDER_PATH):
    if not os.path.exists(FOLDER_PATH):
        os.makedirs(FOLDER_PATH)

def folder_exists(FOLDER_PATH):
    if not os.path.exists(FOLDER_PATH):
        logging.info("Initialize " + FOLDER_PATH)
        sys.exit()
    
def get_random_user_agent(ROOT_FOLDER_PATH, CHROME_VERSION):
    if CHROME_VERSION == 111:
        with open(ROOT_FOLDER_PATH + "/assets/common/user_agent_chorme_111.txt", 'r') as file:
            data_chrome =  [line.strip() for line in file.readlines()]
    else:
        with open(ROOT_FOLDER_PATH + "/assets/common/user_agent_chorme_131.txt", 'r') as file:
            data_chrome =  [line.strip() for line in file.readlines()]
    return random.choice(data_chrome)

def get_browser_configuration_paths(ROOT_FOLDER_PATH, CHROME_VERSION):
    PATH_TO_CHROME_EXE  = ROOT_FOLDER_PATH + "/assets/chrorme_version/"+str(CHROME_VERSION)+"/chrome.exe"
    PATH_TO_CHROME_DRIVER = ROOT_FOLDER_PATH + "/assets/chrorme_version/"+str(CHROME_VERSION)+"/chromedriver.exe"
    UBLOCk_ORIGN_PATH = ROOT_FOLDER_PATH + "/extensions/uBlock-Origin"
    
    return {
        'chrome_exe' : PATH_TO_CHROME_EXE,
        'chrome_driver' : PATH_TO_CHROME_DRIVER,
        'ublock_orign_path' : UBLOCk_ORIGN_PATH
    }

def sleep_rnd(_from=2, _to=10):
    rnd = random.randrange(_from, _to)
    time.sleep(rnd)
    return

    