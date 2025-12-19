"""
Import data from CSV files
Simple alternative to Google Sheets
"""
import csv
from database import SessionLocal
from models import Student, FeeHead, User
from auth import hash_password

def import_students(csv_file='students.csv'):
    """Import students from CSV"""
    db = SessionLocal()
    try:
        print(f"📋 Importing students from {csv_file}...")
        count = 0
        
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if not row.get('admNo'):
                    continue
                
                # Check if student exists
                existing = db.query(Student).filter(
                    Student.adm_no == row['admNo'].strip()
                ).first()
                
                if existing:
                    print(f"⏭️  Skipping {row['admNo']} - already exists")
                    continue
                
                student = Student(
                    adm_no=row['admNo'].strip(),
                    name=row['name'].strip(),
                    class_name=row['class'].strip(),
                    section=row.get('section', '').strip(),
                    roll_no=row.get('rollNo', '').strip(),
                    parent_name=row.get('parentName', '').strip(),
                    contact=row.get('contact', '').strip()
                )
                db.add(student)
                count += 1
                print(f"✅ Added: {student.name} ({student.adm_no})")
        
        db.commit()
        print(f"\n✅ Successfully imported {count} students!")
        
    except FileNotFoundError:
        print(f"❌ Error: {csv_file} not found!")
        print("Create a CSV file with columns: admNo,name,class,section,rollNo,parentName,contact")
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

def import_feeheads(csv_file='feeheads.csv'):
    """Import fee heads from CSV"""
    db = SessionLocal()
    try:
        print(f"💰 Importing fee heads from {csv_file}...")
        count = 0
        
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if not row.get('class') or not row.get('feeHead'):
                    continue
                
                # Check if fee head exists
                existing = db.query(FeeHead).filter(
                    FeeHead.class_name == row['class'].strip(),
                    FeeHead.fee_head == row['feeHead'].strip()
                ).first()
                
                if existing:
                    print(f"⏭️  Skipping {row['feeHead']} for {row['class']} - already exists")
                    continue
                
                fee = FeeHead(
                    class_name=row['class'].strip(),
                    fee_head=row['feeHead'].strip(),
                    amount=float(row['amount']),
                    due_date=row.get('dueDate', '').strip() or None
                )
                db.add(fee)
                count += 1
                print(f"✅ Added: {fee.fee_head} for {fee.class_name} - ₹{fee.amount}")
        
        db.commit()
        print(f"\n✅ Successfully imported {count} fee heads!")
        
    except FileNotFoundError:
        print(f"❌ Error: {csv_file} not found!")
        print("Create a CSV file with columns: class,feeHead,amount,dueDate")
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

def import_users(csv_file='users.csv'):
    """Import users from CSV"""
    db = SessionLocal()
    try:
        print(f"👥 Importing users from {csv_file}...")
        count = 0
        
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if not row.get('username'):
                    continue
                
                # Check if user exists
                existing = db.query(User).filter(
                    User.username == row['username'].strip()
                ).first()
                
                if existing:
                    print(f"⏭️  Skipping {row['username']} - already exists")
                    continue
                
                user = User(
                    username=row['username'].strip(),
                    password=hash_password(row['password'].strip()),
                    name=row['name'].strip(),
                    role=row.get('role', 'account').strip().lower(),
                    active=(row.get('active', 'Y').strip().upper() == 'Y'),
                    class_assigned=row.get('class', '').strip() or None
                )
                db.add(user)
                count += 1
                print(f"✅ Added: {user.username} ({user.role})")
        
        db.commit()
        print(f"\n✅ Successfully imported {count} users!")
        
    except FileNotFoundError:
        print(f"❌ Error: {csv_file} not found!")
        print("Create a CSV file with columns: username,password,name,role,active,class")
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

def import_all():
    """Import all CSV files"""
    print("="*60)
    print("📦 CSV Data Import Tool")
    print("="*60)
    print("\nLooking for CSV files in current directory...")
    print()
    
    import_students()
    print()
    import_feeheads()
    print()
    import_users()
    
    print("\n" + "="*60)
    print("✅ Import complete!")
    print("="*60)

def interactive_menu():
    """Interactive import menu"""
    while True:
        print("\n" + "="*60)
        print("📦 CSV Import Menu")
        print("="*60)
        print("1. Import Students (students.csv)")
        print("2. Import Fee Heads (feeheads.csv)")
        print("3. Import Users (users.csv)")
        print("4. Import All")
        print("5. Create Sample CSV Templates")
        print("6. Exit")
        print("="*60)
        
        choice = input("\nEnter your choice (1-6): ").strip()
        
        if choice == '1':
            import_students()
        elif choice == '2':
            import_feeheads()
        elif choice == '3':
            import_users()
        elif choice == '4':
            import_all()
        elif choice == '5':
            create_sample_csvs()
        elif choice == '6':
            print("\n👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice!")

def create_sample_csvs():
    """Create sample CSV templates"""
    print("\n📝 Creating sample CSV templates...")
    
    # Sample students
    with open('students_sample.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['admNo', 'name', 'class', 'section', 'rollNo', 'parentName', 'contact'])
        writer.writerow(['2024001', 'John Doe', 'Class 10', 'A', '15', 'Mr. Doe', '9876543210'])
        writer.writerow(['2024002', 'Jane Smith', 'Class 10', 'A', '16', 'Mrs. Smith', '9876543211'])
    print("✅ Created: students_sample.csv")
    
    # Sample fee heads
    with open('feeheads_sample.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['class', 'feeHead', 'amount', 'dueDate'])
        writer.writerow(['Class 10', 'Tuition Fee', '5000', '2025-04-01'])
        writer.writerow(['Class 10', 'Transport Fee', '1500', '2025-04-01'])
    print("✅ Created: feeheads_sample.csv")
    
    # Sample users
    with open('users_sample.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['username', 'password', 'name', 'role', 'active', 'class'])
        writer.writerow(['clerk1', 'clerk123', 'Front Desk Clerk', 'clerk', 'Y', ''])
        writer.writerow(['teacher1', 'teacher123', 'Class Teacher', 'teacher', 'Y', 'Class 10'])
    print("✅ Created: users_sample.csv")
    
    print("\n📋 Sample files created! Copy and modify them with your data.")
    print("Then rename them to students.csv, feeheads.csv, users.csv")

if __name__ == "__main__":
    interactive_menu()
