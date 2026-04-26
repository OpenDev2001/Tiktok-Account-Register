import os
import sys
import random
import time
import logging
import requests
import json

proxies = json.loads(os.getenv("PROXIES", "[]"))

def get_proxy_data(proxy_no):
    try:
        proxy_data = proxies[proxy_no - 1]
        return [(proxy_data["host"], proxy_data["port"], proxy_data["user"], proxy_data["pass"]), proxy_data["api"]]
    except:
        return []
    
def change_ip_address_no1(proxy_no):
    IP_KEY_URL = get_proxy_data(proxy_no)[1]
    try:
        r = requests.get(IP_KEY_URL)
        response_api = r.json()
        if response_api['status']==0:
            logging.info("successfully change wating 10 second to loaded new ip...")
            time.sleep(10)
            return True
        elif response_api['status'] == 5:
            return False
        else:
            logging.info("Error when change ip: "+str(r.text))
        
    except:
        logging.info('An exception occurred when get request change ip address')
 
def change_ip_address_vinacloud(proxy_no):
    IP_KEY_URL = get_proxy_data(proxy_no)[1]
    try:
        r = requests.get(IP_KEY_URL)
        response_api = r.json()
        if response_api['status']==200:
            logging.info("successfully change wating 10 second to loaded new ip...")
            time.sleep(10)
            return True
        elif response_api['status'] == 400:
            return False
        else:
            logging.info("Error when change ip: "+str(r.text))
        
    except:
        logging.info('An exception occurred when get request change ip address')