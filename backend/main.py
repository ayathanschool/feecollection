"""
Fee Collection Management System - FastAPI Backend
A complete rewrite of the Google Apps Script backend in Python
"""
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime, date
import os
from sqlalchemy.orm import Session

from database import get_db, init_db
from models import Student, FeeHead, Transaction, User
from auth import verify_api_key, hash_password, verify_password

# Initialize FastAPI app
app = FastAPI(
    title="Fee Collection API",
    description="School fee collection management system",
    version="2.0.0"
)

# CORS configuration - allow your frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Key from environment or default
API_KEY = os.getenv("API_KEY", "feemgr-2025")

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_db()
    print("✅ Database initialized successfully")

# ==================== Pydantic Models ====================

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    ok: bool
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

class PaymentItem(BaseModel):
    feeHead: str
    amount: float
    fine: float = 0

class AddPaymentRequest(BaseModel):
    date: Optional[str] = None
    admNo: str
    name: str
    cls: str
    mode: str = "Cash"
    items: List[PaymentItem]

class BulkPaymentStudent(BaseModel):
    admNo: str
    name: str
    cls: str
    feeHeads: List[PaymentItem]
    mode: str = "Cash"

class BulkPaymentRequest(BaseModel):
    date: Optional[str] = None
    payments: List[BulkPaymentStudent]

class VoidReceiptRequest(BaseModel):
    receiptNo: str

# ==================== Helper Functions ====================

def get_next_receipt_no(db: Session) -> str:
    """Generate next sequential receipt number"""
    last_transaction = db.query(Transaction).order_by(
        Transaction.id.desc()
    ).first()
    
    if not last_transaction or not last_transaction.receipt_no:
        return "R00001"
    
    # Extract number from receipt (e.g., R00123 -> 123)
    import re
    match = re.match(r'R(\d+)', last_transaction.receipt_no)
    if match:
        next_num = int(match.group(1)) + 1
        return f"R{next_num:05d}"
    return "R00001"

def get_payment_status(db: Session, adm_no: str, fee_head: str, expected_amount: Optional[float] = None) -> Dict:
    """Get payment status for a specific fee head - supports partial payments"""
    transactions = db.query(Transaction).filter(
        Transaction.adm_no == adm_no.strip(),
        Transaction.fee_head == fee_head.strip(),
        Transaction.void.is_(False)
    ).all()
    
    total_paid = sum(t.amount for t in transactions)
    total_fine = sum(t.fine for t in transactions)
    
    payments = [{
        "date": t.date.isoformat() if t.date else "",
        "receiptNo": t.receipt_no,
        "amount": t.amount,
        "fine": t.fine
    } for t in transactions]
    
    is_fully_paid = total_paid >= expected_amount if expected_amount else total_paid > 0
    balance = max(0, expected_amount - total_paid) if expected_amount else 0
    
    return {
        "totalPaid": total_paid,
        "totalFine": total_fine,
        "payments": payments,
        "isFullyPaid": is_fully_paid,
        "balance": balance
    }

# ==================== API Endpoints ====================

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"ok": True, "message": "Fee Collection API is running", "version": "2.0.0"}

@app.get("/api/ping")
async def ping():
    """Quick health check without authentication"""
    return {"ok": True}

@app.post("/api/ping")
async def ping_post():
    """Quick health check POST without authentication"""
    return {"ok": True}

@app.post("/api/login")
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate user and return session info"""
    if not request.username:
        raise HTTPException(status_code=400, detail="missing_username")
    
    user = db.query(User).filter(
        User.username.ilike(request.username)
    ).first()
    
    if not user:
        raise HTTPException(status_code=401, detail="invalid_credentials")
    
    if not user.active:
        raise HTTPException(status_code=403, detail="account_disabled")
    
    # Verify password
    if not verify_password(request.password, user.password):
        raise HTTPException(status_code=401, detail="invalid_credentials")
    
    # Define permissions based on role
    permissions = []
    role = user.role.lower() if user.role else 'account'
    
    if role == 'admin':
        permissions = [
            'manage_users', 'view_reports', 'manage_fees', 'manage_students',
            'collect_payments', 'view_payments', 'void_receipts', 'bulk_operations'
        ]
    elif role == 'account':
        permissions = [
            'collect_payments', 'view_payments', 'view_reports', 'void_receipts',
            'bulk_operations'
        ]
    elif role == 'teacher':
        permissions = ['view_class_students', 'send_reminders']
    elif role == 'clerk':
        permissions = ['collect_payments', 'view_payments']
    
    session = {
        "name": user.name or user.username,
        "role": role,
        "class": user.class_assigned or "",
        "permissions": permissions
    }
    
    return {"ok": True, "result": session}

@app.get("/api/students")
async def get_students(key: str, db: Session = Depends(get_db)):
    """Get all students"""
    verify_api_key(key, API_KEY)
    
    students = db.query(Student).all()
    data = [{
        "admNo": s.adm_no,
        "name": s.name,
        "class": s.class_name,
        "section": s.section,
        "rollNo": s.roll_no,
        "parentName": s.parent_name,
        "contact": s.contact
    } for s in students]
    
    return {"ok": True, "data": data}

@app.get("/api/feeheads")
async def get_feeheads(key: str, db: Session = Depends(get_db)):
    """Get all fee heads"""
    verify_api_key(key, API_KEY)
    
    feeheads = db.query(FeeHead).all()
    data = [{
        "class": f.class_name,
        "feeHead": f.fee_head,
        "amount": f.amount,
        "dueDate": f.due_date.isoformat() if f.due_date else None
    } for f in feeheads]
    
    return {"ok": True, "data": data}

@app.get("/api/transactions")
async def get_transactions(key: str, db: Session = Depends(get_db)):
    """Get all transactions"""
    verify_api_key(key, API_KEY)
    
    transactions = db.query(Transaction).all()
    data = [{
        "date": t.date.isoformat() if t.date else "",
        "receiptNo": t.receipt_no,
        "admNo": t.adm_no,
        "name": t.name,
        "class": t.class_name,
        "feeHead": t.fee_head,
        "amount": t.amount,
        "fine": t.fine,
        "mode": t.mode,
        "void": "Y" if t.void else ""
    } for t in transactions]
    
    return {"ok": True, "data": data}

@app.get("/api/users")
async def get_users(key: str, db: Session = Depends(get_db)):
    """Get all users"""
    verify_api_key(key, API_KEY)
    
    users = db.query(User).all()
    data = [{
        "username": u.username,
        "name": u.name,
        "role": u.role,
        "active": "Y" if u.active else "N",
        "class": u.class_assigned
    } for u in users]
    
    return {"ok": True, "data": data}

@app.get("/api/studentFeeStatus")
async def get_student_fee_status(admNo: str, key: str, db: Session = Depends(get_db)):
    """Get comprehensive fee status for a student"""
    verify_api_key(key, API_KEY)
    
    if not admNo:
        raise HTTPException(status_code=400, detail="missing_admission_number")
    
    student = db.query(Student).filter(Student.adm_no == admNo.strip()).first()
    if not student:
        raise HTTPException(status_code=404, detail="student_not_found")
    
    # Get fee structure for student's class
    feeheads = db.query(FeeHead).filter(
        FeeHead.class_name == student.class_name
    ).all()
    
    # Get transactions for this student
    transactions = db.query(Transaction).filter(
        Transaction.adm_no == admNo.strip(),
        Transaction.void.is_(False)
    ).all()
    
    # Check payment status for each fee head
    fee_status = []
    for fee in feeheads:
        status = get_payment_status(db, admNo, fee.fee_head, fee.amount)
        fee_status.append({
            "feeHead": fee.fee_head,
            "expectedAmount": fee.amount,
            "dueDate": fee.due_date.isoformat() if fee.due_date else None,
            "paid": status["isFullyPaid"],
            "partiallyPaid": status["totalPaid"] > 0 and not status["isFullyPaid"],
            "amountPaid": status["totalPaid"],
            "balance": status["balance"],
            "totalFine": status["totalFine"],
            "payments": status["payments"]
        })
    
    # Calculate summary
    total_expected = sum(f["expectedAmount"] for f in fee_status)
    total_paid = sum(f["amountPaid"] for f in fee_status)
    total_balance = sum(f["balance"] for f in fee_status)
    total_fine = sum(f["totalFine"] for f in fee_status)
    
    return {
        "ok": True,
        "student": {
            "admNo": student.adm_no,
            "name": student.name,
            "class": student.class_name
        },
        "feeStatus": fee_status,
        "summary": {
            "totalExpected": total_expected,
            "totalPaid": total_paid,
            "totalBalance": total_balance,
            "totalFine": total_fine,
            "totalPayments": len(transactions),
            "paymentComplete": all(f["paid"] for f in fee_status),
            "hasPartialPayments": any(f["partiallyPaid"] for f in fee_status),
            "grandTotal": total_expected + total_fine
        }
    }

@app.post("/api/addPaymentBatch")
async def add_payment_batch(request: AddPaymentRequest, key: str, db: Session = Depends(get_db)):
    """Add payment for a student"""
    verify_api_key(key, API_KEY)
    
    if not request.items:
        raise HTTPException(status_code=400, detail="no_items")
    
    # Get fee structure for validation
    feeheads = db.query(FeeHead).filter(
        FeeHead.class_name == request.cls
    ).all()
    
    # Check for fully paid fees
    fully_paid_items = []
    partial_payment_info = []
    
    for item in request.items:
        # Find expected amount
        fee_structure = next(
            (f for f in feeheads if f.fee_head.strip().lower() == item.feeHead.strip().lower()),
            None
        )
        expected_amount = fee_structure.amount if fee_structure else None
        
        status = get_payment_status(db, request.admNo, item.feeHead, expected_amount)
        
        if status["isFullyPaid"]:
            fully_paid_items.append(item.feeHead)
        elif status["totalPaid"] > 0:
            partial_payment_info.append({
                "feeHead": item.feeHead,
                "previouslyPaid": status["totalPaid"],
                "newPayment": item.amount,
                "balance": max(0, (expected_amount or 0) - status["totalPaid"] - item.amount)
            })
    
    if fully_paid_items:
        raise HTTPException(
            status_code=400,
            detail={
                "error": "already_fully_paid",
                "message": f"The following fees are already fully paid: {', '.join(fully_paid_items)}",
                "fullyPaidItems": fully_paid_items
            }
        )
    
    # Generate receipt number
    receipt_no = get_next_receipt_no(db)
    payment_date = datetime.fromisoformat(request.date) if request.date else datetime.now()
    
    # Create transaction records
    for item in request.items:
        transaction = Transaction(
            date=payment_date.date(),
            receipt_no=receipt_no,
            adm_no=request.admNo.strip(),
            name=request.name,
            class_name=request.cls,
            fee_head=item.feeHead.strip(),
            amount=item.amount,
            fine=item.fine,
            mode=request.mode,
            void=False
        )
        db.add(transaction)
    
    db.commit()
    
    response = {
        "ok": True,
        "receiptNo": receipt_no,
        "date": payment_date.date().isoformat()
    }
    
    if partial_payment_info:
        response["partialPayments"] = partial_payment_info
    
    return response

@app.post("/api/bulkPayment")
async def bulk_payment(request: BulkPaymentRequest, key: str, db: Session = Depends(get_db)):
    """Process bulk payments for multiple students"""
    verify_api_key(key, API_KEY)
    
    if not request.payments:
        raise HTTPException(status_code=400, detail="no_payments")
    
    payment_date = datetime.fromisoformat(request.date) if request.date else datetime.now()
    results = []
    
    for payment in request.payments:
        student_result = {
            "admNo": payment.admNo,
            "name": payment.name,
            "receiptNo": None,
            "status": "pending",
            "errors": [],
            "success": False
        }
        
        try:
            if not payment.admNo or not payment.name or not payment.feeHeads:
                student_result["status"] = "error"
                student_result["errors"].append("Invalid payment data")
                results.append(student_result)
                continue
            
            # Get fee structure
            feeheads = db.query(FeeHead).filter(
                FeeHead.class_name == payment.cls
            ).all()
            
            # Check for fully paid fees
            fully_paid_fees = []
            for fee_item in payment.feeHeads:
                fee_structure = next(
                    (f for f in feeheads if f.fee_head.strip().lower() == fee_item.feeHead.strip().lower()),
                    None
                )
                expected_amount = fee_structure.amount if fee_structure else None
                status = get_payment_status(db, payment.admNo, fee_item.feeHead, expected_amount)
                
                if status["isFullyPaid"]:
                    fully_paid_fees.append(fee_item.feeHead)
            
            if fully_paid_fees:
                student_result["status"] = "fully_paid"
                student_result["errors"].append(f"Already fully paid: {', '.join(fully_paid_fees)}")
                results.append(student_result)
                continue
            
            # Generate receipt
            receipt_no = get_next_receipt_no(db)
            student_result["receiptNo"] = receipt_no
            
            # Create transactions
            for fee_item in payment.feeHeads:
                transaction = Transaction(
                    date=payment_date.date(),
                    receipt_no=receipt_no,
                    adm_no=payment.admNo.strip(),
                    name=payment.name,
                    class_name=payment.cls,
                    fee_head=fee_item.feeHead.strip(),
                    amount=fee_item.amount,
                    fine=fee_item.fine,
                    mode=payment.mode,
                    void=False
                )
                db.add(transaction)
            
            db.commit()
            
            student_result["status"] = "success"
            student_result["success"] = True
            
        except Exception as e:
            student_result["status"] = "error"
            student_result["errors"].append(str(e))
            db.rollback()
        
        results.append(student_result)
    
    return {
        "ok": True,
        "results": results,
        "successCount": sum(1 for r in results if r["success"]),
        "totalCount": len(results),
        "date": payment_date.date().isoformat()
    }

@app.post("/api/voidReceipt")
async def void_receipt(request: VoidReceiptRequest, key: str, db: Session = Depends(get_db)):
    """Mark a receipt as void"""
    verify_api_key(key, API_KEY)
    
    if not request.receiptNo:
        raise HTTPException(status_code=400, detail="missing_receiptNo")
    
    transactions = db.query(Transaction).filter(
        Transaction.receipt_no == request.receiptNo
    ).all()
    
    if not transactions:
        raise HTTPException(status_code=404, detail="receipt_not_found")
    
    for transaction in transactions:
        transaction.void = True
    
    db.commit()
    
    return {"ok": True}

@app.post("/api/unvoidReceipt")
async def unvoid_receipt(request: VoidReceiptRequest, key: str, db: Session = Depends(get_db)):
    """Unmark a receipt as void"""
    verify_api_key(key, API_KEY)
    
    if not request.receiptNo:
        raise HTTPException(status_code=400, detail="missing_receiptNo")
    
    transactions = db.query(Transaction).filter(
        Transaction.receipt_no == request.receiptNo
    ).all()
    
    if not transactions:
        raise HTTPException(status_code=404, detail="receipt_not_found")
    
    for transaction in transactions:
        transaction.void = False
    
    db.commit()
    
    return {"ok": True}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
