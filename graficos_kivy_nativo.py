#!/usr/bin/env python3
"""
Gráficos Nativos com Kivy - Painel Administrativo Infinity Park
Implementa gráficos usando apenas Kivy, sem dependências externas
"""

import math
import random
import sqlite3
import datetime
from kivy.uix.widget import Widget
from kivy.graphics import Color, Line, Ellipse, Rectangle, PushMatrix, PopMatrix, Rotate
from kivymd.uix.card import MDCard
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivy.metrics import dp
from kivy.animation import Animation
from kivy.clock import Clock


class GraficoLinhaWidget(Widget):
    """Widget para gráfico de linha nativo do Kivy"""
    
    def __init__(self, dados, titulo="Gráfico", cor_linha=[0.13, 0.45, 0.85, 1], **kwargs):
        super().__init__(**kwargs)
        self.dados = dados
        self.titulo = titulo
        self.cor_linha = cor_linha
        self.bind(size=self.desenhar_grafico, pos=self.desenhar_grafico)
        Clock.schedule_once(lambda dt: self.desenhar_grafico(), 0.1)
    
    def desenhar_grafico(self, *args):
        """Desenha o gráfico de linha"""
        self.canvas.clear()
        
        if not self.dados or len(self.dados) < 2:
            return
        
        # Margens
        margin_x = dp(40)
        margin_y = dp(30)
        
        # Área útil
        width = self.width - 2 * margin_x
        height = self.height - 2 * margin_y
        
        if width <= 0 or height <= 0:
            return
        
        # Encontrar valores mínimo e máximo
        valores = [d[1] for d in self.dados]
        min_val = min(valores)
        max_val = max(valores)
        
        if max_val == min_val:
            max_val = min_val + 1
        
        # Calcular pontos
        pontos = []
        for i, (data, valor) in enumerate(self.dados):
            x = self.x + margin_x + (i / (len(self.dados) - 1)) * width
            y = self.y + margin_y + ((valor - min_val) / (max_val - min_val)) * height
            pontos.extend([x, y])
        
        with self.canvas:
            # Fundo do gráfico
            Color(0.98, 0.98, 0.98, 1)
            Rectangle(pos=(self.x + margin_x, self.y + margin_y), size=(width, height))
            
            # Grid horizontal
            Color(0.9, 0.9, 0.9, 1)
            for i in range(5):
                y_grid = self.y + margin_y + (i / 4) * height
                Line(points=[self.x + margin_x, y_grid, self.x + margin_x + width, y_grid], width=1)
            
            # Grid vertical
            for i in range(len(self.dados)):
                if i % max(1, len(self.dados) // 6) == 0:  # Mostrar apenas algumas linhas
                    x_grid = self.x + margin_x + (i / (len(self.dados) - 1)) * width
                    Line(points=[x_grid, self.y + margin_y, x_grid, self.y + margin_y + height], width=1)
            
            # Área preenchida
            if len(pontos) >= 4:
                Color(self.cor_linha[0], self.cor_linha[1], self.cor_linha[2], 0.3)
                area_pontos = [self.x + margin_x, self.y + margin_y]  # Canto inferior esquerdo
                area_pontos.extend(pontos)  # Pontos da linha
                area_pontos.extend([self.x + margin_x + width, self.y + margin_y])  # Canto inferior direito
                
                # Desenhar polígono preenchido (aproximação com linhas)
                for i in range(0, len(area_pontos) - 2, 2):
                    Line(points=[area_pontos[i], area_pontos[i+1], area_pontos[i+2], area_pontos[i+3]], width=2)
            
            # Linha principal
            Color(self.cor_linha[0], self.cor_linha[1], self.cor_linha[2], 1)
            Line(points=pontos, width=3)
            
            # Pontos
            for i in range(0, len(pontos), 2):
                Ellipse(pos=(pontos[i] - dp(4), pontos[i+1] - dp(4)), size=(dp(8), dp(8)))


class GraficoPizzaWidget(Widget):
    """Widget para gráfico de pizza (donut) nativo do Kivy"""
    
    def __init__(self, dados, titulo="Gráfico Pizza", **kwargs):
        super().__init__(**kwargs)
        self.dados = dados  # Lista de tuplas (label, valor, cor)
        self.titulo = titulo
        self.bind(size=self.desenhar_grafico, pos=self.desenhar_grafico)
        Clock.schedule_once(lambda dt: self.desenhar_grafico(), 0.1)
    
    def desenhar_grafico(self, *args):
        """Desenha o gráfico de pizza"""
        self.canvas.clear()
        
        if not self.dados:
            return
        
        # Centro e raio
        center_x = self.x + self.width / 2
        center_y = self.y + self.height / 2
        raio_externo = min(self.width, self.height) / 3
        raio_interno = raio_externo * 0.6  # Para efeito donut
        
        # Total dos valores
        total = sum(d[1] for d in self.dados)
        if total == 0:
            return
        
        # Desenhar fatias
        angulo_atual = 0
        
        with self.canvas:
            for label, valor, cor in self.dados:
                angulo_fatia = (valor / total) * 360
                
                # Cor da fatia
                Color(cor[0], cor[1], cor[2], 1)
                
                # Desenhar fatia (aproximação com linhas)
                pontos_externos = []
                pontos_internos = []
                
                num_segmentos = max(3, int(angulo_fatia / 5))  # Mais segmentos para fatias maiores
                
                for i in range(num_segmentos + 1):
                    angulo = math.radians(angulo_atual + (i / num_segmentos) * angulo_fatia - 90)
                    
                    # Ponto externo
                    x_ext = center_x + raio_externo * math.cos(angulo)
                    y_ext = center_y + raio_externo * math.sin(angulo)
                    pontos_externos.extend([x_ext, y_ext])
                    
                    # Ponto interno
                    x_int = center_x + raio_interno * math.cos(angulo)
                    y_int = center_y + raio_interno * math.sin(angulo)
                    pontos_internos.extend([x_int, y_int])
                
                # Desenhar contorno da fatia
                if len(pontos_externos) >= 4:
                    Line(points=pontos_externos, width=2)
                if len(pontos_internos) >= 4:
                    Line(points=pontos_internos, width=2)
                
                # Linhas laterais
                if len(pontos_externos) >= 2 and len(pontos_internos) >= 2:
                    Line(points=[pontos_externos[0], pontos_externos[1], 
                               pontos_internos[0], pontos_internos[1]], width=2)
                    Line(points=[pontos_externos[-2], pontos_externos[-1], 
                               pontos_internos[-2], pontos_internos[-1]], width=2)
                
                angulo_atual += angulo_fatia
            
            # Círculo central
            Color(1, 1, 1, 1)
            Ellipse(pos=(center_x - raio_interno, center_y - raio_interno), 
                   size=(raio_interno * 2, raio_interno * 2))
            
            # Contorno do círculo central
            Color(0.8, 0.8, 0.8, 1)
            Line(circle=(center_x, center_y, raio_interno), width=2)


class GraficoBarrasWidget(Widget):
    """Widget para gráfico de barras nativo do Kivy"""
    
    def __init__(self, dados, titulo="Gráfico Barras", **kwargs):
        super().__init__(**kwargs)
        self.dados = dados  # Lista de tuplas (label, valor, cor)
        self.titulo = titulo
        self.bind(size=self.desenhar_grafico, pos=self.desenhar_grafico)
        Clock.schedule_once(lambda dt: self.desenhar_grafico(), 0.1)
    
    def desenhar_grafico(self, *args):
        """Desenha o gráfico de barras"""
        self.canvas.clear()
        
        if not self.dados:
            return
        
        # Margens
        margin_x = dp(30)
        margin_y = dp(40)
        
        # Área útil
        width = self.width - 2 * margin_x
        height = self.height - 2 * margin_y
        
        if width <= 0 or height <= 0:
            return
        
        # Valor máximo
        max_val = max(d[1] for d in self.dados)
        if max_val == 0:
            max_val = 1
        
        # Largura das barras
        bar_width = width / len(self.dados) * 0.8
        bar_spacing = width / len(self.dados)
        
        with self.canvas:
            # Fundo
            Color(0.98, 0.98, 0.98, 1)
            Rectangle(pos=(self.x + margin_x, self.y + margin_y), size=(width, height))
            
            # Grid horizontal
            Color(0.9, 0.9, 0.9, 1)
            for i in range(5):
                y_grid = self.y + margin_y + (i / 4) * height
                Line(points=[self.x + margin_x, y_grid, self.x + margin_x + width, y_grid], width=1)
            
            # Barras
            for i, (label, valor, cor) in enumerate(self.dados):
                bar_height = (valor / max_val) * height
                bar_x = self.x + margin_x + i * bar_spacing + (bar_spacing - bar_width) / 2
                bar_y = self.y + margin_y
                
                # Cor da barra
                Color(cor[0], cor[1], cor[2], 0.8)
                Rectangle(pos=(bar_x, bar_y), size=(bar_width, bar_height))
                
                # Contorno da barra
                Color(cor[0], cor[1], cor[2], 1)
                Line(rectangle=(bar_x, bar_y, bar_width, bar_height), width=2)


class CardGraficoNativo(MDCard):
    """Card com gráfico nativo do Kivy"""
    
    def __init__(self, titulo, widget_grafico, **kwargs):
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
        layout.add_widget(widget_grafico)
        
        self.add_widget(layout)


class GraficosNativosManager:
    """Gerenciador de gráficos nativos do Kivy"""
    
    def __init__(self):
        self.cores = [
            [0.13, 0.45, 0.85, 1],  # Azul
            [0.2, 0.7, 0.3, 1],     # Verde
            [1, 0.6, 0.2, 1],       # Laranja
            [1, 0.3, 0.3, 1],       # Vermelho
            [0.6, 0.2, 0.8, 1]      # Roxo
        ]
    
    def obter_dados_vendas(self):
        """Obtém dados de vendas simulados"""
        dados = []
        for i in range(30):
            data = datetime.date.today() - datetime.timedelta(days=29-i)
            vendas = random.randint(20, 80) + (10 if data.weekday() >= 5 else 0)
            dados.append((data.strftime('%d/%m'), vendas))
        return dados
    
    def obter_dados_atracoes(self):
        """Obtém dados do status das atrações"""
        return [
            ("Ativas", 6, [0.2, 0.7, 0.3, 1]),
            ("Manutenção", 1, [1, 0.6, 0.2, 1]),
            ("Fechadas", 1, [1, 0.3, 0.3, 1])
        ]
    
    def obter_dados_ingressos(self):
        """Obtém dados dos ingressos mais vendidos"""
        return [
            ("Diário", 45, [0.13, 0.45, 0.85, 1]),
            ("VIP", 28, [0.2, 0.7, 0.3, 1]),
            ("Semanal", 15, [1, 0.6, 0.2, 1]),
            ("Anual", 8, [1, 0.3, 0.3, 1]),
            ("Família", 22, [0.6, 0.2, 0.8, 1])
        ]
    
    def criar_grafico_vendas(self):
        """Cria gráfico de vendas"""
        dados = self.obter_dados_vendas()
        return GraficoLinhaWidget(
            dados=dados,
            titulo="Vendas dos Últimos 30 Dias",
            cor_linha=self.cores[0]
        )
    
    def criar_grafico_atracoes(self):
        """Cria gráfico de pizza das atrações"""
        dados = self.obter_dados_atracoes()
        return GraficoPizzaWidget(
            dados=dados,
            titulo="Status das Atrações"
        )
    
    def criar_grafico_ingressos(self):
        """Cria gráfico de barras dos ingressos"""
        dados = self.obter_dados_ingressos()
        return GraficoBarrasWidget(
            dados=dados,
            titulo="Ingressos Mais Vendidos"
        )
    
    def criar_cards_graficos(self):
        """Cria todos os cards com gráficos"""
        cards = []
        
        # Card de vendas
        grafico_vendas = self.criar_grafico_vendas()
        card_vendas = CardGraficoNativo(
            "📈 Vendas dos Últimos 30 Dias",
            grafico_vendas,
            size_hint_y=None,
            height=dp(350)
        )
        cards.append(card_vendas)
        
        # Card de atrações
        grafico_atracoes = self.criar_grafico_atracoes()
        card_atracoes = CardGraficoNativo(
            "🎢 Status das Atrações",
            grafico_atracoes,
            size_hint_y=None,
            height=dp(350)
        )
        cards.append(card_atracoes)
        
        # Card de ingressos
        grafico_ingressos = self.criar_grafico_ingressos()
        card_ingressos = CardGraficoNativo(
            "🎫 Ingressos Mais Vendidos",
            grafico_ingressos,
            size_hint_y=None,
            height=dp(350)
        )
        cards.append(card_ingressos)
        
        return cards


def obter_graficos_nativos():
    """Função utilitária para obter gráficos nativos"""
    try:
        manager = GraficosNativosManager()
        return manager.criar_cards_graficos()
    except Exception as e:
        print(f"❌ Erro ao criar gráficos nativos: {e}")
        return []


if __name__ == "__main__":
    print("🧪 Testando gráficos nativos do Kivy...")
    
    manager = GraficosNativosManager()
    cards = manager.criar_cards_graficos()
    
    print(f"✅ {len(cards)} gráficos criados com sucesso!")