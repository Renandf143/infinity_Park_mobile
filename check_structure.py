#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect('infinity.db')
cursor = conn.cursor()

# Verificar estrutura das tabelas principais
tables = ['usuarios', 'atracoes', 'shows_eventos', 'locais_parque', 'admin_users']

for table in tables:
    print(f"\n📋 Estrutura da tabela {table}:")
    try:
        cursor.execute(f"PRAGMA table_info({table})")
        columns = cursor.fetchall()
        for col in columns:
            print(f"  - {col[1]} ({col[2]})")
        
        # Mostrar alguns dados de exemplo
        cursor.execute(f"SELECT * FROM {table} LIMIT 2")
        rows = cursor.fetchall()
        if rows:
            print(f"  📄 Exemplo de dados:")
            for row in rows:
                print(f"    {row}")
    except Exception as e:
        print(f"  ❌ Erro: {e}")

conn.close()