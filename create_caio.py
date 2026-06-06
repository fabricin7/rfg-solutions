from app import create_app, db
from app.models import User
from flask_bcrypt import Bcrypt

app = create_app()
bcrypt = Bcrypt(app)

with app.app_context():
    caio_exists = User.query.filter_by(username='Caio').first()
    if not caio_exists:
        print(">>> Criando usuário 'Caio'...")
        senha_hash = bcrypt.generate_password_hash('Caio@2026').decode('utf-8')
        caio = User(username='Caio', password_hash=senha_hash)
        db.session.add(caio)
        db.session.commit()
        print(">>> Usuário 'Caio' criado com sucesso!")
    else:
        print(">>> Usuário 'Caio' já existe.")
