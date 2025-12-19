# 🚀 Python Backend Quick Start Guide

## 🎯 Three Ways to Use the Backend

### 1️⃣ **Interactive Web UI** (Recommended!)

1. Make sure backend is running:
   ```bash
   python main.py
   ```

2. Open in browser:
   ```
   http://localhost:8000/docs
   ```

3. You'll see **Swagger UI** with all endpoints
   - Click any endpoint to expand
   - Click "Try it out"
   - Fill in parameters
   - Click "Execute"
   - See response instantly!

---

### 2️⃣ **Database Manager Script**

Manage users, students, fees directly:

```bash
# Start the interactive menu
python manage_db.py
```

**Features:**
- ✅ Add/change users
- ✅ Add students
- ✅ Add fee heads
- ✅ List all data
- ✅ Change passwords

---

### 3️⃣ **Command Line (PowerShell)**

```powershell
# Test connection
curl http://localhost:8000/api/ping

# Login
curl -X POST http://localhost:8000/api/login `
  -H "Content-Type: application/json" `
  -d '{\"username\":\"admin\",\"password\":\"admin123\"}'

# Get all students
curl "http://localhost:8000/api/students?key=feemgr-2025"

# Get fee heads
curl "http://localhost:8000/api/feeheads?key=feemgr-2025"

# Get transactions
curl "http://localhost:8000/api/transactions?key=feemgr-2025"

# Get student fee status
curl "http://localhost:8000/api/studentFeeStatus?admNo=2024001&key=feemgr-2025"
```

---

## 📚 Available API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/ping` | GET | Test connection |
| `/api/login` | POST | Login user |
| `/api/students` | GET | Get all students |
| `/api/feeheads` | GET | Get fee structure |
| `/api/transactions` | GET | Get all payments |
| `/api/studentFeeStatus` | GET | Get student payment status |
| `/api/addPaymentBatch` | POST | Record payment |
| `/api/bulkPayment` | POST | Multiple payments at once |
| `/api/voidReceipt` | POST | Cancel receipt |
| `/api/unvoidReceipt` | POST | Restore receipt |

---

## 🔐 Default Credentials

**Username:** `admin`  
**Password:** `admin123`  
**API Key:** `feemgr-2025`

⚠️ **Change password after first login!**

```bash
# Use manage_db.py to change password
python manage_db.py
# Choose option 2 (Change Password)
```

---

## 🗄️ Database Location

SQLite database file: `fee_collection.db`

You can also use any SQLite browser to view data:
- DB Browser for SQLite (https://sqlitebrowser.org/)
- SQLite Viewer VS Code Extension

---

## 📖 Sample API Calls

### Add a Payment

```powershell
curl -X POST http://localhost:8000/api/addPaymentBatch `
  -H "Content-Type: application/json" `
  -d '{
    \"key\": \"feemgr-2025\",
    \"date\": \"2025-12-18\",
    \"admNo\": \"2024001\",
    \"name\": \"John Doe\",
    \"cls\": \"Class 10\",
    \"mode\": \"Cash\",
    \"items\": [
      {
        \"feeHead\": \"Tuition Fee\",
        \"amount\": 2000,
        \"fine\": 0
      }
    ]
  }'
```

### Bulk Payment

```powershell
curl -X POST http://localhost:8000/api/bulkPayment `
  -H "Content-Type: application/json" `
  -d '{
    \"key\": \"feemgr-2025\",
    \"date\": \"2025-12-18\",
    \"payments\": [
      {
        \"admNo\": \"2024001\",
        \"name\": \"Student 1\",
        \"cls\": \"Class 10\",
        \"mode\": \"Cash\",
        \"feeHeads\": [
          {\"feeHead\": \"Tuition Fee\", \"amount\": 5000, \"fine\": 0}
        ]
      }
    ]
  }'
```

---

## 💡 Tips

1. **Always use the interactive docs first** - easiest way to test
2. **Use manage_db.py** for quick data entry
3. **Keep backend running** - it must be active for API calls
4. **Check logs** - errors appear in terminal where backend is running
5. **Use API key** - Required for all protected endpoints

---

## 🆘 Troubleshooting

**Backend not responding?**
- Check if `python main.py` is running
- Should see: "Uvicorn running on http://0.0.0.0:8000"

**Can't login?**
- Username: `admin` (case-sensitive)
- Password: `admin123`

**API returns error?**
- Check API key is correct: `feemgr-2025`
- Verify JSON format in POST requests

**Database issues?**
- Delete `fee_collection.db` and run `python migrate_from_sheets.py` again
