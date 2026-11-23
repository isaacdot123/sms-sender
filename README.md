# Django SMS Sender Application

**Course:** IT 120 – Integrative Programming and Technologies  
**Activity:** Group Laboratory / Assignment – Build a Django Application for Sending SMS  
**Repository:** `https://github.com/isaacdot123/sms-sender`

---

## 1. Project Description & Objectives

The **Django SMS Sender Application** is a web-based messaging tool built with Python and Django that allows users to compose, validate, submit, and track outbound SMS messages through an external SMS gateway API (Twilio).

**Objectives:**
- **Purpose:** Provide a clean, reliable web interface for sending SMS notifications and recording send attempts in a centralized log.
- **Target Users:** Students, instructors, and authorized testers who need a simple web interface to send and review SMS messages without using raw API scripts.
- **Core SMS Functionality:** Accept a recipient's international phone number and message text, validate all inputs server-side, submit valid requests through a configured SMS provider, log each attempt, and display accurate, non-technical feedback.

---

## 2. Group Members & Responsibilities

| Role | Name / GitHub | Responsibilities |
| :--- | :--- | :--- |
| **Member 1** | Isaac Dumaplin (`isaacdot123`) | Django project setup (`config/`), database model (`SMSMessage`), migrations, URL routing, initial view, and repository setup |
| **Member 2** | Jovan Krizstian N. Romano (`Dottermemes`) | Responsive user interface (`base.html`, `home.html`, CSS/JS), Django form (`SMSForm`), server-side validation, user feedback notifications (`feedback.py`), and automated UI/form tests |
| **Member 3** | Louis Almida | SMS provider (Twilio) API integration, secure credential configuration, end-to-end live testing, final documentation updates, and demonstration video |

---

## 3. SMS Workflow

1. **Open Application:** The user navigates to the home page (`/`), which displays summary statistics, the Compose SMS form, a live message preview, and the recent message log.
2. **Enter Recipient & Message:** The user enters a recipient phone number in international E.164 format (e.g., `+639171234567`) and composes a message.
3. **Validate Input:** On submission (`POST`), Django validates the CSRF token and runs server-side validation (`SMSForm`) to reject empty, whitespace-only, or improperly formatted inputs while preserving entered values for correction.
4. **Submit to SMS Provider:** Validated requests are passed from `sms/views.py` to the configured SMS provider integration (`sms/services.py`) using credentials loaded from environment variables.
5. **Log & Display Feedback:** The attempt is recorded in `SMSMessage`, and Django's `messages` framework displays a color-coded status banner reflecting the actual provider response (distinguishing provider submission from confirmed carrier delivery).

---

## 4. Main Features

### Core Features
- **SMS Composition Form:** Labeled recipient phone number field, message textarea, **Send SMS** button, and **Clear Form** button.
- **Server-Side Input Validation:** Enforces international E.164 phone format (`+` followed by 8–15 digits, non-zero country code), normalizes cosmetic spaces/hyphens, blocks empty or whitespace-only messages, enforces a 1,600-character limit, displays inline field errors, and preserves user input on error.
- **SMS Provider Integration:** Connects to an external SMS gateway API (Twilio) via `sms/services.py` using environment-based credentials.
- **Error Handling & User Feedback:** Color-coded notifications (**Green** = Success, **Red** = Error, **Yellow** = Warning, **Blue** = Info) for validation errors, missing/invalid credentials, provider connection failures, rejected requests, and successful submission—without exposing API tokens or raw tracebacks.
- **Security Controls:** Built-in Django CSRF protection (`{% csrf_token %}`), environment-variable secret management via `python-dotenv`, and a `.gitignore` excluding `.env`, `.venv/`, and `db.sqlite3`.

### Additional Features
- **SMS Message Log & Summary Dashboard:** Displays up to the 20 most recent send attempts along with live Submitted/Sent, Failed, and Total counts.
- **Live Message Preview:** Real-time SMS bubble preview showing recipient and formatted message text as the user types.
- **Character & Segment Counter:** Tracks character usage up to 1,600 characters and calculates standard (160-character) and multi-part (153-character) SMS segments.

---

## 5. Application Structure

```text
sms-sender/
├── config/                         # Django project configuration
│   ├── asgi.py
│   ├── settings.py                 # App registration, dotenv loading, static & template settings
│   ├── urls.py                     # Root URL routing
│   └── wsgi.py
├── sms/                            # Core SMS Django application
│   ├── migrations/                 # Database schema migrations
│   ├── static/sms/
│   │   ├── css/style.css           # Responsive stylesheet & color-coded alert styles
│   │   └── js/sms_form.js          # Live preview, character counter, reset & loading states
│   ├── templates/sms/
│   │   ├── base.html               # Shared layout, header, notification banners, footer
│   │   └── home.html               # Stats strip, Compose SMS form, preview panel, message log
│   ├── admin.py                    # Django Admin registration for SMSMessage
│   ├── apps.py                     # App configuration
│   ├── feedback.py                 # Maps provider outcomes to safe Django messages
│   ├── forms.py                    # SMSForm (ModelForm) and E.164 / message validation
│   ├── models.py                   # SMSMessage database model
│   ├── services.py                 # SMS provider API integration (Twilio)
│   ├── tests.py                    # Automated validation, CSRF, and feedback tests
│   ├── urls.py                     # App-level URL routes
│   └── views.py                    # Form processing, provider hook, and log view
├── .env.example                    # Safe placeholder template for environment variables
├── .gitignore                      # Prevents committing secrets, venv, caches, and SQLite DB
├── manage.py                       # Django CLI utility
├── requirements.txt                # Pinned Python dependencies
└── README.md                       # Project documentation
```

---

## 6. Technologies & Dependencies

- **Language & Framework:** Python 3, Django `6.1.3`
- **Configuration:** `python-dotenv` `1.2.4`
- **Database:** SQLite3 (development default)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (zero external frontend libraries)
- **SMS Provider SDK:** Twilio Python SDK (`twilio`, installed via `requirements.txt` once provider integration is added)

---

## 7. Installation & Setup Instructions (Windows)

1. **Clone the repository:**
   ```powershell / vscode terminal
   git clone [https://github.com/isaacdot123/sms-sender.git](https://github.com/isaacdot123/sms-sender.git)
   cd sms-sender
   ```

2. **Create and activate a virtual environment:**
   ```powershell / vscode terminal
   py -m venv .venv
   .venv\Scripts\activate
   ```

3. **Install required packages:**
   ```powershell / vscode terminal
   python -m pip install -r requirements.txt
   ```

4. **Create your local `.env` file from the example template:**
   ```powershell / vscode terminal
   copy .env.example .env
   ```

5. **Apply database migrations:**
   ```powershell / vscode terminal
   python manage.py migrate
   ```

---

## 8. Configuring the SMS Provider (Secure Setup)

Never hardcode API keys or commit `.env` to GitHub. Open your local `.env` file and populate it with your Django settings and SMS provider credentials:

```env
DJANGO_SECRET_KEY=replace-with-a-long-random-string
DJANGO_DEBUG=True

# SMS Provider Credentials (Twilio)
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_PHONE_NUMBER=+1XXXXXXXXXX
```

**Twilio Trial Account Guidelines:**
- Verify every recipient test phone number in the Twilio Console under **Phone Numbers → Manage → Verified Caller IDs** before sending.
- Only send test messages to authorized recipients.
- Do not expose `.env` values or account tokens in screenshots or demonstration videos.

---

## 9. Running the Application

1. Activate the virtual environment (`.venv\Scripts\activate`).
2. Start the Django development server:
   ```powershell / vscode terminal
   python manage.py runserver
   ```
3. Open your browser and visit **`http://127.0.0.1:8000/`** or copy paste the url to the search bar.
4. Enter an authorized E.164 phone number, compose your message, and click **Send SMS**.

---

## 10. Testing Procedures & Results

### Automated Test Suite
Run the built-in Django unit and integration tests:
```powershell
python manage.py test sms
```

### Test Case Matrix

| Test Case | Expected Result | Result |
| :--- | :--- | :--- |
| **Valid phone number & message** | Passes validation, normalizes formatting separators, and submits to the SMS provider | Passed (validation & mocked dispatch; live test uses authorized Twilio recipient) |
| **Empty phone number** | Submission blocked; inline error displayed under Recipient field; entered message preserved | Passed |
| **Empty / whitespace-only message** | Submission blocked; inline error displayed under Message field; entered phone preserved | Passed |
| **Invalid phone number format** | Submission blocked with clear E.164 format guidance; entered values preserved | Passed |
| **Missing CSRF token** | Django rejects `POST` request with `403 Forbidden` | Passed |
| **Missing or incorrect API credentials** | Red error notification shown; no credentials or technical stack traces exposed | Passed (unit test; verify live with Member 3's provider setup) |
| **Provider or network connection error** | Understandable red connection-failure banner displayed | Passed (unit test; verify live with Member 3's provider setup) |
| **Rejected SMS request** | Red error banner informs user the provider rejected the request | Passed (unit test; verify live with Member 3's provider setup) |
| **Successful provider response** | Green confirmation states *"SMS successfully submitted"* without falsely claiming carrier delivery | Passed (unit test; verify live with Member 3's provider setup) |

---

## 11. Known Limitations

- **Submission vs. Confirmed Delivery:** A successful API response confirms that the SMS provider accepted the request, not that the recipient's carrier delivered the message.
- **Trial Account Restrictions:** Twilio trial accounts only allow sending to pre-verified numbers and may prepend a trial prefix to outgoing messages.
- **No Delivery Status Webhooks:** Real-time carrier delivery receipts (webhooks/callbacks) are not implemented in this version.
- **Development Database:** The project uses SQLite3 for local academic demonstration rather than a production database server.
