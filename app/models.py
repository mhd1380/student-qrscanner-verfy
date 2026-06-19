from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .db import Base

class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True)
    student_number = Column(String, unique=True, nullable=False)
    full_name = Column(String, nullable=False)
    photo_path = Column(String, nullable=True)  # مثلا: "students/1.jpg"


class Card(Base):
    __tablename__ = "cards"
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    status = Column(String, nullable=False, default="active")  # active|inactive|revoked
    issued_at = Column(DateTime(timezone=True), server_default=func.now())
    student = relationship("Student")

class ScanLog(Base):
    __tablename__ = "scan_logs"
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=True)
    scanned_at = Column(DateTime(timezone=True), server_default=func.now())
    result = Column(String, nullable=False)
    raw_qr = Column(String, nullable=False)
