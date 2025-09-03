#!/usr/bin/env python3
"""
Telas Extras do Painel Administrativo - Infinity Park
Telas complementares para gerenciamento completo
"""

import sqlite3
import datetime
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDIconButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.dialog import MDDialog
from kivy.metrics import dp


class GerenciarIngressosScreen(MDScreen):
    """Tela para gerenciar ingressos"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.ingressos = []
    
    def on_enter(self, *args):
        """Carrega os ingressos quando a tela é exibida"""
        from kivy.clock import Clock
        Clock.schedule_once(lambda dt: self.carregar_ingressos(), 0.1)
    
    def carregar_ingressos(self):
        """Carrega todos os ingressos"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT id, nome, descricao, valor, tipo, beneficios, ativo
                FROM ingressos
                ORDER BY valor ASC
            """)
            
            self.ingressos = []
            for row in cursor.fetchall():
                ingresso = {
                    'id': row[0],
                    'nome': row[1],
                    'descricao': row[2],
                    'valor': row[3],
                    'tipo': row[4],
                    'beneficios': row[5],
                    'ativo': row[6]
                }
                self.ingressos.append(ingresso)
            
            conn.close()
            self.atualizar_lista_ingressos()
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao carregar ingressos: {e}")
    
    def atualizar_lista_ingressos(self):
        """Atualiza a lista de ingressos na interface"""
        container = self.ids.container_ingressos
        container.clear_widgets()
        
        for ingresso in self.ingressos:
            card = self.criar_card_ingresso(ingresso)
            container.add_widget(card)
    
    def criar_card_ingresso(self, ingresso):
        """Cria um card para um ingresso"""
        card = MDCard(
            size_hint_y=None,
            height=dp(140),
            elevation=2,
            radius=[10, 10, 10, 10],
            md_bg_color=[1, 1, 1, 1]
        )
        
        layout = MDBoxLayout(
            orientation="horizontal",
            padding=[dp(15), dp(10), dp(15), dp(10)],
            spacing=dp(15)
        )
        
        # Informações principais
        info_layout = MDBoxLayout(
            orientation="vertical",
            spacing=dp(5)
        )
        
        # Nome
        nome = MDLabel(
            text=ingresso['nome'],
            font_size=dp(16),
            bold=True,
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(25)
        )
        info_layout.add_widget(nome)
        
        # Valor
        valor = MDLabel(
            text=f"R$ {ingresso['valor']:.2f}",
            font_size=dp(18),
            bold=True,
            theme_text_color="Custom",
            text_color=[0.2, 0.7, 0.3, 1],
            size_hint_y=None,
            height=dp(25)
        )
        info_layout.add_widget(valor)
        
        # Tipo
        tipo = MDLabel(
            text=f"Tipo: {ingresso['tipo'].title()}",
            font_size=dp(12),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(18)
        )
        info_layout.add_widget(tipo)
        
        # Status
        status_text = "Ativo" if ingresso['ativo'] else "Inativo"
        status_color = [0.2, 0.7, 0.3, 1] if ingresso['ativo'] else [1, 0.3, 0.3, 1]
        
        status = MDLabel(
            text=f"Status: {status_text}",
            font_size=dp(12),
            theme_text_color="Custom",
            text_color=status_color,
            size_hint_y=None,
            height=dp(18)
        )
        info_layout.add_widget(status)
        
        layout.add_widget(info_layout)
        
        # Botões de ação
        acoes_layout = MDBoxLayout(
            orientation="vertical",
            spacing=dp(5),
            size_hint_x=None,
            width=dp(100)
        )
        
        btn_editar = MDRaisedButton(
            text="Editar",
            md_bg_color=[0.13, 0.45, 0.85, 1],
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1],
            size_hint_y=None,
            height=dp(35),
            on_release=lambda x, i=ingresso: self.editar_ingresso(i)
        )
        acoes_layout.add_widget(btn_editar)
        
        btn_toggle = MDRaisedButton(
            text="Ativar" if not ingresso['ativo'] else "Desativar",
            md_bg_color=[0.2, 0.7, 0.3, 1] if not ingresso['ativo'] else [1, 0.3, 0.3, 1],
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1],
            size_hint_y=None,
            height=dp(35),
            on_release=lambda x, i=ingresso: self.toggle_ingresso(i)
        )
        acoes_layout.add_widget(btn_toggle)
        
        layout.add_widget(acoes_layout)
        card.add_widget(layout)
        
        return card
    
    def editar_ingresso(self, ingresso):
        """Abre dialog para editar ingresso"""
        print(f"Editando ingresso: {ingresso['nome']}")
        # Implementar dialog de edição
    
    def toggle_ingresso(self, ingresso):
        """Ativa/desativa um ingresso"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            novo_status = not ingresso['ativo']
            cursor.execute("""
                UPDATE ingressos 
                SET ativo = ? 
                WHERE id = ?
            """, (novo_status, ingresso['id']))
            
            conn.commit()
            conn.close()
            
            # Recarregar lista
            self.carregar_ingressos()
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao alterar status do ingresso: {e}")
    
    def voltar_dashboard(self):
        """Volta para o dashboard"""
        self.manager.current = "dashboard_admin"


class GerenciarUsuariosScreen(MDScreen):
    """Tela para gerenciar usuários"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.usuarios = []
        self.stats_usuarios = {}
    
    def on_enter(self, *args):
        """Carrega os usuários quando a tela é exibida"""
        from kivy.clock import Clock
        Clock.schedule_once(lambda dt: self.carregar_dados(), 0.1)
    
    def carregar_dados(self):
        """Carrega dados dos usuários e estatísticas"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            # Carregar usuários
            cursor.execute("""
                SELECT id, nome, email, data_cadastro, tipo_usuario
                FROM usuarios
                ORDER BY data_cadastro DESC
                LIMIT 50
            """)
            
            self.usuarios = []
            for row in cursor.fetchall():
                usuario = {
                    'id': row[0],
                    'nome': row[1],
                    'email': row[2],
                    'data_cadastro': row[3],
                    'tipo_usuario': row[4]
                }
                self.usuarios.append(usuario)
            
            # Carregar estatísticas
            cursor.execute("SELECT COUNT(*) FROM usuarios")
            total_usuarios = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT COUNT(*) FROM usuarios 
                WHERE DATE(data_cadastro) = DATE('now')
            """)
            novos_hoje = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT COUNT(*) FROM usuarios 
                WHERE DATE(data_cadastro) >= DATE('now', '-7 days')
            """)
            novos_semana = cursor.fetchone()[0]
            
            self.stats_usuarios = {
                'total': total_usuarios,
                'novos_hoje': novos_hoje,
                'novos_semana': novos_semana
            }
            
            conn.close()
            self.atualizar_interface()
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao carregar usuários: {e}")
    
    def atualizar_interface(self):
        """Atualiza a interface com os dados carregados"""
        # Atualizar estatísticas
        self.ids.total_usuarios.text = str(self.stats_usuarios.get('total', 0))
        self.ids.novos_hoje.text = str(self.stats_usuarios.get('novos_hoje', 0))
        self.ids.novos_semana.text = str(self.stats_usuarios.get('novos_semana', 0))
        
        # Atualizar lista de usuários
        container = self.ids.container_usuarios
        container.clear_widgets()
        
        for usuario in self.usuarios:
            card = self.criar_card_usuario(usuario)
            container.add_widget(card)
    
    def criar_card_usuario(self, usuario):
        """Cria um card para um usuário"""
        card = MDCard(
            size_hint_y=None,
            height=dp(80),
            elevation=1,
            radius=[8, 8, 8, 8],
            md_bg_color=[1, 1, 1, 1]
        )
        
        layout = MDBoxLayout(
            orientation="horizontal",
            padding=[dp(15), dp(10), dp(15), dp(10)],
            spacing=dp(15)
        )
        
        # Avatar
        from kivymd.uix.label import MDIcon
        avatar = MDCard(
            size_hint_x=None,
            width=dp(50),
            md_bg_color=[0.13, 0.45, 0.85, 1],
            radius=[25, 25, 25, 25]
        )
        
        avatar_icon = MDIcon(
            icon="account",
            font_size=dp(30),
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1],
            pos_hint={"center_x": 0.5, "center_y": 0.5}
        )
        avatar.add_widget(avatar_icon)
        layout.add_widget(avatar)
        
        # Informações
        info_layout = MDBoxLayout(
            orientation="vertical",
            spacing=dp(2)
        )
        
        nome = MDLabel(
            text=usuario['nome'],
            font_size=dp(14),
            bold=True,
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(20)
        )
        info_layout.add_widget(nome)
        
        email = MDLabel(
            text=usuario['email'],
            font_size=dp(12),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(18)
        )
        info_layout.add_widget(email)
        
        # Data de cadastro
        try:
            data_obj = datetime.datetime.fromisoformat(usuario['data_cadastro'].replace('Z', '+00:00'))
            data_str = data_obj.strftime('%d/%m/%Y')
        except:
            data_str = 'Data inválida'
        
        data = MDLabel(
            text=f"Cadastro: {data_str}",
            font_size=dp(10),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(15)
        )
        info_layout.add_widget(data)
        
        layout.add_widget(info_layout)
        
        # Tipo de usuário
        tipo = MDLabel(
            text=usuario['tipo_usuario'].title(),
            font_size=dp(12),
            theme_text_color="Primary",
            size_hint_x=None,
            width=dp(80),
            halign="center"
        )
        layout.add_widget(tipo)
        
        card.add_widget(layout)
        return card
    
    def voltar_dashboard(self):
        """Volta para o dashboard"""
        self.manager.current = "dashboard_admin"


class ConfiguracoesScreen(MDScreen):
    """Tela de configurações do sistema"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.configuracoes = {}
    
    def on_enter(self, *args):
        """Carrega as configurações quando a tela é exibida"""
        from kivy.clock import Clock
        Clock.schedule_once(lambda dt: self.carregar_configuracoes(), 0.1)
    
    def carregar_configuracoes(self):
        """Carrega as configurações do sistema"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT chave, valor, descricao, categoria
                FROM configuracoes_sistema
                ORDER BY categoria, chave
            """)
            
            self.configuracoes = {}
            for row in cursor.fetchall():
                categoria = row[3]
                if categoria not in self.configuracoes:
                    self.configuracoes[categoria] = []
                
                config = {
                    'chave': row[0],
                    'valor': row[1],
                    'descricao': row[2],
                    'categoria': row[3]
                }
                self.configuracoes[categoria].append(config)
            
            conn.close()
            self.atualizar_interface()
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao carregar configurações: {e}")
    
    def atualizar_interface(self):
        """Atualiza a interface com as configurações"""
        container = self.ids.container_configuracoes
        container.clear_widgets()
        
        for categoria, configs in self.configuracoes.items():
            # Título da categoria
            titulo_card = MDCard(
                size_hint_y=None,
                height=dp(50),
                elevation=1,
                radius=[8, 8, 8, 8],
                md_bg_color=[0.13, 0.45, 0.85, 1]
            )
            
            titulo_label = MDLabel(
                text=categoria.title(),
                font_size=dp(16),
                bold=True,
                theme_text_color="Custom",
                text_color=[1, 1, 1, 1],
                halign="center"
            )
            titulo_card.add_widget(titulo_label)
            container.add_widget(titulo_card)
            
            # Configurações da categoria
            for config in configs:
                config_card = self.criar_card_configuracao(config)
                container.add_widget(config_card)
    
    def criar_card_configuracao(self, config):
        """Cria um card para uma configuração"""
        card = MDCard(
            size_hint_y=None,
            height=dp(80),
            elevation=1,
            radius=[8, 8, 8, 8],
            md_bg_color=[1, 1, 1, 1]
        )
        
        layout = MDBoxLayout(
            orientation="horizontal",
            padding=[dp(15), dp(10), dp(15), dp(10)],
            spacing=dp(15)
        )
        
        # Informações
        info_layout = MDBoxLayout(
            orientation="vertical",
            spacing=dp(2)
        )
        
        chave = MDLabel(
            text=config['chave'].replace('_', ' ').title(),
            font_size=dp(14),
            bold=True,
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(20)
        )
        info_layout.add_widget(chave)
        
        descricao = MDLabel(
            text=config['descricao'],
            font_size=dp(12),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(18)
        )
        info_layout.add_widget(descricao)
        
        valor_atual = MDLabel(
            text=f"Valor atual: {config['valor']}",
            font_size=dp(12),
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(18)
        )
        info_layout.add_widget(valor_atual)
        
        layout.add_widget(info_layout)
        
        # Botão editar
        btn_editar = MDRaisedButton(
            text="Editar",
            md_bg_color=[0.13, 0.45, 0.85, 1],
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1],
            size_hint_x=None,
            width=dp(80),
            size_hint_y=None,
            height=dp(35),
            on_release=lambda x, c=config: self.editar_configuracao(c)
        )
        layout.add_widget(btn_editar)
        
        card.add_widget(layout)
        return card
    
    def editar_configuracao(self, config):
        """Abre dialog para editar configuração"""
        print(f"Editando configuração: {config['chave']}")
        # Implementar dialog de edição
    
    def voltar_dashboard(self):
        """Volta para o dashboard"""
        self.manager.current = "dashboard_admin"


class RelatoriosScreen(MDScreen):
    """Tela de relatórios e analytics"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.dados_relatorio = {}
    
    def on_enter(self, *args):
        """Carrega os dados quando a tela é exibida"""
        from kivy.clock import Clock
        Clock.schedule_once(lambda dt: self.carregar_dados_relatorio(), 0.1)
    
    def carregar_dados_relatorio(self):
        """Carrega dados para os relatórios"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            # Vendas por período
            cursor.execute("""
                SELECT DATE(data_compra) as data, COUNT(*) as vendas, SUM(valor_total) as receita
                FROM transacoes
                WHERE data_compra >= DATE('now', '-30 days')
                GROUP BY DATE(data_compra)
                ORDER BY data DESC
                LIMIT 10
            """)
            
            vendas_periodo = []
            for row in cursor.fetchall():
                vendas_periodo.append({
                    'data': row[0],
                    'vendas': row[1],
                    'receita': row[2]
                })
            
            # Ingressos mais vendidos
            cursor.execute("""
                SELECT i.nome, COUNT(*) as quantidade, SUM(t.valor_total) as receita_total
                FROM transacoes t
                JOIN ingressos i ON t.ingresso_id = i.id
                GROUP BY i.id, i.nome
                ORDER BY quantidade DESC
                LIMIT 5
            """)
            
            ingressos_populares = []
            for row in cursor.fetchall():
                ingressos_populares.append({
                    'nome': row[0],
                    'quantidade': row[1],
                    'receita': row[2]
                })
            
            self.dados_relatorio = {
                'vendas_periodo': vendas_periodo,
                'ingressos_populares': ingressos_populares
            }
            
            conn.close()
            self.atualizar_relatorios()
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao carregar dados do relatório: {e}")
    
    def atualizar_relatorios(self):
        """Atualiza os relatórios na interface"""
        # Implementar visualização dos dados
        print("📊 Dados do relatório carregados:", self.dados_relatorio)
    
    def voltar_dashboard(self):
        """Volta para o dashboard"""
        self.manager.current = "dashboard_admin"