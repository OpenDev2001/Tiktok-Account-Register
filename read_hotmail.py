import imaplib
import email
import re
import time
import logging
import requests
import base64
import html
from bs4 import BeautifulSoup
import html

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

def check_user_imap(username, access_token):
    try:
        imap_server = "outlook.office365.com"
        imap_port = 993
        mail = imaplib.IMAP4_SSL(imap_server, imap_port)
        mail.authenticate("XOAUTH2", lambda x: f"user={username}\1auth=Bearer {access_token}\1\1")
        mail.logout()
        # print("Login complete")
        return True
    except Exception as e:
        print("Error : Check user:", str(e))
        return 
   
def check_user_graph_api(access_token):
    url = "https://graph.microsoft.com/v1.0/me/messages"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        print("Login OK.")
        return True
    else:
        print("Token invalid or expired. Status:", response.status_code)
        return False
    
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
    
#-------- Get Code ---------------

# Email = "ithyqrfno253@hotmail.com"
# Passwd =  "2Y77b7BFTP"

# refresh_token = "M.C557_SN1.0.U.-Ci1TKamBFoHGTbfAXWVzE4qPsHn5eDU96fmMyTC9tmHzTQcAAOCRydNV81OhbLAJV!ACAjXW2mWZOLu4snjswHIOnZMQyo!ZXqSB3MIfHzyaCL33lwEMjpujC8Z*gnR8G0jobDj3DETsXQJu9ykKyE2dxF60Wu8rNDhRhVzfQ5*YU2mOFUaj0ys5bzG8hzLIbKW2oJZCLX0xgiFHt5jDwk9e!7ZaDGXQYLl8mOoFJEtaxTUxSjiD5cHD3otaGtXjfxQmSXGx0MKMw!3VlvZw0d0UMgzSFKf2fhyDBWuwZU3SnBQ4q0Nkn92d8wUT3W2XU1f8CJB4RUOyHPPz8OJuOdFEHTHAzQm7rFE6LXtHvN9QashFX2bPJHFEpaa*8ltsICfp5uD5V1LYoa1pB7*4WVk$"
# client_id = "8b4ba9dd-3ea5-4e5f-86f1-ddba2230dcf2"
# Access_token = get_access_token(refresh_token, client_id)

# print("Verify Code: " + get_tiktok_verify_code(Email, Passwd, Access_token))