# EsetKeysScrapper (Python Version)

This repository is an optimized and ported **Python** version of the original [Xooter/EsetKeysScrapper](https://github.com/Xooter/EsetKeysScrapper) project.

EsetKeysScrapper is a tool designed to automate the process of creating ESET HOME accounts and extracting valid trial license keys for **ESET HOME Security Premium** and **ESET Internet Security**.

---

### 🛡️ DISCLAIMER

> This project is intended for educational and research purposes only. The developers assume no responsibility for any misuse or illegal activities conducted with this tool.

---

## Key Improvements in this Python Version

This port introduces several architectural improvements and bug fixes over the original C++ codebase:

1. **Base64 Email Decoding:** Fixes the issue where the Mail.tm API delivers confirmation emails encoded in Base64, which previously caused C++ parser timeouts.
2. **Localization and Spanish Language Support:** Pre-configured for registration routing (specifically targeting Argentina/South America) and detects confirmation emails in both English (`Account confirmation`) and Spanish (`Confirmación de la cuenta`).
3. **Robust Regex Parser:** Extracts the verification URL seamlessly regardless of layout updates or HTML button wrappers.
4. **No Compilation Required:** Skip setting up CMake, compilers (like MinGW), or large GUI engines like Qt6. Run it directly as a simple Python script.

---

## Getting Started

Follow these steps to run the scrapper on your local machine.

### Prerequisites

* **Python 3.8 or higher** installed.
* The `requests` library.

### Installation & Usage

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

4. The script will automatically create a temporary email address via **Mail.tm**, wait for the activation email, confirm the account registration, activate the trial subscription, and save the extracted key into a file called `licenses.txt`.

---

## License

This project is open-source and released under the MIT License. See [LICENSE.txt](LICENSE.txt) for more details.
