#!/usr/bin/env python3
"""
Gráficos Otimizados para Mobile - Painel Administrativo Infinity Park
Gráficos especialmente otimizados para dispositivos móveis
"""

import math
import random
import sqlite3
import datetime
from kivy.uix.widget import Widget
from kivy.graphics import Color, Line, Ellipse, Rectangle, PushMatrix, PopMatrix
from kivymd.uix.card import MDCard
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.gridlayout import MDGridLayout
from kivymd.uix.label import MDLabel
from kivy.metrics import dp
from kivy.animation import Animation
from kivy.clock import Clock
from kivymd.uix.button import MDIconButton


class GraficoMiniWidget(Widget):
    """Widget de gráfico compacto para mobile"""
    
    def __init__(self, dados, tipo="linha", titulo="", cor=[0.13, 0.45, 0.85, 1], **kwargs):
        super().__init__(**kwargs)
        self.dados = dados
        self.tipo = tipo
        self.titulo = titulo
        self.cor = cor
        self.bind(size=self.desenhar, pos=self.desenhar)
        Clock.schedule_once(lambda dt: self.desenhar(), 0.1)
    
    def desenhar(self, *args):
        """Desenha o gráfico baseado no tipo"""
        self.canvas.clear()
        
        if self.tipo == "linha":
            self.desenhar_linha()
        elif self.tipo == "pizza":
            self.desenhar_pizza()
        elif self.tipo == "barras":
            self.desenhar_barras()
        elif self.tipo == "progresso":
            self.desenhar_progresso()
    
    def desenhar_linha(self):
        """Desenha gráfico de linha compacto"""
        if not self.dados or len(self.dados) < 2:
            return
        
        margin = dp(5)
        width = self.width - 2 * margin
        height = self.height - 2 * margin
        
        if width <= 0 or height <= 0:
            return
        
        valores = [d[1] for d in self.dados]
        min_val = min(valores)
        max_val = max(valores)
        
        if max_val == min_val:
            max_val = min_val + 1
        
        pontos = []
        for i, (_, valor) in enumerate(self.dados):
            x = self.x + margin + (i / (len(self.dados) - 1)) * width
            y = self.y + margin + ((valor - min_val) / (max_val - min_val)) * height
            pontos.extend([x, y])
        
        with self.canvas:
            # Área preenchida
            Color(self.cor[0], self.cor[1], self.cor[2], 0.3)
            if len(pontos) >= 4:
                area_pontos = [self.x + margin, self.y + margin]
                area_pontos.extend(pontos)
                area_pontos.extend([self.x + margin + width, self.y + margin])
                
                # Desenhar área (simplificado)
                for i in range(0, len(area_pontos) - 2, 2):
                    Line(points=[area_pontos[i], area_pontos[i+1], area_pontos[i+2], area_pontos[i+3]], width=1)
            
            # Linha principal
            Color(self.cor[0], self.cor[1], self.cor[2], 1)
            Line(points=pontos, width=2)
            
            # Pontos
            for i in range(0, len(pontos), 2):
                Ellipse(pos=(pontos[i] - dp(2), pontos[i+1] - dp(2)), size=(dp(4), dp(4)))
    
    def desenhar_pizza(self):
        """Desenha gráfico de pizza compacto"""
        if not self.dados:
            return
        
        center_x = self.x + self.width / 2
        center_y = self.y + self.height / 2
        raio = min(self.width, self.height) / 3
        
        total = sum(d[1] for d in self.dados)
        if total == 0:
            return
        
        angulo_atual = 0
        
        with self.canvas:
            for i, (label, valor, cor) in enumerate(self.dados):
                angulo_fatia = (valor / total) * 360
                
                Color(cor[0], cor[1], cor[2], 0.8)
                
                # Desenhar fatia simplificada
                num_segmentos = max(3, int(angulo_fatia / 10))
                pontos = [center_x, center_y]
                
                for j in range(num_segmentos + 1):
                    angulo = math.radians(angulo_atual + (j / num_segmentos) * angulo_fatia - 90)
                    x = center_x + raio * math.cos(angulo)
                    y = center_y + raio * math.sin(angulo)
                    pontos.extend([x, y])
                
                if len(pontos) >= 6:
                    Line(points=pontos, width=2)
                
                angulo_atual += angulo_fatia
    
    def desenhar_barras(self):
        """Desenha gráfico de barras compacto"""
        if not self.dados:
            return
        
        margin = dp(3)
        width = self.width - 2 * margin
        height = self.height - 2 * margin
        
        max_val = max(d[1] for d in self.dados)
        if max_val == 0:
            max_val = 1
        
        bar_width = width / len(self.dados) * 0.7
        bar_spacing = width / len(self.dados)
        
        with self.canvas:
            for i, (label, valor, cor) in enumerate(self.dados):
                bar_height = (valor / max_val) * height
                bar_x = self.x + margin + i * bar_spacing + (bar_spacing - bar_width) / 2
                bar_y = self.y + margin
                
                Color(cor[0], cor[1], cor[2], 0.8)
                Rectangle(pos=(bar_x, bar_y), size=(bar_width, bar_height))
    
    def desenhar_progresso(self):
        """Desenha barra de progresso circular"""
        if not self.dados:
            return
        
        center_x = self.x + self.width / 2
        center_y = self.y + self.height / 2
        raio = min(self.width, self.height) / 3
        
        # Assumir que dados[0] é (label, percentual)
        percentual = self.dados[0][1] if self.dados else 0
        angulo = (percentual / 100) * 360
        
        with self.canvas:
            # Círculo de fundo
            Color(0.9, 0.9, 0.9, 1)
            Line(circle=(center_x, center_y, raio), width=dp(6))
            
            # Arco de progresso
            Color(self.cor[0], self.cor[1], self.cor[2], 1)
            Line(circle=(center_x, center_y, raio, 0, angulo), width=dp(6))


class CardEstatisticaMobile(MDCard):
    """Card de estatística otimizado para mobile"""
    
    def __init__(self, titulo, valor, icone, cor=[0.13, 0.45, 0.85, 1], 
                 variacao=None, grafico_dados=None, **kwargs):
        super().__init__(**kwargs)
        self.elevation = 2
        self.radius = [12, 12, 12, 12]
        self.md_bg_color = [1, 1, 1, 1]
        self.size_hint_y = None
        self.height = dp(120)
        
        # Layout principal
        layout = MDBoxLayout(
            orientation="horizontal",
            padding=[dp(12), dp(10), dp(12), dp(10)],
            spacing=dp(10)
        )
        
        # Lado esquerdo - informações
        info_layout = MDBoxLayout(
            orientation="vertical",
            spacing=dp(2),
            size_hint_x=0.6
        )
        
        # Título
        titulo_label = MDLabel(
            text=titulo,
            font_size=dp(12),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(15)
        )
        info_layout.add_widget(titulo_label)
        
        # Valor principal
        valor_label = MDLabel(
            text=str(valor),
            font_size=dp(24),
            bold=True,
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(30)
        )
        info_layout.add_widget(valor_label)
        
        # Variação (se fornecida)
        if variacao:
            cor_variacao = [0.2, 0.7, 0.3, 1] if variacao.startswith('+') else [1, 0.3, 0.3, 1]
            variacao_label = MDLabel(
                text=variacao,
                font_size=dp(11),
                theme_text_color="Custom",
                text_color=cor_variacao,
                size_hint_y=None,
                height=dp(15)
            )
            info_layout.add_widget(variacao_label)
        
        layout.add_widget(info_layout)
        
        # Lado direito - ícone e mini gráfico
        direita_layout = MDBoxLayout(
            orientation="vertical",
            spacing=dp(5),
            size_hint_x=0.4
        )
        
        # Ícone
        from kivymd.uix.label import MDIcon
        icone_widget = MDIcon(
            icon=icone,
            font_size=dp(28),
            theme_text_color="Custom",
            text_color=cor,
            size_hint_y=None,
            height=dp(35),
            halign="center"
        )
        direita_layout.add_widget(icone_widget)
        
        # Mini gráfico (se dados fornecidos)
        if grafico_dados:
            mini_grafico = GraficoMiniWidget(
                dados=grafico_dados,
                tipo="linha",
                cor=cor,
                size_hint_y=None,
                height=dp(40)
            )
            direita_layout.add_widget(mini_grafico)
        
        layout.add_widget(direita_layout)
        self.add_widget(layout)


class CardGraficoMobile(MDCard):
    """Card de gráfico completo para mobile"""
    
    def __init__(self, titulo, dados, tipo_grafico="linha", **kwargs):
        super().__init__(**kwargs)
        self.elevation = 3
        self.radius = [15, 15, 15, 15]
        self.md_bg_color = [1, 1, 1, 1]
        self.size_hint_y = None
        self.height = dp(250)
        
        # Layout principal
        layout = MDBoxLayout(
            orientation="vertical",
            padding=[dp(15), dp(12), dp(15), dp(12)],
            spacing=dp(8)
        )
        
        # Header com título e botão de expandir
        header_layout = MDBoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(30)
        )
        
        titulo_label = MDLabel(
            text=titulo,
            font_size=dp(16),
            bold=True,
            theme_text_color="Primary"
        )
        header_layout.add_widget(titulo_label)
        
        # Botão de expandir
        btn_expandir = MDIconButton(
            icon="fullscreen",
            theme_text_color="Custom",
            text_color=[0.5, 0.5, 0.5, 1],
            size_hint_x=None,
            width=dp(30),
            on_release=lambda x: self.expandir_grafico()
        )
        header_layout.add_widget(btn_expandir)
        
        layout.add_widget(header_layout)
        
        # Gráfico principal
        grafico = GraficoMiniWidget(
            dados=dados,
            tipo=tipo_grafico,
            cor=[0.13, 0.45, 0.85, 1]
        )
        layout.add_widget(grafico)
        
        # Legenda (para gráficos de pizza)
        if tipo_grafico == "pizza" and dados:
            legenda_layout = MDBoxLayout(
                orientation="horizontal",
                spacing=dp(8),
                size_hint_y=None,
                height=dp(25)
            )
            
            for label, valor, cor in dados[:3]:  # Mostrar apenas 3 itens na legenda
                # Indicador de cor
                indicador = MDCard(
                    size_hint_x=None,
                    width=dp(12),
                    md_bg_color=cor,
                    radius=[6, 6, 6, 6]
                )
                legenda_layout.add_widget(indicador)
                
                # Label
                label_widget = MDLabel(
                    text=label,
                    font_size=dp(10),
                    theme_text_color="Secondary",
                    size_hint_x=None,
                    width=dp(60)
                )
                legenda_layout.add_widget(label_widget)
            
            layout.add_widget(legenda_layout)
        
        self.add_widget(layout)
    
    def expandir_grafico(self):
        """Expande o gráfico em tela cheia (placeholder)"""
        print("🔍 Expandir gráfico - funcionalidade futura")


class GraficosMobileManager:
    """Gerenciador de gráficos otimizados para mobile"""
    
    def __init__(self):
        self.cores = [
            [0.13, 0.45, 0.85, 1],  # Azul
            [0.2, 0.7, 0.3, 1],     # Verde
            [1, 0.6, 0.2, 1],       # Laranja
            [1, 0.3, 0.3, 1],       # Vermelho
            [0.6, 0.2, 0.8, 1]      # Roxo
        ]
    
    def obter_dados_simulados(self):
        """Obtém dados simulados para os gráficos"""
        # Dados de vendas (últimos 7 dias)
        vendas_dados = []
        for i in range(7):
            data = datetime.date.today() - datetime.timedelta(days=6-i)
            vendas = random.randint(15, 45)
            vendas_dados.append((data.strftime('%d/%m'), vendas))
        
        # Dados de atrações
        atracoes_dados = [
            ("Ativas", 6, [0.2, 0.7, 0.3, 1]),
            ("Manutenção", 1, [1, 0.6, 0.2, 1]),
            ("Fechadas", 1, [1, 0.3, 0.3, 1])
        ]
        
        # Dados de ingressos
        ingressos_dados = [
            ("Diário", 35, [0.13, 0.45, 0.85, 1]),
            ("VIP", 20, [0.2, 0.7, 0.3, 1]),
            ("Semanal", 12, [1, 0.6, 0.2, 1])
        ]
        
        return vendas_dados, atracoes_dados, ingressos_dados
    
    def criar_cards_estatisticas_mobile(self):
        """Cria cards de estatísticas otimizados para mobile"""
        cards = []
        
        # Dados simulados para mini gráficos
        mini_dados_vendas = [(i, random.randint(10, 30)) for i in range(7)]
        mini_dados_visitantes = [(i, random.randint(50, 100)) for i in range(7)]
        
        # Card de visitantes
        card_visitantes = CardEstatisticaMobile(
            titulo="Visitantes Hoje",
            valor="1,234",
            icone="account-group",
            cor=[0.13, 0.45, 0.85, 1],
            variacao="+12%",
            grafico_dados=mini_dados_visitantes
        )
        cards.append(card_visitantes)
        
        # Card de vendas
        card_vendas = CardEstatisticaMobile(
            titulo="Vendas do Dia",
            valor="89",
            icone="cart",
            cor=[0.2, 0.7, 0.3, 1],
            variacao="+8%",
            grafico_dados=mini_dados_vendas
        )
        cards.append(card_vendas)
        
        # Card de receita
        card_receita = CardEstatisticaMobile(
            titulo="Receita",
            valor="R$ 15,6k",
            icone="currency-usd",
            cor=[0.8, 0.4, 0.8, 1],
            variacao="+5%"
        )
        cards.append(card_receita)
        
        # Card de ocupação
        card_ocupacao = CardEstatisticaMobile(
            titulo="Ocupação",
            valor="72%",
            icone="chart-pie",
            cor=[1, 0.6, 0.2, 1],
            variacao="+3%"
        )
        cards.append(card_ocupacao)
        
        return cards
    
    def criar_cards_graficos_mobile(self):
        """Cria cards de gráficos completos para mobile"""
        vendas_dados, atracoes_dados, ingressos_dados = self.obter_dados_simulados()
        cards = []
        
        # Gráfico de vendas
        card_vendas = CardGraficoMobile(
            titulo="📈 Vendas da Semana",
            dados=vendas_dados,
            tipo_grafico="linha"
        )
        cards.append(card_vendas)
        
        # Gráfico de atrações
        card_atracoes = CardGraficoMobile(
            titulo="🎢 Status das Atrações",
            dados=atracoes_dados,
            tipo_grafico="pizza"
        )
        cards.append(card_atracoes)
        
        # Gráfico de ingressos
        card_ingressos = CardGraficoMobile(
            titulo="🎫 Ingressos Populares",
            dados=ingressos_dados,
            tipo_grafico="barras"
        )
        cards.append(card_ingressos)
        
        return cards
    
    def criar_dashboard_mobile_completo(self):
        """Cria dashboard completo otimizado para mobile"""
        cards_estatisticas = self.criar_cards_estatisticas_mobile()
        cards_graficos = self.criar_cards_graficos_mobile()
        
        return cards_estatisticas + cards_graficos


def obter_graficos_mobile():
    """Função utilitária para obter gráficos mobile"""
    try:
        manager = GraficosMobileManager()
        return manager.criar_dashboard_mobile_completo()
    except Exception as e:
        print(f"❌ Erro ao criar gráficos mobile: {e}")
        return []


if __name__ == "__main__":
    print("📱 Testando gráficos mobile...")
    
    manager = GraficosMobileManager()
    cards = manager.criar_dashboard_mobile_completo()
    
    print(f"✅ {len(cards)} cards mobile criados com sucesso!")