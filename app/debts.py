from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from .models import Debt
from . import db
from decimal import Decimal

bp = Blueprint('debts', __name__, url_prefix='/debts')

@bp.route('/')
@login_required
def list_debts():
    debts = Debt.query.filter_by(user_id=current_user.id).all()
    
    total_debt = sum(d.total_amount for d in debts)
    
    # Cálculos gerais de progresso (somando parcelas de todas as dívidas)
    total_paid_installments = sum(d.installments_paid for d in debts)
    total_remaining_installments = sum(d.installments_remaining for d in debts)
    total_installments = total_paid_installments + total_remaining_installments
    
    if total_installments > 0:
        overall_progress = (total_paid_installments / total_installments) * 100
    else:
        overall_progress = 0
        
    return render_template('debts.html', 
                           debts=debts, 
                           total_debt=total_debt,
                           overall_progress=overall_progress)

@bp.route('/add', methods=['POST'])
@login_required
def add_debt():
    name = request.form.get('name')
    amount = request.form.get('amount')
    inst_value = request.form.get('inst_value') # Valor da parcela
    paid = request.form.get('paid')
    total_installments = request.form.get('total_installments') # Total de Parcelas (Ex: 12)
    
    if not name or not amount:
        flash('Nome e valor são obrigatórios.', 'error')
        return redirect(url_for('debts.list_debts'))
        
    try:
        # Lógica de parcelas
        paid_val = int(paid) if paid else 0
        total_val = int(total_installments) if total_installments else 0
        
        # Se o usuário informou o total, calculamos o restante. 
        if total_val > 0:
            remaining_val = total_val - paid_val
            if remaining_val < 0: remaining_val = 0
        else:
            remaining_val = 0

        new_debt = Debt(
            name=name,
            total_amount=Decimal(amount),
            installment_value=Decimal(inst_value) if inst_value else Decimal(0),
            installments_paid=paid_val,
            installments_remaining=remaining_val,
            user_id=current_user.id
        )
        db.session.add(new_debt)
        db.session.commit()
        flash('Dívida adicionada com sucesso!', 'success')
    except Exception as e:
        flash('Erro ao adicionar dívida.', 'error')
        
    return redirect(url_for('debts.list_debts'))

@bp.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete_debt(id):
    debt = Debt.query.get_or_404(id)
    if debt.user_id != current_user.id:
        flash('Acesso negado.', 'error')
        return redirect(url_for('debts.list_debts'))
        
    db.session.delete(debt)
    db.session.commit()
    flash('Dívida removida.', 'success')
    return redirect(url_for('debts.list_debts'))
