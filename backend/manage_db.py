"""
Database Management Script
Use this to add/modify users, students, fees directly
"""
from database import SessionLocal
from models import User, Student, FeeHead, Transaction
from auth import hash_password
from datetime import date

def add_user(username, password, name, role='account', active=True):
    """Add a new user"""
    db = SessionLocal()
    try:
        # Check if user exists
        existing = db.query(User).filter(User.username == username).first()
        if existing:
            print(f"❌ User '{username}' already exists!")
            return
        
        user = User(
            username=username,
            password=hash_password(password),
            name=name,
            role=role.lower(),
            active=active
        )
        db.add(user)
        db.commit()
        print(f"✅ User '{username}' created successfully!")
        print(f"   Role: {role}")
        print(f"   Password: {password}")
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

def change_password(username, new_password):
    """Change user password"""
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == username).first()
        if not user:
            print(f"❌ User '{username}' not found!")
            return
        
        user.password = hash_password(new_password)
        db.commit()
        print(f"✅ Password changed for '{username}'")
        print(f"   New password: {new_password}")
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

def list_users():
    """List all users"""
    db = SessionLocal()
    try:
        users = db.query(User).all()
        print("\n" + "="*60)
        print("📋 USERS LIST")
        print("="*60)
        for user in users:
            status = "✅ Active" if user.active else "❌ Inactive"
            print(f"\nUsername: {user.username}")
            print(f"Name: {user.name}")
            print(f"Role: {user.role}")
            print(f"Status: {status}")
            print(f"Created: {user.created_at}")
        print("="*60)
    finally:
        db.close()

def add_student(adm_no, name, class_name, section='', roll_no='', parent_name='', contact=''):
    """Add a new student"""
    db = SessionLocal()
    try:
        student = Student(
            adm_no=adm_no,
            name=name,
            class_name=class_name,
            section=section,
            roll_no=roll_no,
            parent_name=parent_name,
            contact=contact
        )
        db.add(student)
        db.commit()
        print(f"✅ Student '{name}' added successfully!")
        print(f"   Admission No: {adm_no}")
        print(f"   Class: {class_name}")
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

def add_fee_head(class_name, fee_head, amount, due_date=None):
    """Add a new fee head"""
    db = SessionLocal()
    try:
        fee = FeeHead(
            class_name=class_name,
            fee_head=fee_head,
            amount=amount,
            due_date=due_date
        )
        db.add(fee)
        db.commit()
        print(f"✅ Fee head '{fee_head}' added for {class_name}")
        print(f"   Amount: ₹{amount}")
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

def list_students():
    """List all students"""
    db = SessionLocal()
    try:
        students = db.query(Student).all()
        print("\n" + "="*60)
        print("📋 STUDENTS LIST")
        print("="*60)
        for student in students:
            print(f"\nAdm No: {student.adm_no}")
            print(f"Name: {student.name}")
            print(f"Class: {student.class_name} {student.section}")
            print(f"Contact: {student.contact}")
        print("="*60)
    finally:
        db.close()

def list_fee_heads():
    """List all fee heads"""
    db = SessionLocal()
    try:
        fees = db.query(FeeHead).all()
        print("\n" + "="*60)
        print("📋 FEE HEADS LIST")
        print("="*60)
        for fee in fees:
            print(f"\nClass: {fee.class_name}")
            print(f"Fee Head: {fee.fee_head}")
            print(f"Amount: ₹{fee.amount}")
            if fee.due_date:
                print(f"Due Date: {fee.due_date}")
        print("="*60)
    finally:
        db.close()

def interactive_menu():
    """Interactive menu for database management"""
    while True:
        print("\n" + "="*60)
        print("🎯 Database Management Menu")
        print("="*60)
        print("1. Add User")
        print("2. Change Password")
        print("3. List Users")
        print("4. Add Student")
        print("5. List Students")
        print("6. Add Fee Head")
        print("7. List Fee Heads")
        print("8. Exit")
        print("="*60)
        
        choice = input("\nEnter your choice (1-8): ").strip()
        
        if choice == '1':
            username = input("Username: ").strip()
            password = input("Password: ").strip()
            name = input("Full Name: ").strip()
            print("\nRoles: admin, account, teacher, clerk")
            role = input("Role (default: account): ").strip() or 'account'
            add_user(username, password, name, role)
            
        elif choice == '2':
            username = input("Username: ").strip()
            new_password = input("New Password: ").strip()
            change_password(username, new_password)
            
        elif choice == '3':
            list_users()
            
        elif choice == '4':
            adm_no = input("Admission Number: ").strip()
            name = input("Student Name: ").strip()
            class_name = input("Class (e.g., Class 10): ").strip()
            section = input("Section (optional): ").strip()
            roll_no = input("Roll Number (optional): ").strip()
            parent_name = input("Parent Name (optional): ").strip()
            contact = input("Contact (optional): ").strip()
            add_student(adm_no, name, class_name, section, roll_no, parent_name, contact)
            
        elif choice == '5':
            list_students()
            
        elif choice == '6':
            class_name = input("Class (e.g., Class 10): ").strip()
            fee_head = input("Fee Head (e.g., Tuition Fee): ").strip()
            amount = float(input("Amount: ").strip())
            add_fee_head(class_name, fee_head, amount)
            
        elif choice == '7':
            list_fee_heads()
            
        elif choice == '8':
            print("\n👋 Goodbye!")
            break
            
        else:
            print("❌ Invalid choice!")

if __name__ == "__main__":
    print("="*60)
    print("📦 Fee Collection System - Database Manager")
    print("="*60)
    interactive_menu()
