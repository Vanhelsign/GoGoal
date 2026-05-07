from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Inicio de sesión."""
    if current_user.is_authenticated:
        return redirect(url_for('inicio'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not email or not password:
            flash('Por favor llena todos los campos.', 'error')
            return render_template('login.html', mode='login')

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user)
            flash(f'¡Bienvenido de vuelta, {user.username}!', 'success')
            return redirect(url_for('inicio'))
        else:
            flash('Email o contraseña incorrectos.', 'error')

    return render_template('login.html', mode='login')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Registro de nuevos usuarios."""
    if current_user.is_authenticated:
        return redirect(url_for('inicio'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')

        # Validaciones
        if not username or not email or not password:
            flash('Por favor llena todos los campos.', 'error')
            return render_template('login.html', mode='register')

        if password != confirm:
            flash('Las contraseñas no coinciden.', 'error')
            return render_template('login.html', mode='register')

        if len(password) < 6:
            flash('La contraseña debe tener al menos 6 caracteres.', 'error')
            return render_template('login.html', mode='register')

        if User.query.filter_by(email=email).first():
            flash('Este email ya está registrado.', 'error')
            return render_template('login.html', mode='register')

        if User.query.filter_by(username=username).first():
            flash('Este nombre de usuario ya existe.', 'error')
            return render_template('login.html', mode='register')

        # Crear usuario
        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        login_user(user)
        flash(f'¡Cuenta creada exitosamente! Bienvenido, {username}.', 'success')
        return redirect(url_for('inicio'))

    return render_template('login.html', mode='register')


@auth_bp.route('/logout')
@login_required
def logout():
    """Cerrar sesión."""
    logout_user()
    flash('Sesión cerrada correctamente.', 'success')
    return redirect(url_for('auth.login'))
