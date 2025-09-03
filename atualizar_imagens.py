#!/usr/bin/env python3
"""
Script para atualizar as imagens das atrações no main.py
"""

# Mapeamento das imagens antigas para as novas
mapeamento_imagens = {
    # Montanha Russa
    "assets/imagens/imagens_interfaces_park/Atracoes/pagina principal/imagem tela principal - Montanha Russa Infinita.png": 
    "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/montanha infinita.png",
    
    # Tsunami Tropical
    "assets/imagens/imagens_interfaces_park/Atracoes/pagina principal/imagem da cascata azul.png": 
    "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/tsunami tropical.png",
    
    # Torre do Infinito
    "assets/imagens/imagens_interfaces_park/Atracoes/pagina principal/imagem tela principal.png": 
    "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/torre infinita.png",
    
    # Rio Aventura (algumas atrações aquáticas)
    "assets/imagens/imagens_interfaces_park/Atracoes/pagina principal/rio_aventura_1.099Z.png": 
    "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/rio_aventura_1.099Z.png"
}

def atualizar_imagens():
    """Atualiza as imagens no arquivo main.py"""
    try:
        # Ler o arquivo
        with open('main.py', 'r', encoding='utf-8') as f:
            conteudo = f.read()
        
        # Fazer as substituições
        for imagem_antiga, imagem_nova in mapeamento_imagens.items():
            conteudo = conteudo.replace(imagem_antiga, imagem_nova)
            print(f"✅ Substituído: {imagem_antiga.split('/')[-1]} -> {imagem_nova.split('/')[-1]}")
        
        # Escrever o arquivo atualizado
        with open('main.py', 'w', encoding='utf-8') as f:
            f.write(conteudo)
        
        print("✅ Todas as imagens foram atualizadas com sucesso!")
        
    except Exception as e:
        print(f"❌ Erro ao atualizar imagens: {e}")

if __name__ == "__main__":
    atualizar_imagens()