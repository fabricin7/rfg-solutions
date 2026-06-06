from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from .models import FinancialSummary, ExpenseItem, ExpenseCategory, Investment
from . import db
from datetime import datetime
from decimal import Decimal

bp = Blueprint('finance', __name__, url_prefix='/finance')

def get_or_create_summary(user_id, month, year):
    """Busca/Cria o resumo de Rendas do mês."""
    summary = FinancialSummary.query.filter_by(
        user_id=user_id, month=month, year=year
    ).first()
    
    if not summary:
        summary = FinancialSummary(
            user_id=user_id, month=month, year=year, salary=0, extra_income=0
        )
        db.session.add(summary)
        db.session.flush()
    return summary

@bp.route('/', methods=['GET'])
@login_required
def dashboard():
    """Mostra o painel financeiro completo."""
    today = datetime.utcnow()
    
    # Obter mês/ano da URL ou usar data atual
    try:
        current_month = int(request.args.get('month', today.month))
        current_year = int(request.args.get('year', today.year))
    except ValueError:
        current_month = today.month
        current_year = today.year

    # Garantir datas válidas
    if current_month < 1 or current_month > 12:
        current_month = today.month

    # Nome do Mês para Exibição
    month_name = datetime(current_year, current_month, 1).strftime('%B').capitalize()

    # Lógica de Navegação (Prev / Next)
    if current_month == 1:
        prev_month = 12
        prev_year = current_year - 1
    else:
        prev_month = current_month - 1
        prev_year = current_year

    if current_month == 12:
        next_month = 1
        next_year = current_year + 1
    else:
        next_month = current_month + 1
        next_year = current_year
    
    # 1. Buscar Rendas (do mês selecionado)
    summary = get_or_create_summary(current_user.id, current_month, current_year)
    total_income = summary.salary + summary.extra_income

    # 2. Buscar e Organizar Despesas (do mês selecionado)
    all_expenses = ExpenseItem.query.filter_by(
        user_id=current_user.id, month=current_month, year=current_year
    ).order_by(ExpenseItem.description).all()

    # 3. Separar em listas e calcular totais
    expenses_by_category = {
        'CARD': {'items': [], 'total': Decimal(0)},
        'LOAN': {'items': [], 'total': Decimal(0)},
        'FIXED_COST': {'items': [], 'total': Decimal(0)},
        'SUBSCRIPTION': {'items': [], 'total': Decimal(0)},
        'OTHER': {'items': [], 'total': Decimal(0)},
    }
    
    total_debt = Decimal(0)

    for item in all_expenses:
        category_key = item.category.name 
        if category_key in expenses_by_category:
            expenses_by_category[category_key]['items'].append(item)
            expenses_by_category[category_key]['total'] += item.amount
            total_debt += item.amount

    # 4. Buscar Investimentos (Global)
    all_investments = Investment.query.filter_by(user_id=current_user.id).all()
    total_invested = sum((inv.amount for inv in all_investments), Decimal(0))

    # 5. Calcular Sobra
    surplus = total_income - total_debt

    return render_template(
        'finance.html',
        summary=summary,
        total_income=total_income,
        total_debt=total_debt,
        surplus=surplus,
        total_invested=total_invested,
        all_investments=all_investments,
        month_name=month_name,
        month=current_month,
        year=current_year,
        prev_month=prev_month,
        prev_year=prev_year,
        next_month=next_month,
        next_year=next_year,
        expenses_by_category=expenses_by_category, 
        ExpenseCategory=ExpenseCategory 
    )

@bp.route('/update_income', methods=['POST'])
@login_required
def update_income():
    """Atualiza apenas as Rendas."""
    today = datetime.utcnow()
    
    # Tenta obter mês/ano do formulário (preserva visualização) ou usa atual
    try:
        month = int(request.form.get('month', today.month))
        year = int(request.form.get('year', today.year))
    except ValueError:
        month = today.month
        year = today.year

    summary = get_or_create_summary(current_user.id, month, year)
    
    try:
        summary.salary = Decimal(request.form.get('salary', 0))
        summary.extra_income = Decimal(request.form.get('extra_income', 0))
        db.session.add(summary)
        db.session.commit()
        flash('Rendas atualizadas com sucesso!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao atualizar rendas: {e}', 'error')
        
    return redirect(url_for('finance.dashboard', month=month, year=year))

@bp.route('/add_expense', methods=['POST'])
@login_required
def add_expense():
    """Adiciona um novo item de despesa."""
    today = datetime.utcnow()
    
    try:
        month = int(request.form.get('month', today.month))
        year = int(request.form.get('year', today.year))
        
        description = request.form.get('description')
        amount_str = request.form.get('amount')
        category_name = request.form.get('category') 

        if not description or not amount_str or not category_name:
            flash('Descrição, valor e categoria são obrigatórios.', 'error')
            return redirect(url_for('finance.dashboard', month=month, year=year))
        
        amount = Decimal(amount_str)
        category_enum = ExpenseCategory[category_name] 
        
        new_expense = ExpenseItem(
            user_id=current_user.id,
            month=month,
            year=year,
            category=category_enum,
            description=description,
            amount=amount
        )
        db.session.add(new_expense)
        db.session.commit()
        flash(f'{category_enum.value} adicionado!', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao adicionar despesa: {e}', 'error')
        
    return redirect(url_for('finance.dashboard', month=month, year=year))

@bp.route('/delete_expense/<int:expense_id>')
@login_required
def delete_expense(expense_id):
    """Deleta um item de despesa."""
    expense = ExpenseItem.query.get_or_404(expense_id)
    
    if expense.user_id != current_user.id:
        flash('Acesso negado.', 'error')
        return redirect(url_for('finance.dashboard'))
        
    # Guardar mês/ano para redirecionar para o lugar certo
    month = expense.month
    year = expense.year

    try:
        db.session.delete(expense)
        db.session.commit()
        flash('Item removido.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao remover item: {e}', 'error')
        
    return redirect(url_for('finance.dashboard', month=month, year=year))

@bp.route('/add_investment', methods=['POST'])
@login_required
def add_investment():
    """Adiciona/Atualiza um investimento (Acumulativo)."""
    today = datetime.utcnow()
    month = request.form.get('month', today.month)
    year = request.form.get('year', today.year)
    
    try:
        name = request.form.get('name')
        amount_str = request.form.get('amount')
        
        if not name or not amount_str:
            flash('Nome e valor são obrigatórios.', 'error')
            return redirect(url_for('finance.dashboard', month=month, year=year))

        amount = Decimal(amount_str)

        new_inv = Investment(
            user_id=current_user.id,
            name=name,
            amount=amount
        )
        db.session.add(new_inv)
        db.session.commit()
        flash('Investimento adicionado ao portfólio!', 'success')

    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao adicionar investimento: {e}', 'error')

    return redirect(url_for('finance.dashboard', month=month, year=year))

@bp.route('/delete_investment/<int:inv_id>')
@login_required
def delete_investment(inv_id):
    """Remove um investimento."""
    inv = Investment.query.get_or_404(inv_id)
    if inv.user_id != current_user.id:
        flash('Acesso negado.', 'error')
        return redirect(url_for('finance.dashboard'))
    
    try:
        db.session.delete(inv)
        db.session.commit()
        flash('Investimento removido.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao remover: {e}', 'error')
        
    return redirect(url_for('finance.dashboard'))

@bp.route('/edit_investment/<int:inv_id>', methods=['POST'])
@login_required
def edit_investment(inv_id):
    """Edita um investimento existente."""
    today = datetime.utcnow()
    month = request.form.get('month', today.month)
    year = request.form.get('year', today.year)
    
    inv = Investment.query.get_or_404(inv_id)
    if inv.user_id != current_user.id:
        flash('Acesso negado.', 'error')
        return redirect(url_for('finance.dashboard', month=month, year=year))

    try:
        amount_str = request.form.get('amount')
        
        if not amount_str:
            flash('O valor é obrigatório.', 'error')
            return redirect(url_for('finance.dashboard', month=month, year=year))

        inv.amount = Decimal(amount_str)
        # Opcional: Atualizar nome também se vier no form
        name = request.form.get('name') 
        if name:
            inv.name = name
            
        db.session.commit()
        flash('Investimento atualizado!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao atualizar: {e}', 'error')

    return redirect(url_for('finance.dashboard', month=month, year=year))

@bp.route('/pay_expense/<int:expense_id>', methods=['POST'])
@login_required
def pay_expense(expense_id):
    """Alterna o status de pago de uma despesa."""
    expense = ExpenseItem.query.get_or_404(expense_id)
    if expense.user_id != current_user.id:
        flash('Acesso negado.', 'error')
        return redirect(url_for('finance.dashboard'))
    
    expense.is_paid = not expense.is_paid
    db.session.commit()
    
    status = "paga" if expense.is_paid else "pendente"
    flash(f'Despesa "{expense.description}" marcada como {status}!', 'success')
    return redirect(url_for('finance.dashboard', month=expense.month, year=expense.year))

@bp.route('/duplicate_expense/<int:expense_id>', methods=['POST'])
@login_required
def duplicate_expense(expense_id):
    """Duplica uma despesa para o próximo mês."""
    expense = ExpenseItem.query.get_or_404(expense_id)
    if expense.user_id != current_user.id:
        flash('Acesso negado.', 'error')
        return redirect(url_for('finance.dashboard'))
    
    # Calcular próximo mês/ano
    if expense.month == 12:
        next_month = 1
        next_year = expense.year + 1
    else:
        next_month = expense.month + 1
        next_year = expense.year
        
    new_expense = ExpenseItem(
        user_id=current_user.id,
        month=next_month,
        year=next_year,
        category=expense.category,
        description=expense.description,
        amount=expense.amount,
        is_paid=False
    )
    db.session.add(new_expense)
    db.session.commit()
    
    flash(f'"{expense.description}" duplicada para {next_month}/{next_year}!', 'success')
    return redirect(url_for('finance.dashboard', month=expense.month, year=expense.year))
