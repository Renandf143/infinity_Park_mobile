#!/usr/bin/env python3
"""
Sistema de Gráficos Avançados - Painel Administrativo Infinity Park
Implementa gráficos interativos e profissionais para o dashboard
"""

import matplotlib
matplotlib.use('Agg')  # Backend para não mostrar janela
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Circle
import numpy as np
import sqlite3
import datetime
import io
import base64
from kivy.uix.widget import Widget
from kivy.graphics import Color, Line, Ellipse, Rectangle
from kivy.graphics.texture import Texture
from kivymd.uix.card import MDCard
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivy.metrics import dp
from kivy.uix.image import Image
import random


class GraficosManager:
    """Gerenciador de gráficos para o painel administrativo"""
    
    def __init__(self):
        # Configurar estilo dos gráficos
        plt.style.use('seaborn-v0_8-whitegrid')
        self.cores_primarias = ['#2173D9', '#4CAF50', '#FF9800', '#F44336', '#9C27B0']
        self.cores_secundarias = ['#E3F2FD', '#E8F5E8', '#FFF3E0', '#FFEBEE', '#F3E5F5']
    
    def obter_dados_vendas_periodo(self, dias=30):
        """Obtém dados de vendas por período"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            # Dados dos últimos X dias
            cursor.execute("""
                SELECT DATE(data_compra) as data, 
                       COUNT(*) as vendas, 
                       SUM(valor_total) as receita
                FROM transacoes
                WHERE data_compra >= DATE('now', '-{} days')
                GROUP BY DATE(data_compra)
                ORDER BY data ASC
            """.format(dias))
            
            dados = cursor.fetchall()
            conn.close()
            
            # Se não houver dados, gerar dados simulados
            if not dados:
                dados = self.gerar_dados_simulados_vendas(dias)
            
            return dados
            
        except Exception as e:
            print(f"❌ Erro ao obter dados de vendas: {e}")
            return self.gerar_dados_simulados_vendas(dias)
    
    def gerar_dados_simulados_vendas(self, dias=30):
        """Gera dados simulados realistas para demonstração"""
        dados = []
        base_vendas = 50
        base_receita = 5000
        
        for i in range(dias):
            data = datetime.date.today() - datetime.timedelta(days=dias-i-1)
            
            # Simular variação semanal (fins de semana com mais vendas)
            multiplicador = 1.5 if data.weekday() >= 5 else 1.0
            
            # Adicionar variação aleatória
            variacao = random.uniform(0.7, 1.3)
            
            vendas = int(base_vendas * multiplicador * variacao)
            receita = base_receita * multiplicador * variacao
            
            dados.append((data.strftime('%Y-%m-%d'), vendas, receita))
        
        return dados
    
    def obter_dados_status_atracoes(self):
        """Obtém dados do status das atrações"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT status, COUNT(*) as quantidade
                FROM atracoes
                GROUP BY status
            """)
            
            dados = dict(cursor.fetchall())
            conn.close()
            
            # Garantir que temos todos os status
            status_completo = {
                'ativo': dados.get('ativo', 6),
                'manutencao': dados.get('manutencao', 1),
                'fechado': dados.get('fechado', 1)
            }
            
            return status_completo
            
        except Exception as e:
            print(f"❌ Erro ao obter status das atrações: {e}")
            return {'ativo': 6, 'manutencao': 1, 'fechado': 1}
    
    def criar_grafico_linha_vendas(self, width=800, height=400):
        """Cria gráfico de linha das vendas"""
        dados = self.obter_dados_vendas_periodo(30)
        
        # Preparar dados
        datas = [datetime.datetime.strptime(d[0], '%Y-%m-%d').date() for d in dados]
        vendas = [d[1] for d in dados]
        receitas = [d[2] for d in dados]
        
        # Criar figura
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(width/100, height/100), 
                                       facecolor='white', dpi=100)
        
        # Gráfico de vendas
        ax1.plot(datas, vendas, color=self.cores_primarias[0], linewidth=3, 
                marker='o', markersize=6, markerfacecolor=self.cores_primarias[0])
        ax1.fill_between(datas, vendas, alpha=0.3, color=self.cores_primarias[0])
        ax1.set_title('Vendas de Ingressos (Últimos 30 dias)', fontsize=14, fontweight='bold', pad=20)
        ax1.set_ylabel('Número de Vendas', fontsize=12)
        ax1.grid(True, alpha=0.3)
        ax1.tick_params(axis='x', rotation=45)
        
        # Gráfico de receita
        ax2.plot(datas, receitas, color=self.cores_primarias[1], linewidth=3,
                marker='s', markersize=6, markerfacecolor=self.cores_primarias[1])
        ax2.fill_between(datas, receitas, alpha=0.3, color=self.cores_primarias[1])
        ax2.set_title('Receita (R$)', fontsize=14, fontweight='bold', pad=20)
        ax2.set_ylabel('Receita (R$)', fontsize=12)
        ax2.set_xlabel('Data', fontsize=12)
        ax2.grid(True, alpha=0.3)
        ax2.tick_params(axis='x', rotation=45)
        
        # Formatação das datas
        ax1.xaxis.set_major_formatter(mdates.DateFormatter('%d/%m'))
        ax2.xaxis.set_major_formatter(mdates.DateFormatter('%d/%m'))
        
        plt.tight_layout()
        
        # Converter para imagem
        return self.fig_to_texture(fig)
    
    def criar_grafico_pizza_atracoes(self, width=400, height=400):
        """Cria gráfico de pizza (donut) do status das atrações"""
        dados = self.obter_dados_status_atracoes()
        
        # Preparar dados
        labels = ['Ativas', 'Manutenção', 'Fechadas']
        sizes = [dados['ativo'], dados['manutencao'], dados['fechado']]
        colors = [self.cores_primarias[1], self.cores_primarias[2], self.cores_primarias[3]]
        
        # Criar figura
        fig, ax = plt.subplots(figsize=(width/100, height/100), facecolor='white', dpi=100)
        
        # Criar gráfico donut
        wedges, texts, autotexts = ax.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%',
                                         startangle=90, pctdistance=0.85,
                                         textprops={'fontsize': 12, 'fontweight': 'bold'})
        
        # Criar círculo central para efeito donut
        centre_circle = Circle((0, 0), 0.70, fc='white')
        ax.add_artist(centre_circle)
        
        # Adicionar texto central
        ax.text(0, 0, f'{sum(sizes)}\nAtrações', ha='center', va='center',
                fontsize=16, fontweight='bold', color='#333333')
        
        ax.set_title('Status das Atrações', fontsize=16, fontweight='bold', pad=20)
        
        # Melhorar aparência dos textos
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
        
        plt.tight_layout()
        
        return self.fig_to_texture(fig)
    
    def criar_grafico_barras_ingressos(self, width=600, height=400):
        """Cria gráfico de barras dos ingressos mais vendidos"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT i.nome, COUNT(*) as quantidade, SUM(t.valor_total) as receita
                FROM transacoes t
                JOIN ingressos i ON t.ingresso_id = i.id
                GROUP BY i.id, i.nome
                ORDER BY quantidade DESC
                LIMIT 5
            """)
            
            dados = cursor.fetchall()
            conn.close()
            
            if not dados:
                # Dados simulados
                dados = [
                    ('Ingresso Diário', 45, 5400),
                    ('Ingresso VIP', 28, 5040),
                    ('Passe Semanal', 15, 5250),
                    ('Passe Anual', 8, 7192),
                    ('Ingresso Família', 22, 3520)
                ]
            
        except Exception as e:
            print(f"❌ Erro ao obter dados de ingressos: {e}")
            dados = [
                ('Ingresso Diário', 45, 5400),
                ('Ingresso VIP', 28, 5040),
                ('Passe Semanal', 15, 5250),
                ('Passe Anual', 8, 7192),
                ('Ingresso Família', 22, 3520)
            ]
        
        # Preparar dados
        nomes = [d[0] for d in dados]
        quantidades = [d[1] for d in dados]
        
        # Criar figura
        fig, ax = plt.subplots(figsize=(width/100, height/100), facecolor='white', dpi=100)
        
        # Criar barras
        bars = ax.bar(nomes, quantidades, color=self.cores_primarias[:len(nomes)], 
                     alpha=0.8, edgecolor='white', linewidth=2)
        
        # Adicionar valores nas barras
        for bar, quantidade in zip(bars, quantidades):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                   f'{quantidade}', ha='center', va='bottom', fontweight='bold')
        
        ax.set_title('Ingressos Mais Vendidos', fontsize=16, fontweight='bold', pad=20)
        ax.set_ylabel('Quantidade Vendida', fontsize=12)
        ax.set_xlabel('Tipo de Ingresso', fontsize=12)
        ax.tick_params(axis='x', rotation=45)
        ax.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        
        return self.fig_to_texture(fig)
    
    def criar_grafico_ocupacao_horario(self, width=600, height=300):
        """Cria gráfico da ocupação por horário"""
        # Dados simulados de ocupação por hora
        horas = list(range(9, 22))  # 9h às 21h
        ocupacao = [
            15, 25, 35, 45, 60, 75, 85, 90, 85, 80, 75, 65, 50
        ]
        
        # Criar figura
        fig, ax = plt.subplots(figsize=(width/100, height/100), facecolor='white', dpi=100)
        
        # Criar área preenchida
        ax.fill_between(horas, ocupacao, alpha=0.4, color=self.cores_primarias[0])
        ax.plot(horas, ocupacao, color=self.cores_primarias[0], linewidth=3,
               marker='o', markersize=6)
        
        # Adicionar linha de capacidade máxima
        ax.axhline(y=100, color=self.cores_primarias[3], linestyle='--', 
                  linewidth=2, alpha=0.7, label='Capacidade Máxima')
        
        ax.set_title('Ocupação do Parque por Horário', fontsize=14, fontweight='bold', pad=20)
        ax.set_ylabel('Ocupação (%)', fontsize=12)
        ax.set_xlabel('Horário', fontsize=12)
        ax.set_ylim(0, 110)
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        # Formatação do eixo X
        ax.set_xticks(horas)
        ax.set_xticklabels([f'{h}:00' for h in horas])
        
        plt.tight_layout()
        
        return self.fig_to_texture(fig)
    
    def fig_to_texture(self, fig):
        """Converte figura matplotlib para textura Kivy"""
        # Salvar figura em buffer
        buf = io.BytesIO()
        fig.savefig(buf, format='png', bbox_inches='tight', 
                   facecolor='white', edgecolor='none', dpi=100)
        buf.seek(0)
        
        # Fechar figura para liberar memória
        plt.close(fig)
        
        # Converter para textura Kivy
        from PIL import Image as PILImage
        pil_image = PILImage.open(buf)
        
        # Converter para formato RGBA
        if pil_image.mode != 'RGBA':
            pil_image = pil_image.convert('RGBA')
        
        # Criar textura Kivy
        texture = Texture.create(size=pil_image.size)
        texture.blit_buffer(pil_image.tobytes(), colorfmt='rgba', bufferfmt='ubyte')
        texture.flip_vertical()
        
        buf.close()
        return texture


class GraficoWidget(Widget):
    """Widget personalizado para exibir gráficos"""
    
    def __init__(self, grafico_texture, **kwargs):
        super().__init__(**kwargs)
        self.texture = grafico_texture
        self.bind(size=self.update_graphics, pos=self.update_graphics)
        self.update_graphics()
    
    def update_graphics(self, *args):
        """Atualiza os gráficos quando o widget muda de tamanho"""
        self.canvas.clear()
        if self.texture:
            with self.canvas:
                Color(1, 1, 1, 1)  # Branco
                Rectangle(texture=self.texture, pos=self.pos, size=self.size)


class CardGrafico(MDCard):
    """Card personalizado para conter gráficos"""
    
    def __init__(self, titulo, grafico_texture, **kwargs):
        super().__init__(**kwargs)
        self.elevation = 3
        self.radius = [15, 15, 15, 15]
        self.md_bg_color = [1, 1, 1, 1]
        
        # Layout principal
        layout = MDBoxLayout(
            orientation="vertical",
            padding=[dp(15), dp(15), dp(15), dp(15)],
            spacing=dp(10)
        )
        
        # Título
        titulo_label = MDLabel(
            text=titulo,
            font_size=dp(16),
            bold=True,
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(30)
        )
        layout.add_widget(titulo_label)
        
        # Gráfico
        grafico_widget = GraficoWidget(grafico_texture)
        layout.add_widget(grafico_widget)
        
        self.add_widget(layout)


class GraficosInterativos:
    """Classe para gráficos interativos avançados"""
    
    def __init__(self):
        self.manager = GraficosManager()
    
    def criar_dashboard_graficos(self):
        """Cria um conjunto completo de gráficos para o dashboard"""
        graficos = {}
        
        # Gráfico de vendas
        graficos['vendas'] = self.manager.criar_grafico_linha_vendas(800, 400)
        
        # Gráfico de pizza das atrações
        graficos['atracoes'] = self.manager.criar_grafico_pizza_atracoes(400, 400)
        
        # Gráfico de barras dos ingressos
        graficos['ingressos'] = self.manager.criar_grafico_barras_ingressos(600, 400)
        
        # Gráfico de ocupação
        graficos['ocupacao'] = self.manager.criar_grafico_ocupacao_horario(600, 300)
        
        return graficos
    
    def criar_cards_graficos(self):
        """Cria cards com gráficos para adicionar ao dashboard"""
        graficos = self.criar_dashboard_graficos()
        cards = []
        
        # Card de vendas
        card_vendas = CardGrafico(
            "Análise de Vendas e Receita",
            graficos['vendas'],
            size_hint_y=None,
            height=dp(450)
        )
        cards.append(card_vendas)
        
        # Card de status das atrações
        card_atracoes = CardGrafico(
            "Status das Atrações",
            graficos['atracoes'],
            size_hint_y=None,
            height=dp(450)
        )
        cards.append(card_atracoes)
        
        # Card de ingressos populares
        card_ingressos = CardGrafico(
            "Ingressos Mais Vendidos",
            graficos['ingressos'],
            size_hint_y=None,
            height=dp(450)
        )
        cards.append(card_ingressos)
        
        # Card de ocupação
        card_ocupacao = CardGrafico(
            "Ocupação por Horário",
            graficos['ocupacao'],
            size_hint_y=None,
            height=dp(350)
        )
        cards.append(card_ocupacao)
        
        return cards


# Função utilitária para integração fácil
def obter_graficos_dashboard():
    """Função utilitária para obter gráficos do dashboard"""
    try:
        graficos_interativos = GraficosInterativos()
        return graficos_interativos.criar_cards_graficos()
    except Exception as e:
        print(f"❌ Erro ao criar gráficos: {e}")
        return []


if __name__ == "__main__":
    # Teste dos gráficos
    print("🧪 Testando sistema de gráficos...")
    
    manager = GraficosManager()
    
    # Testar cada tipo de gráfico
    print("📊 Criando gráfico de vendas...")
    vendas_texture = manager.criar_grafico_linha_vendas()
    
    print("🥧 Criando gráfico de pizza...")
    pizza_texture = manager.criar_grafico_pizza_atracoes()
    
    print("📈 Criando gráfico de barras...")
    barras_texture = manager.criar_grafico_barras_ingressos()
    
    print("⏰ Criando gráfico de ocupação...")
    ocupacao_texture = manager.criar_grafico_ocupacao_horario()
    
    print("✅ Todos os gráficos criados com sucesso!")