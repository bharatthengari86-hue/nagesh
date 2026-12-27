# Amar Prerna Foundation — Complete Donation Payment System

## Poora Flow (ye system ye karta hai)
1. Donor "Pay Now via Razorpay" click karta hai
2. Ek popup khulta hai jisme Name, Email, Amount bharta hai
3. "Proceed to Pay" click karte hi Razorpay ka checkout khulta hai — jisme
   Card / UPI / NetBanking / Wallet sab options **automatically** dikhte hain
4. Payment complete hote hi backend verify karta hai (security ke liye zaroori)
5. Donor ko email jaata hai jisme professional receipt preview + ek button
   hota hai "View / Print / Save as PDF"
6. Us button pe click karte hi ek webpage khulta hai — bilkul BSNL wale
   design jaisa (Foundation logo, 12A/80G number, Receipt No, Transaction ID,
   Amount, Bank Reference No, Invoice No) — jisme **Save as PDF aur Print
   dono buttons real mein kaam karte hain** (browser ke print dialog se)
7. Ye poora system mobile / laptop / PC — sab pe responsive hai

---

## SETUP — Step by step (deadline ke hisaab se priority order mein)

### 1. Python install check karo
```bash
python --version
```
Nahi hai to python.org se install karo (3.10+ chalega).

### 2. Dependencies install karo
```bash
cd snehasadan_backend
pip install -r requirements.txt
```

### 3. `backend/settings.py` mein ye cheezein badlo (SABSE ZAROORI)

```python
RAZORPAY_KEY_ID = "..."         # Razorpay Dashboard > Settings > API Keys
RAZORPAY_KEY_SECRET = "..."     # wahi se

FOUNDATION_NAME = "Amar Prerna Foundation Nashik"
FOUNDATION_ACCOUNT_NO = "27850200001121"
FOUNDATION_12A_NO = "..."       # apna actual 12A number
FOUNDATION_80G_NO = "..."       # apna actual 80G number
FOUNDATION_LOGO_URL = "..."     # logo kahi public URL pe hona chahiye (apni website/imgur/cloudinary)

EMAIL_HOST_USER = "youremail@gmail.com"
EMAIL_HOST_PASSWORD = "..."     # Gmail "App Password" — normal password NAHI chalega
                                 # Banane ka tarika: Google Account > Security >
                                 # 2-Step Verification (on karo pehle) > App Passwords
```

`frontend_sample/donation.html` mein bhi same `RAZORPAY_KEY_ID` daalo (top pe JS mein).

### 4. Database banao
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```
(createsuperuser mein username/password set karo — ye admin panel login hai)

### 5. Server chalu karo
```bash
python manage.py runserver
```
Ye chalega: `http://127.0.0.1:8000`

### 6. Frontend test karo
`frontend_sample/donation.html` ko double-click karke browser mein kholo
(ya VS Code Live Server se).
- "Pay Now via Razorpay" click karo
- Popup mein Name/Email/Amount bharo
- "Proceed to Pay" click karo — Razorpay checkout khulega
- Test card use karo: **4111 1111 1111 1111**, koi bhi future date, koi bhi CVV
- Payment ke baad apna email check karo — receipt aani chahiye

### 7. Apna asli frontend use karna hai (jo tumne pehle banaya tha)
Us file mein bas:
- Ek "Pay Now via Razorpay" button honi chahiye jiski id = `payNowBtn`
- `donation.html` se poora `<div id="paymentModal">...</div>` (modal ka HTML)
  copy karke apni file mein paste kar do
- Modal ka CSS bhi copy karo
- `<script>` tag ka poora JS bhi copy karo
- Tumhara design/QR code/bank details section bilkul waise hi rahega —
  sirf button ke peeche ka logic connect ho raha hai

### 8. Donations dekhne ke liye
`http://127.0.0.1:8000/admin` pe login karo — "Donations" table mein
har payment (success/failed) dikhegi, receipt number ke saath.

---

## LIVE PE DAALNE SE PEHLE (deployment)
1. `settings.py` mein `DEBUG = False` karo
2. Razorpay ko Test mode se **Live mode** mein switch karo (KYC complete
   hone ke baad Razorpay dashboard se) aur Live keys daalo
3. Backend ko kisi hosting pe daalo — beginner ke liye easy options:
   - **Render.com** (free tier available, sabse simple)
   - Railway.app
   - PythonAnywhere
4. `settings.py` mein `SITE_URL` ko apne live backend domain se replace karo
   (jaise `https://snehasadan-backend.onrender.com`)
5. `CORS_ALLOWED_ORIGINS` aur frontend ka `BACKEND_URL` — dono ko live
   domain se update karo
6. `ALLOWED_HOSTS` mein apna live domain add karo

---

## Agar kahi atak jao
- **"CORS error" browser console mein** → `settings.py` mein
  `CORS_ALLOWED_ORIGINS` mein apne frontend ka exact URL missing hoga
- **Email nahi aa raha** → Gmail App Password sahi se bana hai check karo,
  aur spam folder bhi dekho
- **"Signature verification failed"** → Key ID/Secret backend aur frontend
  dono mein match karne chahiye
- **Razorpay popup hi nahi khulta** → browser console (F12) khol ke error
  dekho, zyadatar `RAZORPAY_KEY_ID` galat hota hai
