from . import db
from flask_login import UserMixin
from sqlalchemy.sql import func
from datetime import datetime 
import enum # Importa a biblioteca de 'Enum'

# --- MODELO DE USUÁRIO (com nova relação 'expenses') ---
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    
    # Relações
    notes = db.relationship('Note', backref='author', lazy=True, cascade="all, delete-orphan")
    vault_entries = db.relationship('VaultEntry', backref='author', lazy=True, cascade="all, delete-orphan")
    categories = db.relationship('Category', backref='author', lazy=True, cascade="all, delete-orphan")
    financial_summaries = db.relationship('FinancialSummary', backref='author', lazy=True, cascade="all, delete-orphan")
    expense_items = db.relationship('ExpenseItem', backref='author', lazy=True, cascade="all, delete-orphan")
    debts = db.relationship('Debt', backref='author', lazy=True, cascade="all, delete-orphan") # <-- NOVO: Dívidas


# --- NOVO MODELO: DÍVIDAS (Debts) ---
class Debt(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False) # Ex: Nubank, Serasa
    total_amount = db.Column(db.Numeric(12, 2), nullable=False, default=0) # Valor total
    installment_value = db.Column(db.Numeric(10, 2), nullable=False, default=0) # <-- NOVO: Valor da parcela
    installments_paid = db.Column(db.Integer, nullable=False, default=0) # Parcelas pagas
    installments_remaining = db.Column(db.Integer, nullable=False, default=0) # Parcelas restantes
    
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)


# --- MODELOS ANTIGOS (Sem alteração) ---
class Note(db.Model):
    # ... (código igual)
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

class Category(db.Model):
    # ... (código igual)
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

class VaultEntry(db.Model):
    # ... (código igual)
    id = db.Column(db.Integer, primary_key=True)
    service_name = db.Column(db.String(100), nullable=False) 
    encrypted_username = db.Column(db.LargeBinary, nullable=False)
    encrypted_password = db.Column(db.LargeBinary, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=True)
    category = db.relationship('Category', backref='vault_entries')


# --- MODELO DE RESUMO (Simplificado para Rendas) ---
class FinancialSummary(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    month = db.Column(db.Integer, nullable=False)
    year = db.Column(db.Integer, nullable=False)
    
    # Vamos manter apenas as Rendas aqui
    salary = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    extra_income = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    __table_args__ = (db.UniqueConstraint('user_id', 'month', 'year', name='_user_month_year_uc'),)


# --- NOVO MODELO: ITENS DE DESPESA (Granular) ---

# Cria um "Enum" para as categorias - Agora com OUTRAS
class ExpenseCategory(enum.Enum):
    CARD = "Cartão de Crédito"
    LOAN = "Empréstimo"
    FIXED_COST = "Conta Fixa"
    SUBSCRIPTION = "Assinatura"
    OTHER = "Outras Despesas"

class ExpenseItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    
    # Para identificar o item (ex: 11, 2025)
    month = db.Column(db.Integer, nullable=False)
    year = db.Column(db.Integer, nullable=False)
    
    # O tipo de despesa (CARD, LOAN, etc.)
    category = db.Column(db.Enum(ExpenseCategory), nullable=False)
    
    description = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    is_paid = db.Column(db.Boolean, default=False) # <-- NOVO: Status de pagamento
    
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

# --- NOVO MODELO: INVESTIMENTOS (Persistente) ---
class Investment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Numeric(12, 2), nullable=False, default=0) # Valor acumulado
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)