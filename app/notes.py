from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from .models import Note
from . import db

# Define o Blueprint
bp = Blueprint('notes', __name__, url_prefix='/notes')

@bp.route('/')
@login_required
def list_notes():
    """Mostra todas as notas do usuário logado"""
    # Filtra as notas para pegar apenas as do usuário atual
    user_notes = Note.query.filter_by(user_id=current_user.id).order_by(Note.created_at.desc()).all()
    return render_template('notes.html', notes=user_notes)

@bp.route('/add', methods=['POST'])
@login_required
def add_note():
    """Adiciona uma nova nota"""
    title = request.form.get('title')
    content = request.form.get('content')
    
    if not title or not content:
        flash('Título e conteúdo são obrigatórios.', 'error')
    else:
        # Cria a nova nota associada ao usuário atual
        new_note = Note(title=title, content=content, author=current_user)
        db.session.add(new_note)
        db.session.commit()
        flash('Nota adicionada com sucesso!', 'success')
        
    return redirect(url_for('notes.list_notes'))

@bp.route('/delete/<int:note_id>')
@login_required
def delete_note(note_id):
    """Deleta uma nota"""
    # Encontra a nota pelo ID
    note_to_delete = Note.query.get_or_404(note_id)
    
    # VERIFICAÇÃO DE SEGURANÇA:
    # Garante que o usuário só pode deletar as próprias notas
    if note_to_delete.user_id != current_user.id:
        flash('Você não tem permissão para deletar esta nota.', 'error')
        return redirect(url_for('notes.list_notes'))
    
    try:
        db.session.delete(note_to_delete)
        db.session.commit()
        flash('Nota deletada.', 'success')
    except Exception as e:
        flash(f'Erro ao deletar nota: {e}', 'error')
        
    return redirect(url_for('notes.list_notes'))