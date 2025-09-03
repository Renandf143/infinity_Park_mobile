#!/usr/bin/env python3
"""
Debug da tela de hotéis
"""

import os
from kivy.lang import Builder

def debug_kv_hoteis():
    """Debug do arquivo .kv de hotéis"""
    print("🔍 Debugando arquivo .kv de hotéis...")
    
    kv_path = 'kv/lista_hoteis.kv'
    
    if not os.path.exists(kv_path):
        print(f"❌ Arquivo {kv_path} não encontrado")
        return False
    
    try:
        with open(kv_path, 'r', encoding='utf-8') as f:
            conteudo = f.read()
        
        print(f"✅ Arquivo carregado - {len(conteudo)} caracteres")
        
        # Verificar se tem a classe correta
        if '<ListaHoteisScreen>' in conteudo:
            print("✅ Classe ListaHoteisScreen encontrada no .kv")
        else:
            print("❌ Classe ListaHoteisScreen não encontrada no .kv")
        
        # Verificar se tem container_hoteis
        if 'container_hoteis' in conteudo:
            print("✅ Container container_hoteis encontrado")
        else:
            print("❌ Container container_hoteis não encontrado")
        
        # Tentar carregar o .kv
        try:
            Builder.load_string(conteudo)
            print("✅ Arquivo .kv carregado com sucesso")
        except Exception as e:
            print(f"❌ Erro ao carregar .kv: {e}")
            return False
            
    except Exception as e:
        print(f"❌ Erro ao ler arquivo: {e}")
        return False
    
    return True

def debug_sistema_hoteis():
    """Debug do sistema de hotéis"""
    print("\n🔍 Debugando sistema de hotéis...")
    
    try:
        from sistema_hoteis import ListaHoteisScreen, DatabaseHoteis
        print("✅ Importação OK")
        
        # Testar banco
        hoteis = DatabaseHoteis.obter_hoteis()
        print(f"✅ Banco OK - {len(hoteis)} hotéis")
        
        # Testar tela
        tela = ListaHoteisScreen()
        print("✅ Tela criada")
        
        # Verificar métodos
        metodos = ['carregar_hoteis', 'voltar', 'toggle_pesquisa', 'abrir_detalhes_hotel']
        for metodo in metodos:
            if hasattr(tela, metodo):
                print(f"✅ Método {metodo} OK")
            else:
                print(f"❌ Método {metodo} não encontrado")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro no sistema: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🧪 Debug da tela de hotéis\n")
    
    kv_ok = debug_kv_hoteis()
    sistema_ok = debug_sistema_hoteis()
    
    if kv_ok and sistema_ok:
        print("\n✅ Todos os testes passaram!")
        print("💡 A tela de hotéis deveria estar funcionando.")
        print("💡 Se ainda estiver em branco, pode ser um problema de timing no carregamento.")
    else:
        print("\n❌ Alguns testes falharam.")