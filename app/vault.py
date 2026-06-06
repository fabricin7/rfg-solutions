from flask import (
    Blueprint, render_template, request, redirect, 
    url_for, flash, current_app
)
from flask_login import login_required, current_user
from cryptography.fernet import Fernet
from .models import VaultEntry, Category # Importar Category
from . import db

# Define o Blueprint
bp = Blueprint('vault', __name__, url_prefix='/vault')

def get_fernet():
    """Pega a chave do app.config e cria um objeto Fernet"""
    key = current_app.config['FERNET_KEY']
    return Fernet(key)

@bp.route('/', methods=['GET'])
@login_required
def list_entries():
    """Mostra todas as senhas (e descriptografa o username para exibição)"""
    
    f = get_fernet()
    # Pega as senhas
    user_entries = VaultEntry.query.filter_by(user_id=current_user.id).order_by(VaultEntry.service_name).all()
    
    # --- NOVO: Pega as categorias para o dropdown ---
    user_categories = Category.query.filter_by(user_id=current_user.id).order_by(Category.name).all()
    
    decrypted_entries = []
    revealed_password = None
    reveal_id = request.args.get('reveal_id', type=int)

    for entry in user_entries:
        try:
            decrypted_username = f.decrypt(entry.encrypted_username).decode('utf-8')
            
            # Prepara o objeto para o template
            entry_data = {
                'id': entry.id,
                'service_name': entry.service_name,
                'username': decrypted_username,
                # --- NOVO: Adiciona o nome da categoria ---
                'category_name': entry.category.name if entry.category else 'Sem Categoria'
            }
            decrypted_entries.append(entry_data)
            
            if entry.id == reveal_id:
                revealed_password = f.decrypt(entry.encrypted_password).decode('utf-8')

        except Exception as e:
            flash(f'Erro ao descriptografar a entrada "{entry.service_name}". A chave mudou?', 'error')
    
    return render_template(
        'vault.html', 
        entries=decrypted_entries,
        categories=user_categories, # --- NOVO: Envia categorias para o template ---
        revealed_password=revealed_password,
        revealed_id=reveal_id
    )

@bp.route('/add', methods=['POST'])
@login_required
def add_entry():
    """Adiciona uma nova entrada (criptografando)"""
    service_name = request.form.get('service_name')
    username = request.form.get('username')
    password = request.form.get('password')
    # --- NOVO: Pega o ID da categoria do formulário ---
    category_id = request.form.get('category_id')
    
    if not all([service_name, username, password]):
        flash('Serviço, Usuário e Senha são obrigatórios.', 'error')
        return redirect(url_for('vault.list_entries'))
        
    try:
        f = get_fernet()
        encrypted_username = f.encrypt(username.encode('utf-8'))
        encrypted_password = f.encrypt(password.encode('utf-8'))
        
        # Converte o ID da categoria (se "" -> None)
        category_id = int(category_id) if category_id else None
        
        new_entry = VaultEntry(
            service_name=service_name,
            encrypted_username=encrypted_username,
            encrypted_password=encrypted_password,
            author=current_user,
            category_id=category_id # --- NOVO: Salva o ID da categoria ---
        )
        db.session.add(new_entry)
        db.session.commit()
        flash('Entrada salva com sucesso!', 'success')
        
    except Exception as e:
        db.session.rollback() # Desfaz a transação em caso de erro
        flash(f'Erro ao salvar entrada: {e}', 'error')
        
    return redirect(url_for('vault.list_entries'))

@bp.route('/delete/<int:entry_id>')
@login_required
def delete_entry(entry_id):
    """Deleta uma entrada do cofre"""
    entry_to_delete = VaultEntry.query.get_or_404(entry_id)
    
    if entry_to_delete.user_id != current_user.id:
        flash('Você não tem permissão para deletar esta entrada.', 'error')
        return redirect(url_for('vault.list_entries'))
    
    try:
        db.session.delete(entry_to_delete)
        db.session.commit()
        flash('Entrada deletada.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao deletar entrada: {e}', 'error')
        
    return redirect(url_for('vault.list_entries'))