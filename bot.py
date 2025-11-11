import requests
import time

# === CONFIG ===
WEBHOOK_URL = "https://discord.com/api/webhooks/1437103920072753253/5umD4PBOyF_AQvhKiHQLRdzH_sij8AF-jHp3qu-AdGc2QEiGfK2tRcImbZicRtNvn_IL"  # ⚠️ Put your own webhook URL here safely
# ===============

def send_to_webhook(message):
    data = {
        "username": "NitroGenBot",
        "content": message
    }
    try:
        response = requests.post(WEBHOOK_URL, json=data)
        if response.status_code == 204:
            print("[✅] Sent to Discord webhook")
        else:
            print(f"[⚠️] Failed: {response.status_code} {response.text}")
    except Exception as e:
        print("[❌] Error sending webhook:", e)

def get_token():
    url = "https://api.gx.me/profile/token"
    headers = {
        'accept': 'application/json',
        'user-agent': 'OperaGX/1.0'
    }

    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        data = response.json()
        return data.get('data')
    else:
        print("Failed to retrieve token")
        return None

def main():
    while True:
        token = get_token()
        if token:
            new_url = f"https://discord.com/billing/partner-promotions/1180231712274387115/{token}"
            print(f"{new_url}\n")
            with open("token_url.txt", "a") as file:
                file.write(new_url + "\n")

            # Send the link to your webhook safely
            send_to_webhook(f"🎁 New Nitro link generated:\n{new_url}")
        time.sleep(1)

if __name__ == "__main__":
    main()
