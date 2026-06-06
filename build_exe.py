import PyInstaller.__main__
import os
import sys

# Nome do executável
exe_name = 'RyanHUB'

# Caminhos das pastas para incluir
# No Windows, o separador no comando do PyInstaller deve ser ';'
add_data = [
    ('app/templates;app/templates'),
    ('app/static;app/static'),
]

# Argumentos do PyInstaller
args = [
    'run.py',                # Script principal
    '--name=%s' % exe_name,  # Nome do EXE
    '--onefile',             # Criar um único arquivo executável
    '--noconsole',           # Não abrir janela de console ao rodar o app
    '--clean',               # Limpar cache antes de buildar
]

# Adiciona as pastas de templates e static
for data in add_data:
    args.append('--add-data=%s' % data)

# Inicia o processo de build
if __name__ == '__main__':
    print(f">>> Iniciando build do {exe_name}...")
    PyInstaller.__main__.run(args)
    print(f"\n>>> Build concluído com sucesso!")
    print(f">>> O executável está na pasta 'dist/'.")
    print(f">>> Lembre-se: Na primeira execução, uma pasta 'instance/' será criada ao lado do EXE com o novo banco de dados.")
