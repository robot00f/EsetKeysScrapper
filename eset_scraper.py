import sys
import time
import re
import random
import string
import hashlib
import base64
import html
import requests
from curl_cffi import requests as creq

ESET_PASSWORD = "rula123123123R"
BROWSER_FINGERPRINT = "593b2e9b81d07f79a98bb130b99bdc80"
API_EMAILNATOR = "https://www.emailnator.com"

def generate_random_string(length=56, include_special=True):
    chars = string.ascii_letters + string.digits
    if include_special:
        chars += "-_"
    return "".join(random.choice(chars) for _ in range(length))

def base64_url_encode(s: str) -> str:
    return base64.urlsafe_b64encode(s.encode("utf-8")).decode("utf-8").rstrip("=")

def sha256_base64url(s: str) -> str:
    sha256_bytes = hashlib.sha256(s.encode("utf-8")).digest()
    return base64.urlsafe_b64encode(sha256_bytes).decode("utf-8").rstrip("=")

class EsetKeysScrapper:
    def __init__(self, proxy=None):
        self.session = creq.Session(impersonate="firefox133")
        self.mail_session = requests.Session()
        self.proxy = proxy
        if proxy:
            self.session.proxies = {
                "http": proxy,
                "https": proxy
            }
            self.mail_session.proxies = {
                "http": proxy,
                "https": proxy
            }
        
        user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/74.0.3729.169 Safari/537.36",
            "Mozilla/5.0 (iPhone; CPU iPhone OS 12_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148",
            "Mozilla/5.0 (X11; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/115.0"
        ]
        self.ua = random.choice(user_agents)
        self.session.headers.update({"User-Agent": self.ua})
        
        # PKCE Initialization
        self.random_str = generate_random_string(56, True)
        self.state = generate_random_string(32, False)
        self.code_verifier = base64_url_encode(self.random_str)
        self.code_challenge = sha256_base64url(self.code_verifier)
        
        self.auth_url_params = (
            f"client_id=myeset&redirect_uri=https://home.eset.com/callback"
            f"&response_type=code&scope=openid mecac myesetapi&state={self.state}"
            f"&code_challenge={self.code_challenge}&code_challenge_method=S256"
            f"&response_mode=query"
        )
        self.return_url = f"/connect/authorize/callback?{self.auth_url_params}"
        
        self.email = None
        self.emailnator_since = 0
        self.eset_token = None

    def _emailnator_headers(self):
        return {
            "Content-Type": "application/json",
            "Accept": "application/json, text/plain, */*",
            "Origin": API_EMAILNATOR,
            "Referer": API_EMAILNATOR + "/",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                          "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        }

    def create_temp_mail(self):
        # Emailnator gives real @gmail.com addresses (dot variants), accepted by ESET trials.
        res = self.mail_session.post(
            f"{API_EMAILNATOR}/api/generate-email",
            headers=self._emailnator_headers(),
            json={"ids": [3]},  # 3 = Gmail dot variant
            timeout=30
        )
        res.raise_for_status()
        data = res.json()
        if data.get("status") != "success" or not data.get("email"):
            raise Exception(f"Emailnator error: {data}")
        self.emailnator_since = int(time.time()) - 10
        self.email = data["email"]
        print(f"[+] Temporary email created: {self.email}")

    def _extract_confirm_url(self, body):
        if not body:
            return None
        if isinstance(body, list):
            body = "\n".join(str(x) for x in body)
        body = html.unescape(body)
        try:
            clean_body = body.strip().replace("\r\n", "").replace("\n", "")
            decoded_bytes = base64.b64decode(clean_body, validate=True)
            body = decoded_bytes.decode("utf-8", errors="ignore")
        except Exception:
            pass
        match = re.search(r"https://login\.eset\.com/[^\s\"'<>\]\)\\]+", body)
        if match:
            return match.group(0).rstrip("]").rstrip(")").rstrip("\\")
        return None

    def check_mail_inbox(self):
        res = self.mail_session.post(
            f"{API_EMAILNATOR}/api/message-list",
            headers=self._emailnator_headers(),
            json={"email": self.email, "limit": 20},
            timeout=30
        )
        if res.status_code == 503:
            return None  # transient "temporarily unavailable"
        res.raise_for_status()
        messages = res.json().get("messages") or []
        for msg in messages:
            ts = msg.get("timestamp") or 0
            if ts and ts < self.emailnator_since:
                continue
            sender = html.unescape(str(msg.get("from") or ""))
            subject = html.unescape(str(msg.get("subject") or "")).strip()
            if "eset.com" not in sender.lower():
                continue
            if subject not in ("Account confirmation", "Confirmación de la cuenta"):
                continue
            detail = self.mail_session.get(
                f"{API_EMAILNATOR}/api/message/{msg['id']}",
                headers=self._emailnator_headers(),
                timeout=30
            )
            if not detail.ok:
                continue
            body = detail.text.replace("\\/", "/")
            url = self._extract_confirm_url(body)
            if url:
                return url
        return None

    def create_eset_account(self):
        user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/74.0.3729.169 Safari/537.36",
            "Mozilla/5.0 (iPhone; CPU iPhone OS 12_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148",
            "Mozilla/5.0 (X11; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/115.0"
        ]
        ua = random.choice(user_agents)
        headers = {
            "Host": "login.eset.com",
            "Referer": "https://login.eset.com/register/final-step",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "es-ES,es;q=0.9,en-US;q=0.8,en;q=0.7",
            "X-Security-Request": "required",
            "Content-Type": "application/json",
            "Origin": "https://login.eset.com",
            "Connection": "keep-alive",
            "User-Agent": ua
        }
        payload = {
            "wantReceiveNews": False,
            "password": ESET_PASSWORD,
            "email": self.email,
            "selectedCountry": "12",  # Argentina
            "agreeWithTerms": True,
            "taskId": "",
            "returnUrl": self.return_url,
            "browserFingerprint": BROWSER_FINGERPRINT
        }
        res = self.session.post(
            "https://login.eset.com/api/Account/Create",
            headers=headers,
            json=payload
        )
        res.raise_for_status()
        print("[+] ESET registration request sent. Waiting for confirmation email...")

    def confirm_eset_account(self, confirm_url):
        res = self.session.get(confirm_url, allow_redirects=True)
        res.raise_for_status()
        if "We are sorry" in res.text:
            raise Exception("[-] ESET account verification failed")
        print("[+] ESET account confirmed successfully.")

    def login_eset(self):
        headers = {
            "Host": "login.eset.com",
            "Referer": "https://login.eset.com/login",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "en-US,en;q=0.5",
            "X-Security-Request": "required",
            "Content-Type": "application/json",
            "Origin": "https://login.eset.com",
            "Connection": "keep-alive"
        }
        payload = {
            "email": self.email,
            "password": ESET_PASSWORD,
            "returnUrl": self.return_url,
            "browserFingerprint": BROWSER_FINGERPRINT
        }
        res = self.session.post(
            "https://login.eset.com/api/Account/Login",
            headers=headers,
            json=payload
        )
        res.raise_for_status()
        
        data = res.json()
        redirect_url = "https://login.eset.com" + data["redirectUrl"].replace(" ", "%20")
        
        # Follow login redirect without auto-redirect to capture callback params
        headers_redirect = {
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8"
        }
        res_callback = self.session.get(redirect_url, headers=headers_redirect, allow_redirects=False)
        location = res_callback.headers.get("Location") or res_callback.headers.get("location")
        if not location:
            raise Exception("[-] Location header not found for OAuth callback")
        
        # Extract code parameter
        match = re.search(r"code=([^&]+)", location)
        if not match:
            raise Exception("[-] Could not extract authorization code from callback URL")
        code = match.group(1)
        
        # Obtain access token
        token_headers = {
            "Content-Type": "application/x-www-form-urlencoded"
        }
        token_payload = {
            "client_id": "myeset",
            "code": code,
            "redirect_uri": "https://home.eset.com/callback",
            "code_verifier": self.code_verifier,
            "grant_type": "authorization_code"
        }
        res_token = self.session.post(
            "https://login.eset.com/connect/token",
            headers=token_headers,
            data=token_payload
        )
        res_token.raise_for_status()
        self.eset_token = res_token.json()["access_token"]
        print("[+] Logged in successfully. ESET JWT token obtained.")

    def activate_trial_license(self):
        headers = {
            "Host": "home.eset.com",
            "Content-Type": "application/json",
            "Accept": "*/*",
            "x-eset-client-type": "browser_desktop",
            "x-eset-client-device-language": "en-US",
            "Referer": "https://home.eset.com/onboarding/trial-subscription",
            "Authorization": f"Bearer {self.eset_token}"
        }
        res = self.session.post(
            "https://home.eset.com/api/License/ActivateTrialLicense",
            headers=headers,
            json={"productCode": "148"}
        )
        res.raise_for_status()
        print("[+] Trial license activated successfully.")

    def get_license_keys(self):
        headers = {
            "Host": "home.eset.com",
            "Authorization": f"Bearer {self.eset_token}"
        }
        res = self.session.get("https://home.eset.com/api/License/GetAll", headers=headers)
        res.raise_for_status()
        licenses = res.json()
        if not licenses:
            raise Exception("[-] No licenses found in this account")
        
        license_key = licenses[0]["licenseKey"]
        print(f"\n[!] LICENSE OBTAINED: {license_key}")
        print("[*] Compatible with: ESET HOME Security Premium / ESET Internet Security")
        return license_key


def main():
    print("=== ESET Keys Scrapper (Python Version) ===")
    scrapper = EsetKeysScrapper()
    
    try:
        # 1. Create temporary email
        scrapper.create_temp_mail()
        
        # 2. Register account in Eset
        scrapper.create_eset_account()
        
        # 3. Wait and read confirmation email
        confirm_url = None
        for i in range(15):
            print(f"[*] Checking confirmation email (Attempt {i+1}/15)...")
            confirm_url = scrapper.check_mail_inbox()
            if confirm_url:
                break
            time.sleep(5)
            
        if not confirm_url:
            print("[-] Exceeded wait time for confirmation email.")
            sys.exit(1)
            
        # 4. Confirm Eset Account
        scrapper.confirm_eset_account(confirm_url)
        
        # 5. Log in
        scrapper.login_eset()
        
        # 6. Activate trial
        scrapper.activate_trial_license()
        
        # 7. Get licenses
        license_key = scrapper.get_license_keys()
        
        # Save to file
        with open("licenses.txt", "a") as f:
            f.write(f"{scrapper.email} -> {license_key}\n")
        print("[+] License saved to licenses.txt")
        
    except Exception as e:
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
