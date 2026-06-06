from app import create_app, db

# Tenta importar o modelo User (ajuste o import se o seu projeto usar outro caminho)
try:
    from app.models import User
except ImportError:
    from app import User
    
from flask_bcrypt import generate_password_hash

app = create_app()

with app.app_context():
    # Lista com os novos usuários solicitados
    novos_usuarios = [
        {"username": "Fabrício", "password": "Fabricio123"},
        {"username": "Guilherme", "password": "Guilherme 123"},
        {"username": "Luis Carlos", "password": "Uninove2026"}
    ]
    
    for u in novos_usuarios:
        # Verifica se o usuário já existe para não duplicar
        user_exists = User.query.filter_by(username=u["username"]).first()
        
        if not user_exists:
            # Criptografa a senha usando o padrão do seu projeto (Bcrypt)
            hashed_pw = generate_password_hash(u["password"]).decode('utf-8')
            
            # CORREÇÃO: Ajustado de 'password' para 'password_hash' conforme a estrutura do banco
            novo_usuario = User(username=u["username"], password_hash=hashed_pw)
            
            db.session.add(novo_usuario)
            print(f"✅ Usuário '{u['username']}' adicionado à fila.")
        else:
            print(f"⚠️ Usuário '{u['username']}' já existe no banco de dados.")
            
    # Salva definitivamente no banco de dados
    db.session.commit()
    print("🚀 Todos os novos usuários foram registrados com sucesso!")