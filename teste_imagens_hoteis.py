#!/usr/bin/env python3
"""
Teste das imagens dos hotéis
"""

from sistema_hoteis import DatabaseHoteis

# Inicializar banco
DatabaseHoteis.inicializar_tabelas()

# Obter hotéis
hoteis = DatabaseHoteis.obter_hoteis()

print(f"🏨 Total de hotéis: {len(hoteis)}")
print("\n📋 Lista de hotéis com imagens:")

for hotel in hoteis:
    nome = hotel.get('nome', 'Sem nome')
    imagem = hotel.get('imagem_principal', 'Sem imagem')
    print(f"  • {nome}")
    print(f"    Imagem: {imagem}")
    print()

print("✅ Teste concluído!")