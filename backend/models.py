"""
SQLAlchemy database models
"""
from sqlalchemy import Column, Integer, String, Float, Date, Boolean, DateTime, Text
from sqlalchemy.sql import func
from database import Base

class Student(Base):
    """Student model"""
    __tablename__ = "students"
    
    id = Column(Integer, primary_key=True, index=True)
    adm_no = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    class_name = Column(String, nullable=False)
    section = Column(String)
    roll_no = Column(String)
    parent_name = Column(String)
    contact = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<Student {self.adm_no}: {self.name}>"

class FeeHead(Base):
    """Fee Head model - fee structure by class"""
    __tablename__ = "feeheads"
    
    id = Column(Integer, primary_key=True, index=True)
    class_name = Column(String, nullable=False, index=True)
    fee_head = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    due_date = Column(Date)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<FeeHead {self.class_name} - {self.fee_head}: {self.amount}>"

class Transaction(Base):
    """Transaction model - payment records"""
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False, index=True)
    receipt_no = Column(String, nullable=False, index=True)
    adm_no = Column(String, nullable=False, index=True)
    name = Column(String, nullable=False)
    class_name = Column(String, nullable=False)
    fee_head = Column(String, nullable=False)
    amount = Column(Float, nullable=False, default=0)
    fine = Column(Float, default=0)
    mode = Column(String, default="Cash")  # Cash, Online, Cheque, etc.
    void = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<Transaction {self.receipt_no}: {self.adm_no} - {self.fee_head}>"

class User(Base):
    """User model - authentication and roles"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)  # Will be hashed
    name = Column(String, nullable=False)
    role = Column(String, default="account")  # admin, account, teacher, clerk
    active = Column(Boolean, default=True)
    class_assigned = Column(String)  # For teachers - which class they manage
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<User {self.username} ({self.role})>"
