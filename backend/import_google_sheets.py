"""
Direct import from Google Sheets - No prompts
"""
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from database import SessionLocal, init_db
from models import Student, FeeHead, Transaction, User
from auth import hash_password
from datetime import datetime
import os

# Your Google Sheets URL
SPREADSHEET_URL = "https://docs.google.com/spreadsheets/d/1Q5FTqOPDrlzDGztv1zyIYl-WMIHWONzzbmH_RfyRRvs/edit"

def main():
    print("="*60)
    print("📦 Importing from Google Sheets")
    print("="*60)
    
    # Initialize database
    print("\n🔧 Setting up database...")
    init_db()
    db = SessionLocal()
    
    try:
        # Connect to Google Sheets
        print("🔗 Connecting to Google Sheets...")
        scope = [
            'https://spreadsheets.google.com/feeds',
            'https://www.googleapis.com/auth/drive'
        ]
        creds = ServiceAccountCredentials.from_json_keyfile_name('credentials.json', scope)
        client = gspread.authorize(creds)
        sheet = client.open_by_url(SPREADSHEET_URL)
        print(f"✅ Connected to: {sheet.title}")
        
        # Import Students
        print("\n📋 Importing Students...")
        worksheet = sheet.worksheet('Students')
        records = worksheet.get_all_records()
        student_count = 0
        
        for record in records:
            if not record.get('admNo'):
                continue
            
            adm_no = str(record.get('admNo', '')).strip()
            
            # Check if exists
            existing = db.query(Student).filter(Student.adm_no == adm_no).first()
            if existing:
                print(f"⏭️  {adm_no} already exists")
                continue
            
            student = Student(
                adm_no=adm_no,
                name=str(record.get('name', '')).strip(),
                class_name=str(record.get('class', '')).strip(),
                section=str(record.get('section', '')).strip(),
                roll_no=str(record.get('rollNo', '')).strip(),
                parent_name=str(record.get('parentName', '')).strip(),
                contact=str(record.get('phone', '') or record.get('contact', '')).strip()
            )
            db.add(student)
            student_count += 1
            print(f"✅ Added: {student.name} ({student.adm_no})")
        
        db.commit()
        print(f"\n✅ Imported {student_count} students")
        
        # Import Fee Heads
        print("\n💰 Importing Fee Heads...")
        worksheet = sheet.worksheet('FeeHeads')
        records = worksheet.get_all_records()
        fee_count = 0
        
        for record in records:
            if not record.get('feeHead') or not record.get('class'):
                continue
            
            class_name = str(record.get('class', '')).strip()
            fee_head = str(record.get('feeHead', '')).strip()
            
            # Check if exists
            existing = db.query(FeeHead).filter(
                FeeHead.class_name == class_name,
                FeeHead.fee_head == fee_head
            ).first()
            if existing:
                print(f"⏭️  {fee_head} for {class_name} already exists")
                continue
            
            # Parse due date
            due_date_str = str(record.get('dueDate', '')).strip()
            due_date_obj = None
            if due_date_str:
                try:
                    if '/' in due_date_str:
                        due_date_obj = datetime.strptime(due_date_str, '%m/%d/%Y').date()
                    elif '-' in due_date_str:
                        due_date_obj = datetime.strptime(due_date_str, '%Y-%m-%d').date()
                except:
                    pass
            
            fee = FeeHead(
                class_name=class_name,
                fee_head=fee_head,
                amount=float(record.get('amount', 0)),
                due_date=due_date_obj
            )
            db.add(fee)
            fee_count += 1
            print(f"✅ Added: {fee.fee_head} for {fee.class_name} - ₹{fee.amount}")
        
        db.commit()
        print(f"\n✅ Imported {fee_count} fee heads")
        
        # Import Users
        print("\n👥 Importing Users...")
        worksheet = sheet.worksheet('Users')
        records = worksheet.get_all_records()
        user_count = 0
        
        for record in records:
            if not record.get('username'):
                continue
            
            username = str(record.get('username', '')).strip()
            
            # Check if exists
            existing = db.query(User).filter(User.username == username).first()
            if existing:
                print(f"⏭️  {username} already exists")
                continue
            
            user = User(
                username=username,
                password=hash_password(str(record.get('password', '')).strip()),
                name=str(record.get('name', '')).strip(),
                role=str(record.get('role', 'account')).strip().lower(),
                active=(str(record.get('active', 'Y')).strip().upper() == 'Y'),
                class_assigned=str(record.get('class', '')).strip() or None
            )
            db.add(user)
            user_count += 1
            print(f"✅ Added: {user.username} ({user.role})")
        
        db.commit()
        print(f"\n✅ Imported {user_count} users")
        
        # Import Transactions
        print("\n💵 Importing Transactions...")
        worksheet = sheet.worksheet('Transactions')
        records = worksheet.get_all_records()
        tx_count = 0
        
        for record in records:
            if not record.get('ReceiptNo'):
                continue
            
            receipt_no = str(record.get('ReceiptNo', '')).strip()
            
            # Check if exists
            existing = db.query(Transaction).filter(
                Transaction.receipt_no == receipt_no
            ).first()
            if existing:
                print(f"⏭️  Receipt {receipt_no} already exists")
                continue
            
            # Parse date
            date_str = str(record.get('Date', '')).strip()
            try:
                if '/' in date_str:
                    tx_date = datetime.strptime(date_str, '%m/%d/%Y').date()
                elif '-' in date_str:
                    tx_date = datetime.strptime(date_str, '%Y-%m-%d').date()
                else:
                    tx_date = datetime.now().date()
            except:
                tx_date = datetime.now().date()
            
            # Parse amount and fine
            try:
                amount = float(record.get('Amount', 0) or 0)
            except:
                amount = 0
            
            try:
                fine = float(record.get('Fine', 0) or 0)
            except:
                fine = 0
            
            transaction = Transaction(
                date=tx_date,
                receipt_no=receipt_no,
                adm_no=str(record.get('AdmNo', '')).strip(),
                name=str(record.get('Name', '')).strip(),
                class_name=str(record.get('Class', '')).strip(),
                fee_head=str(record.get('FeeHead', '')).strip(),
                amount=amount,
                fine=fine,
                mode=str(record.get('Mode', 'Cash')).strip(),
                void=(str(record.get('Void', '')).strip().upper() == 'Y')
            )
            db.add(transaction)
            tx_count += 1
            print(f"✅ Added: {transaction.receipt_no} - {transaction.name} - ₹{transaction.amount}")
        
        db.commit()
        print(f"\n✅ Imported {tx_count} transactions")
        
        print("\n" + "="*60)
        print("✅ Import Complete!")
        print("="*60)
        print(f"Students: {student_count}")
        print(f"Fee Heads: {fee_count}")
        print(f"Users: {user_count}")
        print(f"Transactions: {tx_count}")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()
