from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from .models import Category
from . import db

# Define o Blueprint
bp = Blueprint('categories', __name__, url_prefix='/categories')

@bp.route('/', methods=['GET'])
@login_required
def list_categories():
    """Mostra o formulário de adicionar e a lista de categorias"""
    user_categories = Category.query.filter_by(user_id=current_user.id).order_by(Category.name).all()
    return render_template('categories.html', categories=user_categories)

@bp.route('/add', methods=['POST'])
@login_required
def add_category():
    """Adiciona uma nova categoria"""
    name = request.form.get('name')
    
    if not name:
        flash('O nome da categoria é obrigatório.', 'error')
        return redirect(url_for('categories.list_categories'))
        
    # Verifica se a categoria já existe para este usuário
    exists = Category.query.filter_by(user_id=current_user.id, name=name).first()
    if exists:
        flash('Você já tem uma categoria com esse nome.', 'error')
    else:
        try:
            new_category = Category(name=name, author=current_user)
            db.session.add(new_category)
            db.session.commit()
            flash('Categoria adicionada com sucesso!', 'success')
        except Exception as e:
            flash(f'Erro ao salvar categoria: {e}', 'error')
            
    return redirect(url_for('categories.list_categories'))

@bp.route('/delete/<int:category_id>')
@login_required
def delete_category(category_id):
    """Deleta uma categoria"""
    category_to_delete = Category.query.get_or_404(category_id)
    
    # Garante que o usuário só pode deletar as próprias categorias
    if category_to_delete.user_id != current_user.id:
        flash('Você não tem permissão para deletar esta categoria.', 'error')
        return redirect(url_for('categories.list_categories'))
    
    try:
        # Nota: As senhas associadas não serão deletadas,
        # apenas ficarão "Sem Categoria" (pois o category_id será setado para NULL)
        db.session.delete(category_to_delete)
        db.session.commit()
        flash('Categoria deletada.', 'success')
    except Exception as e:
        flash(f'Erro ao deletar categoria: {e}', 'error')
        
    return redirect(url_for('categories.list_categories'))