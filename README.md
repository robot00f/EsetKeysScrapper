# EsetKeysScrapper (Python Version)

This repository is an optimized and ported **Python** version of the original [Xooter/EsetKeysScrapper](https://github.com/Xooter/EsetKeysScrapper) project.

EsetKeysScrapper is a tool designed to automate the process of creating ESET HOME accounts and extracting valid trial license keys for **ESET HOME Security Premium** and **ESET Internet Security**.

---

### 🛡️ DISCLAIMER

> This project is intended for educational and research purposes only. The developers assume no responsibility for any misuse or illegal activities conducted with this tool.

---

## Key Improvements in this Python Version

This port introduces several fixes and improvements over the original C++ codebase:

1. **Emailnator (Real Gmail) Integration:** Uses [Emailnator](https://www.emailnator.com) to generate real `@gmail.com` addresses (Gmail dot variants). ESET rejects or restricts many disposable-mail domains for free trials, while real Gmail addresses are accepted.
2. **No API Key Required:** Emailnator is used through its public web JSON endpoints (`/api/generate-email`, `/api/message-list`, `/api/message/{id}`). No account, cookies, or API key are needed.
3. **Base64 / HTML Email Decoding:** Confirmation emails are decoded whether they arrive as raw base64 MIME bodies or HTML, preventing parser timeouts and broken links.
4. **Localization and Spanish Language Support:** Pre-configured for registration with country `12` (Argentina) and detects confirmation emails in both English (`Account confirmation`) and Spanish (`Confirmación de la cuenta`).
5. **Robust Link Parser:** Extracts the `login.eset.com` confirmation URL cleanly regardless of layout changes, HTML entities, JSON escaping, or button wrappers.
6. **No Compilation Required:** Skip setting up CMake, compilers (like MinGW), or large GUI engines like Qt6. Run it directly as a simple Python script.

---

## How It Works

1. Generates a temporary real Gmail address via Emailnator.
2. Registers a new ESET HOME account using PKCE OAuth parameters and a browser fingerprint.
3. Polls the Emailnator inbox until the ESET confirmation email arrives.
4. Confirms the ESET account using the extracted verification link.
5. Logs in through the OAuth authorization-code flow and obtains an ESET JWT access token.
6. Activates the free trial license (`productCode: 148`).
7. Retrieves the license key from `GetAll` and saves it to `licenses.txt` as:

   ```
   email@gmail.com -> XXXX-XXXX-XXXX-XXXX-XXXX
   ```

---

## Requirements

* **Python 3.8 or higher**
* Dependencies listed in `requirements.txt`:
  * `requests`
  * `curl_cffi`
  * `certifi`

> TLS impersonation is handled by `curl_cffi` (`impersonate="firefox133"`), so no external browser is needed.

---

## Installation & Usage

1. Clone this repository:
   ```bash
   git clone https://github.com/robot00f/EsetKeysScrapper.git
   cd EsetKeysScrapper
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the scrapper:
   ```bash
   python eset_scraper.py
   ```

4. The script will create a Gmail address via **Emailnator**, wait for the confirmation email, confirm the account, activate the trial subscription, and save the extracted key to `licenses.txt`.

---

## Notes

* A proxy is still supported at the class level if needed (`EsetKeysScrapper(proxy="http://host:port")`), but it is not required and no CLI/proxy environment handling is added.
* Emailnator inboxes are public and recycled, so the script filters messages by timestamp, sender (`eset.com`), and subject to use the freshly received ESET confirmation.
* If `licenses.txt` does not exist, it will be created automatically in the current working directory.

---

## License

This project is open-source and released under the MIT License. See [LICENSE.txt](LICENSE.txt) for more details.
