from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, login_required, current_user
from models import db, User, Goal, Transaction, CATEGORIES, CATEGORY_MAP
from auth import auth_bp
from datetime import datetime, timedelta
import os
import base64
import google.generativeai as genai


genai.configure(api_key="AIzaSyCZMXwT99_93L_f7YOJLjGx-K77fuYjs2M")

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'gogoal-dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///gogoal.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inicializar extensiones
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Inicia sesión para acceder a Go-Goal.'
login_manager.login_message_category = 'error'

# Registrar blueprint de autenticación
app.register_blueprint(auth_bp)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


@app.route('/procesar_ticket', methods=['POST'])
def procesar_ticket():
    try:
        # 1. Obtener la imagen enviada desde el JavaScript del celular
        data = request.get_json()
        image_data_url = data.get('image')

        if not image_data_url:
            return jsonify({"status": "error", "mensaje": "No se recibió imagen"}), 400

        # 2. Limpiar el formato Base64 (quitamos el encabezado 'data:image/jpeg;base64,')
        # Esto separa el encabezado de los datos reales de la imagen
        header, encoded = image_data_url.split(",", 1)
        
        # 3. Preparar la estructura para Gemini
        # Usamos el modelo que definiste previamente en tu historial de correcciones
        model = genai.GenerativeModel('gemini-3-flash-preview')
        
        # Configuramos la imagen para la API
        image_part = {
            "mime_type": "image/jpeg",
            "data": encoded
        }

        # 4. El mensaje que le enviaremos a Gemini
        prompt = """
        Eres el motor de escaneo de la app financiera Go-Goal.
        Analiza este recibo, ticket de compra o comprobante de transferencia.
        Extrae la información y devuelve ÚNICAMENTE un objeto JSON válido.
        IMPORTANTE: No incluyas saludos, explicaciones, ni bloques de código (como ```json ). Solo el texto del JSON puro.

        Reglas para determinar el "tipo":
        - Si es un ticket de compra en un negocio, el tipo SIEMPRE es "gasto".
        - Si es una transferencia bancaria, analiza el contexto del texto: si el comprobante indica que el usuario envió/pagó dinero, el tipo es "gasto". Si indica que el usuario recibió dinero, el tipo es "ingreso".

        Usa exactamente esta estructura:
        {
            "tipo": (escribe estrictamente "gasto" o "ingreso" según tus reglas),
            "monto": (el total, usa números decimales, siempre en positivo, sin el signo de pesos ni comas),
            "concepto": (el nombre del establecimiento o el nombre de la persona en la transferencia),
            "categoria": (clasifícalo obligatoriamente en una de estas opciones: 'Cafetería', 'Comida', 'Transporte', 'Supermercado', 'Suscripciones', 'Ropa', 'Salud', 'Entretenimiento', 'Transferencia', 'Otros')
        }
        """

        # 5. Generar la respuesta
        response = model.generate_content([prompt, image_part])
        
        # Obtenemos el texto y le quitamos espacios extra por si acaso
        texto_limpio = response.text.strip()

        # Enviamos el JSON en texto hacia el celular
        return jsonify({
            "status": "success",
            "mensaje": texto_limpio
        })

    except Exception as e:
        print(f"Error detallado: {e}")
        return jsonify({"status": "error", "mensaje": str(e)}), 500


# ======================== RUTAS ========================

@app.route('/')
@app.route('/inicio')
@login_required
def inicio():
    """Dashboard principal: muestra meta activa, salud financiera y actividad reciente."""
    # Meta activa del usuario
    goal = Goal.query.filter_by(user_id=current_user.id, status='active').first()

    # Transacciones recientes (últimas 10)
    transactions = Transaction.query.filter_by(user_id=current_user.id) \
        .order_by(Transaction.created_at.desc()).limit(10).all()

    # Calcular salud financiera del mes actual
    now = datetime.utcnow()
    first_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    month_transactions = Transaction.query.filter(
        Transaction.user_id == current_user.id,
        Transaction.created_at >= first_of_month
    ).all()

    monthly_income = sum(t.amount for t in month_transactions if t.transaction_type == 'income')
    monthly_expenses = sum(t.amount for t in month_transactions if t.transaction_type == 'expense')
    monthly_savings = monthly_income - monthly_expenses

    # Calcular % de cambio (comparar con el mes anterior)
    prev_month_start = (first_of_month - timedelta(days=1)).replace(day=1)
    prev_transactions = Transaction.query.filter(
        Transaction.user_id == current_user.id,
        Transaction.created_at >= prev_month_start,
        Transaction.created_at < first_of_month
    ).all()

    prev_savings = sum(t.amount for t in prev_transactions if t.transaction_type == 'income') \
                 - sum(t.amount for t in prev_transactions if t.transaction_type == 'expense')

    if prev_savings != 0:
        savings_change = round(((monthly_savings - prev_savings) / abs(prev_savings)) * 100)
    else:
        savings_change = 0

    return render_template('inicio.html',
                           goal=goal,
                           transactions=transactions,
                           monthly_savings=monthly_savings,
                           monthly_expenses=monthly_expenses,
                           savings_change=savings_change,
                           now=now)


@app.route('/escanear_camara')
@login_required
def escanear_camara():
    """Muestra el visor de la cámara con el overlay neón."""
    return render_template('escanear_camara.html')

@app.route('/escanear', methods=['GET', 'POST'])
@login_required
def escanear():
    """Registro rápido de gastos/ingresos."""
    if request.method == 'POST':
        category = request.form.get('category', 'otro')
        description = request.form.get('description', '').strip()
        amount = request.form.get('amount', '0')
        t_type = request.form.get('transaction_type', 'expense')

        # Validaciones
        try:
            amount = float(amount)
            if amount <= 0:
                raise ValueError
        except ValueError:
            flash('El monto debe ser un número positivo.', 'error')
            return render_template('escanear.html', categories=CATEGORIES)

        if not description:
            # Usar el nombre de la categoría como descripción por defecto
            cat_info = CATEGORY_MAP.get(category, {})
            description = cat_info.get('label', category).replace(cat_info.get('emoji', ''), '').strip()

        # Crear transacción
        transaction = Transaction(
            user_id=current_user.id,
            category=category,
            description=description,
            amount=amount,
            transaction_type=t_type
        )

        # Actualizar el current_amount de la meta activa
        goal = Goal.query.filter_by(user_id=current_user.id, status='active').first()
        
        if goal:
            # Enlazamos la transacción a la meta para el historial
            transaction.goal_id = goal.id
            
            if t_type == 'income':
                # Si es ingreso, sumamos
                goal.current_amount += amount
                
                # Verificar si se completó la meta
                if goal.current_amount >= goal.target_amount:
                    goal.status = 'completed'
                    flash(f'🎉 ¡Felicidades! Completaste tu meta "{goal.name}"!', 'success')
                    
            elif t_type == 'expense':
                # Si es gasto, restamos
                goal.current_amount -= amount
                
                # Evitamos que el ahorro actual baje de cero
                if goal.current_amount < 0:
                    goal.current_amount = 0

        db.session.add(transaction)
        db.session.commit()

        emoji = '💰' if t_type == 'income' else '📝'
        flash(f'{emoji} Transacción registrada: ${amount:,.2f}', 'success')
        return redirect(url_for('inicio'))

    return render_template('escanear.html', categories=CATEGORIES)


@app.route('/auditoria')
@login_required
def auditoria():
    """Análisis de gastos hormiga y su impacto en la meta."""
    goal = Goal.query.filter_by(user_id=current_user.id, status='active').first()

    # Transacciones de gastos del mes actual
    now = datetime.utcnow()
    first_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    month_expenses = Transaction.query.filter(
        Transaction.user_id == current_user.id,
        Transaction.transaction_type == 'expense',
        Transaction.created_at >= first_of_month
    ).all()

    # Agrupar por categoría
    category_totals = {}
    for t in month_expenses:
        if t.category not in category_totals:
            cat_info = CATEGORY_MAP.get(t.category, {'emoji': '📦', 'label': t.category})
            category_totals[t.category] = {
                'emoji': cat_info['emoji'],
                'label': cat_info['label'].replace(cat_info['emoji'], '').strip(),
                'total': 0,
                'count': 0,
                'delay_days': 0
            }
        category_totals[t.category]['total'] += t.amount
        category_totals[t.category]['count'] += 1

    # Calcular días de retraso por categoría
    total_delay_days = 0
    if goal and goal.weekly_savings > 0:
        daily_savings = goal.weekly_savings / 7  # Ahorro diario potencial
        for key, cat in category_totals.items():
            if daily_savings > 0:
                cat['delay_days'] = round(cat['total'] / daily_savings)
                total_delay_days += cat['delay_days']

    # Ordenar por total (mayor gasto primero)
    audit_data = sorted(category_totals.values(), key=lambda x: x['total'], reverse=True)

    # Total de gastos del mes
    total_monthly_expenses = sum(c['total'] for c in audit_data)

    # Porcentaje para el gráfico circular (max 100%)
    delay_pct = min(total_delay_days * 2.5, 100) if total_delay_days > 0 else 0

    return render_template('auditoria.html',
                           goal=goal,
                           audit_data=audit_data,
                           total_delay_days=total_delay_days,
                           total_monthly_expenses=total_monthly_expenses,
                           delay_pct=delay_pct)


@app.route('/meta', methods=['GET', 'POST'])
@login_required
def meta():
    """Crear o editar la meta de ahorro."""
    # Buscar meta activa existente
    goal = Goal.query.filter_by(user_id=current_user.id, status='active').first()

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        target_amount = request.form.get('target_amount', '0')
        weekly_income = request.form.get('weekly_income', '0')
        weekly_expenses = request.form.get('weekly_expenses', '0')
        initial_amount = request.form.get('initial_amount', '0')

        # Validaciones
        try:
            target_amount = float(target_amount)
            weekly_income = float(weekly_income)
            weekly_expenses = float(weekly_expenses)
            initial_amount = float(initial_amount)
            if target_amount <= 0:
                raise ValueError("Monto debe ser positivo")
        except ValueError:
            flash('Por favor ingresa montos válidos.', 'error')
            return render_template('meta.html', goal=goal)

        if not name:
            flash('Dale un nombre a tu meta.', 'error')
            return render_template('meta.html', goal=goal)

        if goal:
            # Actualizar meta existente
            goal.name = name
            goal.target_amount = target_amount
            goal.weekly_income = weekly_income
            goal.weekly_expenses = weekly_expenses
            if initial_amount > 0 and goal.current_amount == 0:
                goal.current_amount = initial_amount
        else:
            # Crear nueva meta
            goal = Goal(
                user_id=current_user.id,
                name=name,
                target_amount=target_amount,
                current_amount=initial_amount,
                weekly_income=weekly_income,
                weekly_expenses=weekly_expenses
            )
            db.session.add(goal)

        goal.calculate_estimated_date()
        db.session.commit()

        flash(f'🚀 Meta "{name}" guardada. Estimación: {goal.estimated_date}', 'success')
        return redirect(url_for('inicio'))

    return render_template('meta.html', goal=goal)


# ======================== FILTROS JINJA ========================

@app.template_filter('timeago')
def timeago_filter(dt):
    """Convierte datetime a formato relativo (ej: 'Hoy, 8:45 AM')."""
    if not dt:
        return ''
    now = datetime.utcnow()
    diff = now - dt

    if diff.days == 0:
        return f"Hoy, {dt.strftime('%I:%M %p')}"
    elif diff.days == 1:
        return "Ayer"
    elif diff.days < 7:
        return f"Hace {diff.days} días"
    else:
        return dt.strftime('%b %d')


@app.template_filter('currency')
def currency_filter(value):
    """Formatea número como moneda."""
    try:
        value = float(value)
        if value >= 0:
            return f"${value:,.2f}"
        else:
            return f"-${abs(value):,.2f}"
    except (ValueError, TypeError):
        return "$0.00"


# ======================== CREAR TABLAS ========================

with app.app_context():
    db.create_all()


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)