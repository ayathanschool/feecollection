# 📝 Adding Real Data - Simple Method

## Option 1: Add Data Directly (No Google Sheets)

If you want to skip Google Sheets and add data directly:

### Using the Interactive Database Manager

```powershell
cd "d:\Backup app\fee-collection-proxy\fee-collection-proxy\backend"
python manage_db.py
```

Then follow the menu:
- Choose **4** to add students
- Choose **6** to add fee heads
- Choose **1** to add users

---

## Option 2: Bulk Import from CSV

### Step 1: Create CSV Files

Create these files in the `backend` folder:

**students.csv**
```csv
admNo,name,class,section,rollNo,parentName,contact
2024001,John Doe,Class 10,A,15,Mr. Doe,9876543210
2024002,Jane Smith,Class 10,A,16,Mrs. Smith,9876543211
2024003,Bob Johnson,Class 9,B,20,Mr. Johnson,9876543212
```

**feeheads.csv**
```csv
class,feeHead,amount,dueDate
Class 10,Tuition Fee,5000,2025-04-01
Class 10,Transport Fee,1500,2025-04-01
Class 10,Exam Fee,800,2025-03-15
Class 9,Tuition Fee,4500,2025-04-01
Class 9,Transport Fee,1500,2025-04-01
```

### Step 2: Create Import Script
