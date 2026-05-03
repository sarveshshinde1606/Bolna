# Quick Start Guide

## Get Started in 5 Minutes

### 1️⃣ Prerequisites
```bash
# Make sure you have Python 3.8+
python3 --version
```

### 2️⃣ Install Dependencies
```bash
cd /Users/redsarvesh/Desktop/BolnaAssigment
pip install -r requirements.txt
```

### 3️⃣ Run the Server
```bash
python manage.py runserver
```

### 4️⃣ Open in Browser
Visit: **http://localhost:8000**

---

## Test the API

### Using cURL
```bash
# Paid Invoice
curl "http://localhost:8000/check-invoice/?id=INV-101"

# Pending Invoice
curl "http://localhost:8000/check-invoice/?id=INV-102"

# Partially Paid
curl "http://localhost:8000/check-invoice/?id=INV-103"
```

### Using Python
```python
import requests

response = requests.get('http://localhost:8000/check-invoice/?id=INV-101')
print(response.json())
```

### Using JavaScript (Fetch API)
```javascript
fetch('/check-invoice/?id=INV-101')
    .then(res => res.json())
    .then(data => console.log(data));
```

---

## Available Invoices

| Invoice ID | Expected | Received | Status |
|-----------|----------|----------|--------|
| INV-101 | ₹1,200 | ₹1,200 | Paid ✅ |
| INV-102 | ₹800 | ₹0 | Pending ⏳ |
| INV-103 | ₹500 | ₹300 | Pending (Partial) ⚠️ |

---

## Next Steps

- 📖 Read [README.md](README.md) for full documentation
- 🎤 Set up Bolna voice integration
- 🚀 Deploy to Render/Railway
- 🧪 Write tests
- 🔒 Add authentication

---

## Support

Having issues? Check the troubleshooting section in [README.md](README.md)
