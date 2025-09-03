#!/usr/bin/env python3
"""
Verificação Rápida - Infinity Park
Verifica se o sistema está pronto para execução
"""

import os
import sys
import sqlite3

def verificar_arquivos_essenciais():
    """Verifica arquivos essenciais"""
    print("🔍 Verificando arquivos essenciais...")
    
    arquivos = {
        'main.py': 'Arquivo principal do aplicativo',
        'infinity.db': 'Banco de dados',
        'kv/principal.kv': 'Interface da tela principal',
        'kv/admin_panel.kv': 'Interface do painel administrativo'
    }
    
    todos_ok = True
    
    for arquivo, descricao in arquivos.items():
        if os.path.exists(arquivo):
            print(f"✅ {arquivo} - {descricao}")
        else:
            print(f"❌ {arquivo} - {descricao} (AUSENTE)")
            todos_ok = False
    
    return todos_ok

def verificar_dependencias():
    """Verifica dependências Python"""
    print("\n🔍 Verificando dependências...")
    
    dependencias = ['kivy', 'kivymd']
    todas_ok = True
    
    for dep in dependencias:
        try:
            __import__(dep)
            print(f"✅ {dep} instalado")
        except ImportError:
            print(f"❌ {dep} não instalado")
            print(f"   Instale com: pip install {dep}")
            todas_ok = False
    
    return todas_ok

def verificar_banco():
    """Verifica banco de dados"""
    print("\n🔍 Verificando banco de dados...")
    
    if not os.path.exists('infinity.db'):
        print("❌ Banco infinity.db não encontrado")
        return False
    
    try:
        conn = sqlite3.connect('infinity.db')
        cursor = conn.cursor()
        
        # Verificar tabelas principais
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tabelas = [row[0] for row in cursor.fetchall()]
        
        tabelas_essenciais = ['usuarios', 'atracoes', 'shows_eventos', 'hoteis']
        
        for tabela in tabelas_essenciais:
            if tabela in tabelas:
                cursor.execute(f"SELECT COUNT(*) FROM {tabela}")
                count = cursor.fetchone()[0]
                print(f"✅ Tabela {tabela} ({count} registros)")
            else:
                print(f"⚠️ Tabela {tabela} não encontrada")
        
        # Verificar admin
        if 'admin_users' in tabelas:
            cursor.execute("SELECT COUNT(*) FROM admin_users")
            count = cursor.fetchone()[0]
            print(f"✅ Usuários admin ({count} contas)")
        else:
            print("⚠️ Tabela admin_users não encontrada")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Erro no banco: {e}")
        return False

def main():
    print("🎢 INFINITY PARK - VERIFICAÇÃO RÁPIDA")
    print("="*50)
    
    arquivos_ok = verificar_arquivos_essenciais()
    deps_ok = verificar_dependencias()
    banco_ok = verificar_banco()
    
    print("\n" + "="*50)
    
    if arquivos_ok and deps_ok and banco_ok:
        print("🎉 SISTEMA PRONTO!")
        print("\n🚀 Para executar:")
        print("   python main.py")
        print("\n🔧 Para acessar o painel admin:")
        print("   Clique no ícone Admin na tela principal")
        print("   Usuário: admin | Senha: admin123")
        return True
    else:
        print("🚫 SISTEMA COM PROBLEMAS")
        print("   Corrija os erros acima antes de executar")
        return False

if __name__ == "__main__":
    main()