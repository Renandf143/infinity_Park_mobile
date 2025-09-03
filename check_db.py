#!/usr/bin/env python3
import sqlite3

try:
    conn = sqlite3.connect('infinity.db')
    cursor = conn.cursor()
    
    # Listar tabelas
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    
    print("📊 Tabelas existentes no banco:")
    for table in tables:
        print(f"- {table[0]}")
        
        # Contar registros em cada tabela
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
            count = cursor.fetchone()[0]
            print(f"  └─ {count} registros")
        except:
            print("  └─ Erro ao contar registros")
    
    conn.close()
    print("\n✅ Verificação concluída")
    
except Exception as e:
    print(f"❌ Erro: {e}")