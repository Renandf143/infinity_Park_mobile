"""
Configurações e utilitários para tornar o app mais robusto
"""
import os
import sys
import sqlite3
from pathlib import Path

def get_app_directory():
    """Retorna o diretório do aplicativo de forma compatível"""
    if getattr(sys, 'frozen', False):
        # Se executando como executável
        return os.path.dirname(sys.executable)
    else:
        # Se executando como script Python
        return os.path.dirname(os.path.abspath(__file__))

def get_assets_path():
    """Retorna o caminho para os assets de forma compatível"""
    app_dir = get_app_directory()
    assets_path = os.path.join(app_dir, "assets")
    
    # Criar diretório assets se não existir
    if not os.path.exists(assets_path):
        os.makedirs(assets_path, exist_ok=True)
        
    return assets_path

def get_database_path():
    """Retorna o caminho para o banco de dados"""
    app_dir = get_app_directory()
    return os.path.join(app_dir, "infinity.db")

def verificar_dependencias():
    """Verifica se todas as dependências estão instaladas"""
    dependencias = {
        'kivy': 'kivy',
        'kivymd': 'kivymd',
        'sqlite3': 'sqlite3',
        'PIL': 'pillow'
    }
    
    faltando = []
    
    for nome, pacote in dependencias.items():
        try:
            __import__(nome)
        except ImportError:
            faltando.append(pacote)
    
    if faltando:
        print(f"⚠️ Dependências faltando: {', '.join(faltando)}")
        print("Execute: pip install " + " ".join(faltando))
        return False
    
    return True

def criar_diretorios_necessarios():
    """Cria todos os diretórios necessários para o app"""
    app_dir = get_app_directory()
    
    diretorios = [
        "assets",
        "assets/imagens",
        "assets/imagens/imagens_interfaces_park",
        "assets/imagens/imagens_interfaces_park/Atracoes",
        "assets/imagens/imagens_interfaces_park/Shows e Eventos",
        "assets/videos",
        "data",
        "logs"
    ]
    
    for diretorio in diretorios:
        caminho = os.path.join(app_dir, diretorio)
        os.makedirs(caminho, exist_ok=True)

def verificar_arquivo_existe(caminho):
    """Verifica se um arquivo existe, se não, cria um placeholder"""
    if not os.path.exists(caminho):
        # Se for uma imagem, criar um placeholder
        if caminho.endswith(('.png', '.jpg', '.jpeg')):
            # Criar diretório se necessário
            os.makedirs(os.path.dirname(caminho), exist_ok=True)
            # Retornar caminho para imagem padrão
            return "assets/imagens/placeholder.png"
        # Se for um vídeo, retornar None
        elif caminho.endswith(('.mp4', '.avi', '.mov')):
            return None
    
    return caminho

def inicializar_configuracoes():
    """Inicializa todas as configurações necessárias"""
    print("🚀 Inicializando configurações do Infinity Park...")
    
    # Verificar dependências
    if not verificar_dependencias():
        return False
    
    # Criar diretórios
    criar_diretorios_necessarios()
    
    print("✅ Configurações inicializadas com sucesso!")
    return True