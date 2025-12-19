"""
Migration script to import data from Google Sheets to SQLite database
Run this once to migrate your existing data
"""
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from sqlalchemy.orm import Session
from database import SessionLocal, init_db
from models import Student, FeeHead, Transaction, User
from auth import hash_password
from datetime import datetime
import os

# Google Sheets Configuration
SPREADSHEET_URL = os.getenv("SPREADSHEET_URL", "YOUR_SPREADSHEET_URL_HERE")

def connect_to_sheets():
    """Connect to Google Sheets"""
    scope = [
        'https://spreadsheets.google.com/feeds',
        'https://www.googleapis.com/auth/drive'
    ]
    
    # You'll need to create a service account and download credentials.json
    # Instructions: https://docs.gspread.org/en/latest/oauth2.html
    creds = ServiceAccountCredentials.from_json_keyfile_name('credentials.json', scope)
    client = gspread.authorize(creds)
    
    return client.open_by_url(SPREADSHEET_URL)

def migrate_students(db: Session, sheet):
    """Migrate students from Google Sheets"""
    print("📋 Migrating Students...")
    try:
        worksheet = sheet.worksheet('Students')
        records = worksheet.get_all_records()
        
        count = 0
        for record in records:
            if not record.get('admNo'):
                continue
                
            student = Student(
                adm_no=str(record.get('admNo', '')).strip(),
                name=str(record.get('name', '')).strip(),
                class_name=str(record.get('class', '')).strip(),
                section=str(record.get('section', '')).strip(),
                roll_no=str(record.get('rollNo', '')).strip(),
                parent_name=str(record.get('parentName', '')).strip(),
                # Support both 'phone' and 'contact' column names
                contact=str(record.get('phone', '') or record.get('contact', '')).strip()
            )
            
            # Check if student already exists
            existing = db.query(Student).filter(Student.adm_no == student.adm_no).first()
            if not existing:
                db.add(student)
                count += 1
        
        db.commit()
        print(f"✅ Migrated {count} students")
    except Exception as e:
        print(f"❌ Error migrating students: {e}")
        db.rollback()

def migrate_feeheads(db: Session, sheet):
    """Migrate fee heads from Google Sheets"""
    print("📋 Migrating Fee Heads...")
    try:
        worksheet = sheet.worksheet('FeeHeads')
        records = worksheet.get_all_records()
        
        count = 0
        for record in records:
            if not record.get('class') or not record.get('feeHead'):
                continue
                
            due_date = None
            if record.get('dueDate'):
                try:
                    due_date = datetime.strptime(str(record['dueDate']), '%Y-%m-%d').date()
                except:
                    pass
            
            feehead = FeeHead(
                class_name=str(record.get('class', '')).strip(),
                fee_head=str(record.get('feeHead', '')).strip(),
                amount=float(record.get('amount', 0)),
                due_date=due_date
            )
            
            db.add(feehead)
            count += 1
        
        db.commit()
        print(f"✅ Migrated {count} fee heads")
    except Exception as e:
        print(f"❌ Error migrating fee heads: {e}")
        db.rollback()

def migrate_transactions(db: Session, sheet):
    """Migrate transactions from Google Sheets"""
    print("📋 Migrating Transactions...")
    try:
        worksheet = sheet.worksheet('Transactions')
        records = worksheet.get_all_records()
        
        count = 0
        for record in records:
            if not record.get('admNo') or not record.get('receiptNo'):
                continue
            
            # Parse date
            trans_date = datetime.now().date()
            if record.get('date'):
                try:
                    trans_date = datetime.strptime(str(record['date']), '%Y-%m-%d').date()
                except:
                    pass
            
            # Check if voided
            void_value = str(record.get('void', '')).strip().upper()
            is_void = void_value.startswith('Y')
            
            transaction = Transaction(
                date=trans_date,
                receipt_no=str(record.get('receiptNo', '')).strip(),
                adm_no=str(record.get('admNo', '')).strip(),
                name=str(record.get('name', '')).strip(),
                class_name=str(record.get('class', '')).strip(),
                fee_head=str(record.get('feeHead', '')).strip(),
                amount=float(record.get('amount', 0)),
                fine=float(record.get('fine', 0)),
                mode=str(record.get('mode', 'Cash')).strip(),
                void=is_void
            )
            
            db.add(transaction)
            count += 1
        
        db.commit()
        print(f"✅ Migrated {count} transactions")
    except Exception as e:
        print(f"❌ Error migrating transactions: {e}")
        db.rollback()

def migrate_users(db: Session, sheet):
    """Migrate users from Google Sheets"""
    print("📋 Migrating Users...")
    try:
        worksheet = sheet.worksheet('Users')
        records = worksheet.get_all_records()
        
        count = 0
        for record in records:
            if not record.get('username'):
                continue
            
            # Check if active
            active_value = str(record.get('active', 'Y')).strip().upper()
            is_active = active_value.startswith('Y')
            
            # Hash the password
            plain_password = str(record.get('password', 'password123'))
            hashed_password = hash_password(plain_password)
            
            user = User(
                username=str(record.get('username', '')).strip(),
                password=hashed_password,
                name=str(record.get('name', '')).strip(),
                role=str(record.get('role', 'account')).strip().lower(),
                active=is_active,
                class_assigned=str(record.get('class', '')).strip()
            )
            
            # Check if user already exists
            existing = db.query(User).filter(User.username == user.username).first()
            if not existing:
                db.add(user)
                count += 1
        
        db.commit()
        print(f"✅ Migrated {count} users")
    except Exception as e:
        print(f"❌ Error migrating users: {e}")
        db.rollback()

def create_default_admin(db: Session):
    """Create a default admin user if no users exist"""
    user_count = db.query(User).count()
    if user_count == 0:
        print("📋 Creating default admin user...")
        admin = User(
            username="admin",
            password=hash_password("admin123"),
            name="Administrator",
            role="admin",
            active=True
        )
        db.add(admin)
        db.commit()
        print("✅ Default admin created (username: admin, password: admin123)")
        print("⚠️  IMPORTANT: Change this password after first login!")

def main():
    """Main migration function"""
    print("=" * 60)
    print("📦 Fee Collection System - Data Migration Tool")
    print("=" * 60)
    print()
    
    # Initialize database
    init_db()
    db = SessionLocal()
    
    try:
        # Option 1: Migrate from Google Sheets
        use_sheets = input("Do you want to migrate from Google Sheets? (y/n): ").strip().lower()
        
        if use_sheets == 'y':
            print("\n📝 To use Google Sheets migration:")
            print("1. Create a service account in Google Cloud Console")
            print("2. Download credentials.json and place it in the backend folder")
            print("3. Share your spreadsheet with the service account email")
            print()
            
            proceed = input("Have you completed the above steps? (y/n): ").strip().lower()
            if proceed == 'y':
                sheet = connect_to_sheets()
                migrate_students(db, sheet)
                migrate_feeheads(db, sheet)
                migrate_transactions(db, sheet)
                migrate_users(db, sheet)
            else:
                print("❌ Migration cancelled")
        else:
            print("\n📋 Creating sample data...")
            create_default_admin(db)
            
            # Create sample student
            sample_student = Student(
                adm_no="2024001",
                name="Sample Student",
                class_name="Class 10",
                section="A",
                roll_no="1",
                parent_name="Parent Name",
                contact="1234567890"
            )
            db.add(sample_student)
            
            # Create sample fee head
            sample_fee = FeeHead(
                class_name="Class 10",
                fee_head="Tuition Fee",
                amount=5000.0,
                due_date=datetime(2025, 1, 31).date()
            )
            db.add(sample_fee)
            
            db.commit()
            print("✅ Sample data created!")
        
        print()
        print("=" * 60)
        print("✅ Migration completed successfully!")
        print("=" * 60)
        print()
        print("🚀 Next steps:")
        print("1. Run: python main.py")
        print("2. Open browser: http://localhost:8000")
        print("3. Test with: http://localhost:8000/api/ping")
        print()
        
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()
