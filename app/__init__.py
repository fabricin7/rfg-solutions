import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt

db = SQLAlchemy()
bcrypt = Bcrypt()
login_manager = LoginManager()

login_manager.login_view = 'auth.login'
login_manager.login_message = 'Por favor, faça login para acessar esta página.'
login_manager.login_message_category = 'info'

def create_app():
    import sys
    import os

    # Determina o diretório base (onde estão os arquivos de código/templates/static)
    if getattr(sys, 'frozen', False):
        # Se for um executável (PyInstaller)
        template_folder = os.path.join(sys._MEIPASS, 'app', 'templates')
        static_folder = os.path.join(sys._MEIPASS, 'app', 'static')
        # A pasta de instância (banco de dados) deve ficar ao lado do executável, não dentro dos temporários
        base_dir = os.path.dirname(sys.executable)
        instance_path = os.path.join(base_dir, 'instance')
        app = Flask(__name__, 
                    template_folder=template_folder,
                    static_folder=static_folder,
                    instance_path=instance_path)
    else:
        # Modo de desenvolvimento normal
        app = Flask(__name__, instance_relative_config=True)

    # --- CONFIGURAÇÃO ---
    app.config['SECRET_KEY'] = 'uma-chave-secreta-muito-segura-ryan'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(app.instance_path, 'RyanHub.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['FERNET_KEY'] = b'gegQozu6Eyf1pHIvbBiqHjb_d3k7fBNftCxcUG0GYPM=' # Sua chave

    # --- NOVO: CONFIGURAR IDIOMA PARA DATAS ---
    import locale
    try:
        locale.setlocale(locale.LC_TIME, '')
    except locale.Error:
        try:
            locale.setlocale(locale.LC_TIME, 'pt_BR.UTF-8')
        except locale.Error:
            locale.setlocale(locale.LC_TIME, 'C')

    # Garante que a pasta instance existe
    if not os.path.exists(app.instance_path):
        os.makedirs(app.instance_path)

    # --- INICIALIZA EXTENSÕES ---
    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)

    from . import models 

    @login_manager.user_loader
    def load_user(user_id):
        return models.User.query.get(int(user_id))

    setup_database(app)

    # --- REGISTRA OS BLUEPRINTS ---
    from . import auth
    app.register_blueprint(auth.bp)
    
    from . import main
    app.register_blueprint(main.bp)

    from . import notes
    app.register_blueprint(notes.bp)

    from . import vault
    app.register_blueprint(vault.bp)
    
    from . import categories
    app.register_blueprint(categories.bp)
    
    # --- REGISTRA O NOVO MÓDULO FINANCE ---
    from . import finance
    app.register_blueprint(finance.bp)
    
    from . import debts
    app.register_blueprint(debts.bp)
    # ----------------------------------------

    return app


def setup_database(app):
    with app.app_context():
        # Agora vai criar a tabela 'FinancialSummary' também
        db.create_all() 
        
        from .models import User 
        user_exists = User.query.filter_by(username='ryan').first()
        
        if not user_exists:
            print(">>> Criando usuário padrão 'ryan'...")
            senha_hash = bcrypt.generate_password_hash('rdsm0987').decode('utf-8')
            novo_user = User(username='ryan', password_hash=senha_hash)
            db.session.add(novo_user)
            db.session.commit()
            print(">>> Usuário 'ryan' criado com sucesso!")
        else:
            print(">>> Usuário 'ryan' já existe.")