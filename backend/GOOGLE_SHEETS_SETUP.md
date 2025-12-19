# 📊 Using Google Sheets with Python Backend

## ✅ Yes, You Can Keep Using Google Sheets!

Your Python backend can sync data FROM Google Sheets. This means:
- ✅ Keep your existing Google Sheets
- ✅ Python backend reads data from Sheets
- ✅ All transactions are saved to SQLite (fast and reliable)
- ✅ You can sync updates from Sheets anytime

---

## 🔧 Setup Guide (Step-by-Step)

### Step 1: Get Your Spreadsheet URL

1. Open your Google Sheets
2. Copy the URL from browser (looks like):
   ```
   https://docs.google.com/spreadsheets/d/1abc123xyz.../edit
   ```

### Step 2: Create Google Cloud Project

1. Go to: https://console.cloud.google.com/
2. Click "New Project"
3. Name it: "Fee Collection App"
4. Click "Create"

### Step 3: Enable Google Sheets API

1. In your project, go to **APIs & Services** → **Enable APIs**
2. Search for "Google Sheets API"
3. Click "Enable"
4. Search for "Google Drive API"
5. Click "Enable"

### Step 4: Create Service Account

1. Go to **APIs & Services** → **Credentials**
2. Click **Create Credentials** → **Service Account**
3. Name: "fee-collection-service"
4. Click "Create and Continue"
5. Skip role selection (click "Continue")
6. Click "Done"

### Step 5: Generate Credentials

1. Click on the service account you just created
2. Go to **Keys** tab
3. Click **Add Key** → **Create New Key**
4. Choose **JSON** format
5. Click "Create"
6. A file will download (rename it to `credentials.json`)

### Step 6: Share Google Sheet with Service Account

1. Open the downloaded `credentials.json`
2. Find the email address (looks like):
   ```
   fee-collection-service@your-project.iam.gserviceaccount.com
   ```
3. Open your Google Sheet
4. Click "Share" button
5. Paste the service account email
6. Give **Viewer** permission (Python only reads, doesn't write)
7. Uncheck "Notify people"
8. Click "Share"

### Step 7: Move credentials.json to Backend Folder

Move the `credentials.json` file to:
```
d:\Backup app\fee-collection-proxy\fee-collection-proxy\backend\credentials.json
```

### Step 8: Update .env File

Add your spreadsheet URL to `.env`:

```env
DATABASE_URL=sqlite:///./fee_collection.db
API_KEY=feemgr-2025
SPREADSHEET_URL=https://docs.google.com/spreadsheets/d/YOUR_SHEET_ID_HERE/edit
```

---

## 🚀 Sync Data from Google Sheets

Once setup is complete:

```powershell
cd "d:\Backup app\fee-collection-proxy\fee-collection-proxy\backend"
python migrate_from_sheets.py
```

This will:
- ✅ Read all Students from Google Sheets
- ✅ Read all FeeHeads from Google Sheets
- ✅ Read all Transactions from Google Sheets
- ✅ Read all Users from Google Sheets
- ✅ Import everything into SQLite database

---

## 🔄 Re-sync Anytime

Run the migration script again to sync new data:

```powershell
python migrate_from_sheets.py
```

**Note:** It won't create duplicates - only adds new records!

---

## 📋 Google Sheets Format

Your sheets should have these columns:

### Students Sheet
| admNo | name | class | section | rollNo | parentName | contact |
|-------|------|-------|---------|--------|------------|---------|
| 2024001 | John Doe | Class 10 | A | 15 | Mr. Doe | 9876543210 |

### FeeHeads Sheet
| class | feeHead | amount | dueDate |
|-------|---------|--------|---------|
| Class 10 | Tuition Fee | 5000 | 2025-04-01 |
| Class 10 | Transport Fee | 1500 | 2025-04-01 |

### Transactions Sheet
| date | receiptNo | admNo | name | class | feeHead | amount | fine | mode | void |
|------|-----------|-------|------|-------|---------|--------|------|------|------|
| 2025-01-15 | R00001 | 2024001 | John Doe | Class 10 | Tuition Fee | 2000 | 0 | Cash | |

### Users Sheet
| username | password | name | role | active | class |
|----------|----------|------|------|--------|-------|
| admin | admin123 | Admin User | admin | Y | |
| clerk1 | clerk123 | Front Desk | clerk | Y | |

---

## 🎯 Hybrid Approach (Recommended!)

**Best Practice:**
1. ✅ Keep Students and FeeHeads in Google Sheets (easy to manage)
2. ✅ Store Transactions in SQLite (fast, no conflicts)
3. ✅ Sync Students/FeeHeads weekly from Sheets
4. ✅ All new payments go directly to SQLite

This gives you:
- Easy student/fee management in familiar Google Sheets
- Fast payment processing with Python
- No conflicts or sync issues

---

## ⚠️ Important Notes

### Google Sheets is READ-ONLY
- Python backend **reads** from Google Sheets
- All new transactions are **saved to SQLite only**
- To add new students: Add to Google Sheet, then re-sync

### Why Not Write to Google Sheets?
- Google Sheets API is slow (hundreds of ms per write)
- SQLite is instant (microseconds)
- Avoids conflicts when multiple users collect fees
- More reliable for payment records

### Updating Students/Fees
1. Edit in Google Sheets
2. Run `python migrate_from_sheets.py` to sync
3. Backend automatically uses updated data

---

## 🆘 Troubleshooting

**Error: "credentials.json not found"**
- Make sure you moved the file to backend folder
- Check filename is exactly `credentials.json`

**Error: "Permission denied"**
- Make sure you shared the Sheet with service account email
- Check the email address in credentials.json

**Error: "Worksheet 'Students' not found"**
- Make sure your sheet tabs are named exactly:
  - Students
  - FeeHeads
  - Transactions
  - Users

**No data imported**
- Check your Google Sheet has the correct column names
- First row should be headers (admNo, name, class, etc.)

---

## 🎉 You're All Set!

After setup, your system will:
- ✅ Use Google Sheets for master student/fee data
- ✅ Store all payments in fast SQLite database
- ✅ Sync student updates whenever you want
- ✅ Work offline (after initial sync)
