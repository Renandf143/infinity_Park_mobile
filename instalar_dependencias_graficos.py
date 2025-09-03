#!/usr/bin/env python3
"""
Instalador de Dependências para Gráficos Avançados
Instala as bibliotecas necessárias para os gráficos do painel administrativo
"""

import subprocess
import sys
import os

def instalar_pacote(pacote):
    """Instala um pacote usando pip"""
    try:
        print(f"📦 Instalando {pacote}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", pacote])
        print(f"✅ {pacote} instalado com sucesso!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao instalar {pacote}: {e}")
        return False

def verificar_instalacao(pacote):
    """Verifica se um pacote está instalado"""
    try:
        __import__(pacote)
        print(f"✅ {pacote} já está instalado")
        return True
    except ImportError:
        print(f"⚠️ {pacote} não está instalado")
        return False

def main():
    """Função principal do instalador"""
    print("🚀 Instalador de Dependências - Gráficos Avançados")
    print("=" * 60)
    
    # Lista de dependências necessárias
    dependencias = [
        ("matplotlib", "matplotlib"),
        ("numpy", "numpy"),
        ("Pillow", "PIL"),
        ("seaborn", "seaborn")
    ]
    
    # Verificar quais pacotes precisam ser instalados
    pacotes_para_instalar = []
    
    for pacote_pip, pacote_import in dependencias:
        if not verificar_instalacao(pacote_import):
            pacotes_para_instalar.append(pacote_pip)
    
    if not pacotes_para_instalar:
        print("\n🎉 Todas as dependências já estão instaladas!")
        return True
    
    print(f"\n📋 Pacotes a serem instalados: {', '.join(pacotes_para_instalar)}")
    
    # Instalar pacotes
    sucesso = True
    for pacote in pacotes_para_instalar:
        if not instalar_pacote(pacote):
            sucesso = False
    
    if sucesso:
        print("\n🎉 Todas as dependências foram instaladas com sucesso!")
        print("📊 Os gráficos avançados estão prontos para uso!")
    else:
        print("\n❌ Algumas dependências falharam na instalação.")
        print("💡 Tente executar manualmente: pip install matplotlib numpy Pillow seaborn")
    
    return sucesso

def testar_graficos():
    """Testa se os gráficos podem ser criados"""
    try:
        print("\n🧪 Testando criação de gráficos...")
        
        import matplotlib
        matplotlib.use('Agg')  # Backend sem interface gráfica
        import matplotlib.pyplot as plt
        import numpy as np
        
        # Criar um gráfico simples de teste
        fig, ax = plt.subplots(figsize=(4, 3))
        x = np.linspace(0, 10, 100)
        y = np.sin(x)
        ax.plot(x, y)
        ax.set_title('Teste de Gráfico')
        
        # Salvar em buffer para testar
        import io
        buf = io.BytesIO()
        fig.savefig(buf, format='png')
        plt.close(fig)
        
        print("✅ Teste de gráficos passou!")
        return True
        
    except Exception as e:
        print(f"❌ Erro no teste de gráficos: {e}")
        return False

if __name__ == "__main__":
    # Executar instalação
    if main():
        # Testar se tudo funciona
        testar_graficos()
    
    input("\n⏸️ Pressione Enter para continuar...")