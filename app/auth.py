from flask import Blueprint, render_template, request, redirect, url_for, flash
from .models import User
from . import db, bcrypt
from flask_login import login_user, logout_user, current_user

# Define o Blueprint
bp = Blueprint('auth', __name__)

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and bcrypt.check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('main.dashboard'))
        else:
            flash('Usuário ou senha inválidos.', 'error')
            
    return render_template('login.html')


@bp.route('/logout')
def logout():
    logout_user()
    flash('Você saiu com sucesso.', 'success')
    return redirect(url_for('auth.login'))