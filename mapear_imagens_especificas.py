#!/usr/bin/env python3
"""
Script para mapear imagens específicas para cada atração
"""

def mapear_imagens_por_atracao():
    """Mapeia imagens específicas para cada atração"""
    try:
        # Ler o arquivo
        with open('main.py', 'r', encoding='utf-8') as f:
            conteudo = f.read()
        
        # Mapeamentos específicos por nome de atração
        mapeamentos = [
            # Carrossel Encantado
            ('nome": "Carrossel Encantado"', 'torre infinita.png', 'carroceu encantado.png'),
            
            # Rio Aventura
            ('nome": "Rio Aventura"', 'tsunami tropical.png', 'rio_aventura_1.099Z.png'),
            
            # Roda Gigante (usar torre infinita como placeholder)
            ('nome": "Roda Gigante"', 'torre infinita.png', 'torre infinita.png'),
            
            # Tsunami Tropical (manter tsunami tropical)
            ('nome": "Tsunami Tropical"', 'torre infinita.png', 'tsunami tropical.png'),
        ]
        
        # Aplicar mapeamentos
        for nome_atracao, imagem_antiga, imagem_nova in mapeamentos:
            # Procurar a seção da atração e substituir a imagem
            linhas = conteudo.split('\n')
            for i, linha in enumerate(linhas):
                if nome_atracao in linha:
                    # Procurar a linha da imagem nas próximas 10 linhas
                    for j in range(i, min(i+10, len(linhas))):
                        if 'imagem": "' in linhas[j] and imagem_antiga in linhas[j]:
                            linhas[j] = linhas[j].replace(imagem_antiga, imagem_nova)
                            print(f"✅ {nome_atracao.split('"')[1]}: {imagem_antiga} -> {imagem_nova}")
                            break
            
            conteudo = '\n'.join(linhas)
        
        # Escrever o arquivo atualizado
        with open('main.py', 'w', encoding='utf-8') as f:
            f.write(conteudo)
        
        print("✅ Mapeamento específico de imagens concluído!")
        
    except Exception as e:
        print(f"❌ Erro ao mapear imagens: {e}")

if __name__ == "__main__":
    mapear_imagens_por_atracao()