from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    
    # ความสัมพันธ์: 1 User มีประวัติซ่อมหลายรายการ
    logs = db.relationship('MaintenanceLog', backref='owner', lazy=True, cascade="all, delete-orphan")

class MaintenanceLog(db.Model):
    __tablename__ = 'maintenance_logs'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    license_plate = db.Column(db.String(50), nullable=False) # ทะเบียนรถ/ชื่อรถ
    service_item = db.Column(db.String(255), nullable=False) # รายการที่ซ่อม (เช่น ถ่ายน้ำมันเครื่อง)
    mileage = db.Column(db.Integer, nullable=False)          # ระยะไมล์ตอนซ่อม
    cost = db.Column(db.Float, nullable=False)               # ค่าใช้จ่าย
    service_date = db.Column(db.String(50), nullable=False)  # วันที่ซ่อม (เก็บเป็น String เพื่อความง่าย)
    shop_name = db.Column(db.String(100))                    # ชื่ออู่/หมายเหตุ