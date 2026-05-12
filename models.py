from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()


class User(UserMixin, db.Model):
    """Modelo de usuario para autenticación y relación con metas/transacciones."""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relaciones
    goals = db.relationship('Goal', backref='user', lazy=True, cascade='all, delete-orphan')
    transactions = db.relationship('Transaction', backref='user', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Goal(db.Model):
    """Meta de ahorro del usuario."""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    target_amount = db.Column(db.Float, nullable=False)
    current_amount = db.Column(db.Float, default=0.0)
    weekly_income = db.Column(db.Float, default=0.0)
    weekly_expenses = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(20), default='active')  # active, completed, paused
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    estimated_date = db.Column(db.String(50), nullable=True)

    # Relación con transacciones
    transactions = db.relationship('Transaction', backref='goal', lazy=True)

    @property
    def progress_pct(self):
        """Porcentaje de progreso hacia la meta."""
        if self.target_amount <= 0:
            return 0
        pct = (self.current_amount / self.target_amount) * 100
        return min(round(pct, 1), 100)

    @property
    def weekly_savings(self):
        """Ahorro semanal disponible (ingreso - gastos fijos)."""
        return max(self.weekly_income - self.weekly_expenses, 0)

    @property
    def remaining_amount(self):
        """Monto restante para alcanzar la meta."""
        return max(self.target_amount - self.current_amount, 0)

    def calculate_estimated_date(self):
        """Calcula la fecha estimada de finalización basada en un 20% de ahorro sugerido."""
        disposable = self.weekly_income - self.weekly_expenses
        if disposable <= 0:
            self.estimated_date = "No calculable"
            return

        suggested_saving = disposable * 0.20  # 20% del ingreso disponible
        remaining = self.remaining_amount

        if suggested_saving <= 0:
            self.estimated_date = "No calculable"
            return

        weeks_needed = remaining / suggested_saving
        from datetime import timedelta
        target_date = datetime.utcnow() + timedelta(weeks=weeks_needed)
        self.estimated_date = target_date.strftime('%B %Y')


# Categorías predefinidas con emojis
CATEGORIES = [
    {'value': 'cafe', 'label': '☕ Cafetería', 'emoji': '☕'},
    {'value': 'comida', 'label': '🍔 Comida', 'emoji': '🍔'},
    {'value': 'transporte', 'label': '🚗 Transporte', 'emoji': '🚗'},
    {'value': 'supermercado', 'label': '🛒 Supermercado', 'emoji': '🛒'},
    {'value': 'streaming', 'label': '📺 Streaming/Suscripciones', 'emoji': '📺'},
    {'value': 'ropa', 'label': '👕 Ropa', 'emoji': '👕'},
    {'value': 'salud', 'label': '💊 Salud', 'emoji': '💊'},
    {'value': 'entretenimiento', 'label': '🎮 Entretenimiento', 'emoji': '🎮'},
    {'value': 'educacion', 'label': '📚 Educación', 'emoji': '📚'},
    {'value': 'transferencia', 'label': '🏦 Transferencia/Ahorro', 'emoji': '🏦'},
    {'value': 'otro', 'label': '📦 Otro', 'emoji': '📦'},
]

CATEGORY_MAP = {c['value']: c for c in CATEGORIES}


class Transaction(db.Model):
    """Transacción financiera (gasto o ingreso)."""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    goal_id = db.Column(db.Integer, db.ForeignKey('goal.id'), nullable=True)
    category = db.Column(db.String(50), nullable=False, default='otro')
    description = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    transaction_type = db.Column(db.String(10), nullable=False)  # 'income' o 'expense'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def emoji(self):
        """Retorna el emoji de la categoría."""
        cat = CATEGORY_MAP.get(self.category)
        return cat['emoji'] if cat else '📦'

    @property
    def category_label(self):
        """Retorna el label legible de la categoría."""
        cat = CATEGORY_MAP.get(self.category)
        return cat['label'] if cat else self.category
