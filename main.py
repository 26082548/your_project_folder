from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, MaintenanceLog
import os

app = Flask(__name__)
app.secret_key = 'super_secret_bike_key'

# TODO: เปลี่ยนเป็น URL จาก Render.com ของคุณ
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bike_logs.db' # ตอนนี้ใช้ SQLite จำลองไปก่อนเพื่อให้คุณรันเทสในเครื่องได้ทันที
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

# --- Authentication ---

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if User.query.filter_by(username=username).first():
            flash('ชื่อผู้ใช้นี้มีคนใช้แล้ว!', 'danger')
            return redirect(url_for('register'))
            
        hashed_pw = generate_password_hash(password)
        new_user = User(username=username, password=hashed_pw)
        db.session.add(new_user)
        db.session.commit()
        flash('สมัครสมาชิกสำเร็จ! กรุณาเข้าสู่ระบบ', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and check_password_hash(user.password, request.form['password']):
            session['user_id'] = user.id
            session['username'] = user.username
            return redirect(url_for('index'))
        flash('Username หรือ Password ไม่ถูกต้อง', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# --- CRUD Operations ---

@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    search = request.args.get('search', '')
    query = MaintenanceLog.query.filter_by(user_id=session['user_id'])
    
    if search:
        # ค้นหาจากรายการซ่อม หรือ ทะเบียนรถ
        query = query.filter((MaintenanceLog.service_item.ilike(f'%{search}%')) | 
                             (MaintenanceLog.license_plate.ilike(f'%{search}%')))
    
    logs = query.order_by(MaintenanceLog.id.desc()).all()
    
    # คำนวณยอดรวมค่าใช้จ่าย
    total_cost = sum(log.cost for log in logs)
    
    return render_template('index.html', logs=logs, search=search, total_cost=total_cost)

@app.route('/add', methods=['GET', 'POST'])
def add():
    if 'user_id' not in session: return redirect(url_for('login'))
    if request.method == 'POST':
        new_log = MaintenanceLog(
            user_id=session['user_id'],
            license_plate=request.form['license_plate'],
            service_item=request.form['service_item'],
            mileage=request.form['mileage'],
            cost=request.form['cost'],
            service_date=request.form['service_date'],
            shop_name=request.form['shop_name']
        )
        db.session.add(new_log)
        db.session.commit()
        flash('บันทึกข้อมูลสำเร็จ!', 'success')
        return redirect(url_for('index'))
    return render_template('add.html')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    if 'user_id' not in session: return redirect(url_for('login'))
    log = MaintenanceLog.query.get_or_404(id)
    if log.user_id != session['user_id']: return redirect(url_for('index'))
    
    if request.method == 'POST':
        log.license_plate = request.form['license_plate']
        log.service_item = request.form['service_item']
        log.mileage = request.form['mileage']
        log.cost = request.form['cost']
        log.service_date = request.form['service_date']
        log.shop_name = request.form['shop_name']
        db.session.commit()
        flash('อัปเดตข้อมูลสำเร็จ!', 'info')
        return redirect(url_for('index'))
    return render_template('edit.html', log=log)

@app.route('/delete/<int:id>')
def delete(id):
    if 'user_id' not in session: return redirect(url_for('login'))
    log = MaintenanceLog.query.get_or_404(id)
    if log.user_id == session['user_id']:
        db.session.delete(log)
        db.session.commit()
        flash('ลบข้อมูลเรียบร้อยแล้ว!', 'warning')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)