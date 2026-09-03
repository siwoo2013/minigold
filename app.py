import os
from datetime import datetime, date
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-change-me')
db_url = os.environ.get('DATABASE_URL', 'sqlite:///minigold.db')
if db_url.startswith('postgres://'):
    db_url = db_url.replace('postgres://', 'postgresql+psycopg://', 1)
elif db_url.startswith('postgresql://'):
    db_url = db_url.replace('postgresql://', 'postgresql+psycopg://', 1)
app.config['SQLALCHEMY_DATABASE_URI'] = db_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(40), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(40), nullable=False)
    referral_code = db.Column(db.String(20), unique=True, nullable=False)
    referrer_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    cash = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    image = db.Column(db.String(200), default='img/product_salt.svg')
    description = db.Column(db.String(255), default='')
    active = db.Column(db.Boolean, default=True)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    qty = db.Column(db.Integer, default=1)
    total = db.Column(db.Integer, nullable=False)
    recipient = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(30), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(30), default='결제완료')
    tracking = db.Column(db.String(80), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    reward_done = db.Column(db.Boolean, default=False)
    user = db.relationship('User', backref='orders')
    product = db.relationship('Product')

class CashLedger(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    kind = db.Column(db.String(50), nullable=False)
    memo = db.Column(db.String(255), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Investment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    principal = db.Column(db.Integer, nullable=False)
    accrued = db.Column(db.Float, default=0)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_calc_date = db.Column(db.Date, default=date.today)

class Notice(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    body = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

def is_admin():
    return session.get('admin') is True

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not is_admin():
            return redirect(url_for('admin_login'))
        return fn(*args, **kwargs)
    return wrapper

def add_cash(user, amount, kind, memo=''):
    user.cash += int(amount)
    db.session.add(CashLedger(user_id=user.id, amount=int(amount), kind=kind, memo=memo))

def seed():
    if Product.query.count() == 0:
        db.session.add_all([
            Product(name='미네랄 천일염 3kg', price=39000, image='img/product_salt.svg', description='가정용 프리미엄 천일염'),
            Product(name='프리미엄 소금 선물세트', price=89000, image='img/product_gift.svg', description='선물용 패키지 샘플 상품'),
            Product(name='업소용 천일염 10kg', price=99000, image='img/product_bulk.svg', description='대용량 샘플 상품')
        ])
    if Notice.query.count() == 0:
        db.session.add_all([
            Notice(title='MINI GOLD 웹앱 초안 오픈 안내', body='현재 화면은 기능 확인을 위한 V1 초안입니다.'),
            Notice(title='소금 구매 및 배송 안내', body='관리자가 주문을 확인한 후 배송 상태와 송장번호를 등록합니다.'),
        ])
    db.session.commit()

@app.before_request
def initialize():
    if not getattr(app, '_db_ready', False):
        db.create_all(); seed(); app._db_ready = True

@app.route('/')
def home():
    products = Product.query.filter_by(active=True).limit(3).all()
    notices = Notice.query.order_by(Notice.id.desc()).limit(5).all()
    stats = None
    if current_user.is_authenticated:
        today = date.today()
        mine = Order.query.filter_by(user_id=current_user.id).all()
        referred = User.query.filter_by(referrer_id=current_user.id).all()
        referred_ids = [u.id for u in referred]
        referred_orders = Order.query.filter(Order.user_id.in_(referred_ids)).all() if referred_ids else []
        stats = {
            'my_total': sum(o.total for o in mine),
            'my_today': sum(o.total for o in mine if o.created_at.date() == today),
            'ref_total': sum(o.total for o in referred_orders),
            'ref_today': sum(o.total for o in referred_orders if o.created_at.date() == today),
        }
    return render_template('home.html', products=products, notices=notices, stats=stats)

@app.route('/r/<code>')
def referral_register(code):
    code = code.strip().upper()
    referrer = User.query.filter_by(referral_code=code).first()
    if not referrer:
        flash('유효하지 않은 추천링크입니다.')
        return redirect(url_for('register'))
    session['pending_referral_code'] = code
    return redirect(url_for('register'))

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        name = request.form['name'].strip()
        password = request.form['password']
        ref_code = request.form.get('referral_code','').strip().upper() or session.get('pending_referral_code','')
        if User.query.filter_by(username=username).first():
            flash('이미 사용 중인 아이디입니다.'); return redirect(url_for('register'))
        referrer = User.query.filter_by(referral_code=ref_code).first() if ref_code else None
        next_no = (db.session.query(db.func.max(User.id)).scalar() or 0) + 1
        user = User(username=username, name=name, password_hash=generate_password_hash(password), referral_code=f'MG{next_no:06d}', referrer_id=referrer.id if referrer else None)
        db.session.add(user); db.session.commit(); login_user(user)
        session.pop('pending_referral_code', None)
        flash('회원가입이 완료되었습니다.'); return redirect(url_for('home'))
    pending_referral_code = session.get('pending_referral_code','')
    return render_template('register.html', pending_referral_code=pending_referral_code)

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username'].strip()).first()
        if user and check_password_hash(user.password_hash, request.form['password']):
            login_user(user); return redirect(url_for('home'))
        flash('아이디 또는 비밀번호를 확인해주세요.')
    return render_template('login.html')

@app.route('/logout')
def logout():
    logout_user(); return redirect(url_for('home'))

@app.route('/company')
def company(): return render_template('company.html')
@app.route('/promo')
def promo(): return render_template('promo.html')
@app.route('/support')
def support(): return render_template('support.html')

@app.route('/shop')
def shop():
    return render_template('shop.html', products=Product.query.filter_by(active=True).all())

@app.route('/buy/<int:product_id>', methods=['GET','POST'])
@login_required
def buy(product_id):
    p = db.get_or_404(Product, product_id)
    if request.method == 'POST':
        qty = max(1, int(request.form.get('qty',1)))
        order = Order(user_id=current_user.id, product_id=p.id, qty=qty, total=p.price*qty, recipient=request.form['recipient'], phone=request.form['phone'], address=request.form['address'])
        db.session.add(order); db.session.commit()
        flash('주문이 접수되었습니다. 관리자 배송처리를 기다려주세요.')
        return redirect(url_for('my_orders'))
    return render_template('buy.html', product=p)

@app.route('/orders')
@login_required
def my_orders():
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.id.desc()).all()
    return render_template('orders.html', orders=orders)


@app.route('/mypage')
@login_required
def mypage():
    today = date.today()
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.id.desc()).all()
    purchases = [o for o in orders if o.reward_done or o.status in ('배송중','배송완료')]
    referred_users = User.query.filter_by(referrer_id=current_user.id).order_by(User.id.desc()).all()
    referred_ids = [u.id for u in referred_users]
    referral_orders = (Order.query.filter(Order.user_id.in_(referred_ids)).order_by(Order.id.desc()).all()
                       if referred_ids else [])
    referral_ledgers = (CashLedger.query.filter_by(user_id=current_user.id, kind='추천적립')
                        .order_by(CashLedger.id.desc()).all())
    cash_ledgers = (CashLedger.query.filter_by(user_id=current_user.id)
                    .order_by(CashLedger.id.desc()).limit(100).all())
    investments = (Investment.query.filter_by(user_id=current_user.id)
                   .order_by(Investment.id.desc()).all())
    stats = {
        'my_total': sum(o.total for o in orders),
        'my_today': sum(o.total for o in orders if o.created_at.date() == today),
        'purchase_total': sum(o.total for o in purchases),
        'ref_total': sum(o.total for o in referral_orders),
        'ref_today': sum(o.total for o in referral_orders if o.created_at.date() == today),
        'ref_cash_total': sum(l.amount for l in referral_ledgers),
    }
    referral_url = url_for('referral_register', code=current_user.referral_code, _external=True)
    return render_template('mypage.html', orders=orders, purchases=purchases,
                           referred_users=referred_users, referral_orders=referral_orders,
                           referral_ledgers=referral_ledgers, cash_ledgers=cash_ledgers,
                           investments=investments, stats=stats, referral_url=referral_url)

@app.route('/minigold', methods=['GET','POST'])
@login_required
def minigold():
    today = date.today()
    invs = Investment.query.filter_by(user_id=current_user.id, active=True).all()
    for inv in invs:
        days = (today - inv.last_calc_date).days
        if days > 0:
            inv.accrued += inv.principal * 0.005 * days
            inv.last_calc_date = today
    db.session.commit()
    if request.method == 'POST':
        amount = int(request.form.get('amount',0))
        if amount < 100000: flash('투자는 100,000 캐쉬부터 가능합니다.')
        elif current_user.cash < amount: flash('보유 캐쉬가 부족합니다.')
        else:
            add_cash(current_user, -amount, '투자', '미니골드 투자금 출금')
            db.session.add(Investment(user_id=current_user.id, principal=amount))
            db.session.commit(); flash('투자가 등록되었습니다.')
            return redirect(url_for('minigold'))
    ledgers = CashLedger.query.filter_by(user_id=current_user.id).order_by(CashLedger.id.desc()).limit(20).all()
    return render_template('minigold.html', investments=invs, ledgers=ledgers)

@app.route('/admin/login', methods=['GET','POST'])
def admin_login():
    if request.method == 'POST':
        if request.form['username'] == os.environ.get('ADMIN_ID','admin') and request.form['password'] == os.environ.get('ADMIN_PASSWORD','admin1234'):
            session['admin'] = True; return redirect(url_for('admin'))
        flash('관리자 정보를 확인해주세요.')
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout(): session.pop('admin', None); return redirect(url_for('home'))

@app.route('/admin', methods=['GET','POST'])
@admin_required
def admin():
    if request.method == 'POST' and request.form.get('action') == 'add_product':
        db.session.add(Product(name=request.form['name'], price=int(request.form['price']), description=request.form.get('description',''), image='img/product_salt.svg'))
        db.session.commit(); flash('상품이 등록되었습니다.')
    return render_template('admin.html', products=Product.query.order_by(Product.id.desc()).all(), orders=Order.query.order_by(Order.id.desc()).all(), users=User.query.order_by(User.id.desc()).all())

@app.route('/admin/order/<int:order_id>', methods=['POST'])
@admin_required
def admin_order(order_id):
    o = db.get_or_404(Order, order_id)
    o.status = request.form['status']; o.tracking = request.form.get('tracking','').strip()
    if o.status in ('배송중','배송완료') and not o.reward_done:
        # V1 샘플: 본인에게 구매금액의 100% CASH 적립. 실제 적립률은 운영정책에 맞춰 변경 가능.
        add_cash(o.user, o.total, '구매적립', f'주문 #{o.id} 구매 적립')
        if o.user.referrer_id:
            ref = db.session.get(User, o.user.referrer_id)
            if ref: add_cash(ref, round(o.total*0.10), '추천적립', f'{o.user.name} 주문 #{o.id} 1대 추천 10%')
        o.reward_done = True
    db.session.commit(); flash('주문 상태가 변경되었습니다.'); return redirect(url_for('admin'))

@app.route('/admin/notice', methods=['POST'])
@admin_required
def admin_notice():
    db.session.add(Notice(title=request.form['title'], body=request.form.get('body',''))); db.session.commit(); return redirect(url_for('admin'))

if __name__ == '__main__':
    app.run(debug=True)
