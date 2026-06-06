from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from .models import VaultEntry, Note, FinancialSummary, ExpenseItem
from datetime import datetime
from decimal import Decimal

# Define o Blueprint
bp = Blueprint('main', __name__)

@bp.route('/')
@login_required
def index():
    # A rota raiz agora vai para o dashboard
    return redirect(url_for('main.dashboard'))

@bp.route('/dashboard')
@login_required
def dashboard():
    # 1. Resumo do Cofre
    vault_count = VaultEntry.query.filter_by(user_id=current_user.id).count()

    # 2. Resumo de Notas
    notes_count = Note.query.filter_by(user_id=current_user.id).count()

    # 3. Resumo Financeiro (Mês Atual)
    today = datetime.utcnow()
    month = today.month
    year = today.year
    
    # Rendas
    fin_summary = FinancialSummary.query.filter_by(user_id=current_user.id, month=month, year=year).first()
    total_income = (fin_summary.salary + fin_summary.extra_income) if fin_summary else Decimal(0)

    # Despesas
    expenses = ExpenseItem.query.filter_by(user_id=current_user.id, month=month, year=year).all()
    total_expenses = sum((item.amount for item in expenses), Decimal(0))

    # Sobra
    finance_surplus = total_income - total_expenses

    return render_template('dashboard.html', 
                           username=current_user.username,
                           vault_count=vault_count,
                           notes_count=notes_count,
                           finance_surplus=finance_surplus,
                           month_name=today.strftime('%B'))