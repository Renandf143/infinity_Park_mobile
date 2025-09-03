#!/usr/bin/env python3
"""
Painel Administrativo - Infinity Park
Conectado ao banco infinity.db real
"""

import sqlite3
import hashlib
from datetime import datetime
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.properties import StringProperty, NumericProperty
from kivy.clock import Clock
from kivymd.app import MDApp
from kivymd.uix.list import TwoLineListItem, ThreeLineListItem
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDIconButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.snackbar import Snackbar
from kivymd.uix.card import MDCard
from kivy.metrics import dp

KV = """
#:import hex kivy.utils.get_color_from_hex

ScreenManager:
    LoginScreen:
    DashboardScreen:
    ManageScreen:
        name: "manage"
    AddEditScreen:
        name: "add_edit"

<LoginScreen>:
    name: "login"
    MDFloatLayout:
        md_bg_color: hex("#f8fafc")
        
        MDCard:
            size_hint: None, None
            size: dp(350), dp(400)
            pos_hint: {"center_x": .5, "center_y": .5}
            elevation: 8
            radius: [20, 20, 20, 20]
            md_bg_color: [1, 1, 1, 1]
            
            MDBoxLayout:
                orientation: "vertical"
                padding: dp(30)
                spacing: dp(20)
                
                MDLabel:
                    text: "🎢 INFINITY PARK"
                    font_style: "H5"
                    theme_text_color: "Custom"
                    text_color: hex("#2563eb")
                    halign: "center"
                    bold: True
                    size_hint_y: None
                    height: dp(40)
                
                MDLabel:
                    text: "Painel Administrativo"
                    font_style: "Subtitle1"
                    theme_text_color: "Custom"
                    text_color: hex("#64748b")
                    halign: "center"
                    size_hint_y: None
                    height: dp(30)
                
                MDTextField:
                    id: username
                    hint_text: "Usuário"
                    icon_left: "account"
                    mode: "rectangle"
                    size_hint_y: None
                    height: dp(56)
                
                MDTextField:
                    id: password
                    hint_text: "Senha"
                    icon_left: "lock"
                    password: True
                    mode: "rectangle"
                    size_hint_y: None
                    height: dp(56)
                
                MDRaisedButton:
                    text: "ENTRAR"
                    md_bg_color: hex("#2563eb")
                    size_hint_y: None
                    height: dp(48)
                    radius: [12, 12, 12, 12]
                    on_release: app.login(username.text, password.text)
                
                MDLabel:
                    id: status_label
                    text: ""
                    theme_text_color: "Error"
                    halign: "center"
                    size_hint_y: None
                    height: dp(20)

<DashboardScreen>:
    name: "dashboard"
    MDBoxLayout:
        orientation: "vertical"
        
        MDTopAppBar:
            title: "🎢 Infinity Park - Dashboard"
            md_bg_color: hex("#2563eb")
            elevation: 4
            right_action_items: [["refresh", lambda x: app.refresh_data()], ["logout", lambda x: app.logout()]]
        
        MDScrollView:
            MDBoxLayout:
                orientation: "vertical"
                padding: dp(16)
                spacing: dp(16)
                size_hint_y: None
                height: self.minimum_height
                
                # Status da conexão
                MDCard:
                    size_hint_y: None
                    height: dp(60)
                    elevation: 2
                    radius: [12, 12, 12, 12]
                    md_bg_color: hex("#f0fdf4")
                    
                    MDBoxLayout:
                        orientation: "horizontal"
                        padding: dp(16)
                        spacing: dp(12)
                        
                        MDLabel:
                            text: "🟢"
                            size_hint_x: None
                            width: dp(30)
                            font_size: dp(20)
                        
                        MDBoxLayout:
                            orientation: "vertical"
                            
                            MDLabel:
                                text: "Banco Infinity.db Conectado"
                                font_style: "Subtitle2"
                                theme_text_color: "Custom"
                                text_color: hex("#166534")
                                size_hint_y: None
                                height: dp(20)
                            
                            MDLabel:
                                id: last_sync
                                text: "Dados em tempo real"
                                font_style: "Caption"
                                theme_text_color: "Custom"
                                text_color: hex("#16a34a")
                                size_hint_y: None
                                height: dp(16)
                
                # Métricas principais
                MDGridLayout:
                    cols: 2
                    spacing: dp(12)
                    size_hint_y: None
                    height: dp(200)
                    
                    MDCard:
                        elevation: 3
                        radius: [12, 12, 12, 12]
                        md_bg_color: hex("#eff6ff")
                        ripple_behavior: True
                        on_release: app.open_module("usuarios")
                        
                        MDBoxLayout:
                            orientation: "vertical"
                            padding: dp(16)
                            spacing: dp(8)
                            
                            MDLabel:
                                text: "👥 Usuários"
                                font_style: "Subtitle1"
                                theme_text_color: "Custom"
                                text_color: hex("#1e40af")
                                size_hint_y: None
                                height: dp(24)
                            
                            MDLabel:
                                id: users_count
                                text: "0"
                                font_style: "H4"
                                theme_text_color: "Custom"
                                text_color: hex("#2563eb")
                                halign: "center"
                                bold: True
                    
                    MDCard:
                        elevation: 3
                        radius: [12, 12, 12, 12]
                        md_bg_color: hex("#fef3c7")
                        ripple_behavior: True
                        on_release: app.open_module("atracoes")
                        
                        MDBoxLayout:
                            orientation: "vertical"
                            padding: dp(16)
                            spacing: dp(8)
                            
                            MDLabel:
                                text: "🎢 Atrações"
                                font_style: "Subtitle1"
                                theme_text_color: "Custom"
                                text_color: hex("#d97706")
                                size_hint_y: None
                                height: dp(24)
                            
                            MDLabel:
                                id: atracoes_count
                                text: "0"
                                font_style: "H4"
                                theme_text_color: "Custom"
                                text_color: hex("#f59e0b")
                                halign: "center"
                                bold: True
                    
                    MDCard:
                        elevation: 3
                        radius: [12, 12, 12, 12]
                        md_bg_color: hex("#f3e8ff")
                        ripple_behavior: True
                        on_release: app.open_module("eventos")
                        
                        MDBoxLayout:
                            orientation: "vertical"
                            padding: dp(16)
                            spacing: dp(8)
                            
                            MDLabel:
                                text: "🎭 Eventos"
                                font_style: "Subtitle1"
                                theme_text_color: "Custom"
                                text_color: hex("#7c3aed")
                                size_hint_y: None
                                height: dp(24)
                            
                            MDLabel:
                                id: eventos_count
                                text: "0"
                                font_style: "H4"
                                theme_text_color: "Custom"
                                text_color: hex("#8b5cf6")
                                halign: "center"
                                bold: True
                    
                    MDCard:
                        elevation: 3
                        radius: [12, 12, 12, 12]
                        md_bg_color: hex("#ecfdf5")
                        ripple_behavior: True
                        on_release: app.open_module("hoteis")
                        
                        MDBoxLayout:
                            orientation: "vertical"
                            padding: dp(16)
                            spacing: dp(8)
                            
                            MDLabel:
                                text: "🏨 Hotéis"
                                font_style: "Subtitle1"
                                theme_text_color: "Custom"
                                text_color: hex("#059669")
                                size_hint_y: None
                                height: dp(24)
                            
                            MDLabel:
                                id: hoteis_count
                                text: "0"
                                font_style: "H4"
                                theme_text_color: "Custom"
                                text_color: hex("#10b981")
                                halign: "center"
                                bold: True
                
                # Segunda linha de cards
                MDGridLayout:
                    cols: 2
                    spacing: dp(12)
                    size_hint_y: None
                    height: dp(120)
                    
                    MDCard:
                        elevation: 3
                        radius: [12, 12, 12, 12]
                        md_bg_color: hex("#fef2f2")
                        ripple_behavior: True
                        on_release: app.open_module("ingressos")
                        
                        MDBoxLayout:
                            orientation: "vertical"
                            padding: dp(16)
                            spacing: dp(8)
                            
                            MDLabel:
                                text: "🎫 Ingressos"
                                font_style: "Subtitle1"
                                theme_text_color: "Custom"
                                text_color: hex("#dc2626")
                                size_hint_y: None
                                height: dp(24)
                            
                            MDLabel:
                                id: ingressos_count
                                text: "0"
                                font_style: "H4"
                                theme_text_color: "Custom"
                                text_color: hex("#ef4444")
                                halign: "center"
                                bold: True
                    
                    MDCard:
                        elevation: 3
                        radius: [12, 12, 12, 12]
                        md_bg_color: hex("#f0f9ff")
                        ripple_behavior: True
                        on_release: app.open_module("restaurantes")
                        
                        MDBoxLayout:
                            orientation: "vertical"
                            padding: dp(16)
                            spacing: dp(8)
                            
                            MDLabel:
                                text: "🍽️ Restaurantes"
                                font_style: "Subtitle1"
                                theme_text_color: "Custom"
                                text_color: hex("#0369a1")
                                size_hint_y: None
                                height: dp(24)
                            
                            MDLabel:
                                id: restaurantes_count
                                text: "0"
                                font_style: "H4"
                                theme_text_color: "Custom"
                                text_color: hex("#0284c7")
                                halign: "center"
                                bold: True
                
                # Ações rápidas
                MDLabel:
                    text: "Ações Rápidas"
                    font_style: "H6"
                    theme_text_color: "Custom"
                    text_color: hex("#374151")
                    size_hint_y: None
                    height: dp(32)
                
                MDBoxLayout:
                    orientation: "horizontal"
                    spacing: dp(12)
                    size_hint_y: None
                    height: dp(48)
                    
                    MDRaisedButton:
                        text: "Nova Atração"
                        md_bg_color: hex("#f59e0b")
                        radius: [8, 8, 8, 8]
                        size_hint_x: 0.5
                        on_release: app.quick_add("atracoes")
                    
                    MDRaisedButton:
                        text: "Novo Evento"
                        md_bg_color: hex("#8b5cf6")
                        radius: [8, 8, 8, 8]
                        size_hint_x: 0.5
                        on_release: app.quick_add("eventos")
                
                MDBoxLayout:
                    orientation: "horizontal"
                    spacing: dp(12)
                    size_hint_y: None
                    height: dp(48)
                    
                    MDRaisedButton:
                        text: "Novo Ingresso"
                        md_bg_color: hex("#ef4444")
                        radius: [8, 8, 8, 8]
                        size_hint_x: 0.33
                        on_release: app.quick_add("ingressos")
                    
                    MDRaisedButton:
                        text: "Novo Hotel"
                        md_bg_color: hex("#10b981")
                        radius: [8, 8, 8, 8]
                        size_hint_x: 0.33
                        on_release: app.quick_add("hoteis")
                    
                    MDRaisedButton:
                        text: "Novo Restaurante"
                        md_bg_color: hex("#0284c7")
                        radius: [8, 8, 8, 8]
                        size_hint_x: 0.34
                        on_release: app.quick_add("restaurantes")

<ManageScreen>:
    module: ""
    
    MDBoxLayout:
        orientation: "vertical"
        
        MDTopAppBar:
            title: root.module.title() if root.module else "Gerenciar"
            md_bg_color: hex("#2563eb")
            left_action_items: [["arrow-left", lambda x: app.go_back()]]
            right_action_items: [["plus", lambda x: app.add_item()], ["refresh", lambda x: app.load_data()]]
        
        # Barra de busca
        MDCard:
            size_hint_y: None
            height: dp(64)
            elevation: 2
            radius: [0, 0, 0, 0]
            md_bg_color: hex("#f8fafc")
            
            MDBoxLayout:
                orientation: "horizontal"
                padding: dp(12)
                spacing: dp(8)
                
                MDTextField:
                    id: search_field
                    hint_text: "Buscar..."
                    icon_left: "magnify"
                    mode: "rectangle"
                    size_hint_x: 0.8
                    on_text: app.search_items(self.text)
                
                MDIconButton:
                    icon: "filter"
                    theme_icon_color: "Custom"
                    icon_color: hex("#2563eb")
                    on_release: app.show_filters()
        
        MDScrollView:
            MDList:
                id: items_list
        
        # FAB
        MDFloatingActionButton:
            icon: "plus"
            md_bg_color: hex("#2563eb")
            pos_hint: {"center_x": .9, "center_y": .1}
            on_release: app.add_item()

<AddEditScreen>:
    item_id: 0
    module: ""
    
    MDBoxLayout:
        orientation: "vertical"
        
        MDTopAppBar:
            title: "Adicionar" if root.item_id == 0 else "Editar"
            md_bg_color: hex("#2563eb")
            left_action_items: [["arrow-left", lambda x: app.go_back()]]
            right_action_items: [["check", lambda x: app.save_item()]]
        
        MDScrollView:
            MDBoxLayout:
                id: form_container
                orientation: "vertical"
                padding: dp(16)
                spacing: dp(16)
                size_hint_y: None
                height: self.minimum_height
        
        MDBoxLayout:
            orientation: "horizontal"
            spacing: dp(12)
            padding: dp(16)
            size_hint_y: None
            height: dp(64)
            
            MDRaisedButton:
                text: "CANCELAR"
                md_bg_color: hex("#6b7280")
                size_hint_x: 0.5
                on_release: app.go_back()
            
            MDRaisedButton:
                text: "SALVAR"
                md_bg_color: hex("#059669")
                size_hint_x: 0.5
                on_release: app.save_item()
"""

class InfinityDatabase:
    """Conexão com banco infinity.db existente"""
    
    def __init__(self):
        self.conn = sqlite3.connect("infinity.db")
        self.conn.row_factory = sqlite3.Row
        print("✅ Conectado ao banco infinity.db")
    
    def execute(self, query, params=None):
        """Executa query"""
        try:
            cursor = self.conn.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            self.conn.commit()
            return cursor.fetchall()
        except Exception as e:
            print(f"❌ Erro na query: {e}")
            return []
    
    def get_count(self, table):
        """Retorna contagem de registros"""
        try:
            result = self.execute(f"SELECT COUNT(*) as count FROM {table}")
            return result[0]['count'] if result else 0
        except:
            return 0

class LoginScreen(Screen):
    pass

class DashboardScreen(Screen):
    def on_enter(self):
        app = MDApp.get_running_app()
        app.update_metrics()

class ManageScreen(Screen):
    module = StringProperty("")
    
    def on_enter(self):
        app = MDApp.get_running_app()
        app.load_data()

class AddEditScreen(Screen):
    item_id = NumericProperty(0)
    module = StringProperty("")

class AdminPanelApp(MDApp):
    def build(self):
        self.theme_cls.theme_style = "Light"
        self.theme_cls.primary_palette = "Blue"
        
        # Conectar ao banco infinity.db real
        self.db = InfinityDatabase()
        self.current_module = ""
        self.current_items = []
        
        return Builder.load_string(KV)
    
    def login(self, username, password):
        """Login usando tabela admin_users ou administradores"""
        if not username or not password:
            self.show_message("Preencha todos os campos")
            return
        
        # Tentar login com admin_users primeiro
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        result = self.db.execute(
            "SELECT * FROM admin_users WHERE username=? AND password_hash=?",
            (username, password_hash)
        )
        
        # Se não encontrou, tentar com administradores
        if not result:
            result = self.db.execute(
                "SELECT * FROM administradores WHERE usuario=? AND senha=?",
                (username, password)
            )
        
        if result:
            self.root.current = "dashboard"
            self.update_metrics()
            self.show_message("Login realizado com sucesso!")
        else:
            self.show_message("Usuário ou senha inválidos")
    
    def logout(self):
        """Faz logout"""
        self.root.current = "login"
        login_screen = self.root.get_screen("login")
        login_screen.ids.username.text = ""
        login_screen.ids.password.text = ""
        login_screen.ids.status_label.text = ""
    
    def update_metrics(self):
        """Atualiza métricas do dashboard com dados reais"""
        dashboard = self.root.get_screen("dashboard")
        
        # Contadores reais do banco infinity.db
        dashboard.ids.users_count.text = str(self.db.get_count("usuarios"))
        dashboard.ids.atracoes_count.text = str(self.db.get_count("atracoes"))
        dashboard.ids.eventos_count.text = str(self.db.get_count("shows_eventos"))
        dashboard.ids.hoteis_count.text = str(self.db.get_count("hoteis"))
        dashboard.ids.ingressos_count.text = str(self.db.get_count("tipos_ingressos"))
        dashboard.ids.restaurantes_count.text = str(self.db.get_count("locais_parque"))
        
        # Timestamp atual
        now = datetime.now().strftime("%H:%M")
        dashboard.ids.last_sync.text = f"Atualizado às {now}"
    
    def refresh_data(self):
        """Atualiza dados em tempo real"""
        self.update_metrics()
        if self.current_module:
            self.load_data()
        self.show_message("Dados atualizados!")
    
    def open_module(self, module):
        """Abre módulo de gerenciamento"""
        self.current_module = module
        manage_screen = self.root.get_screen("manage")
        manage_screen.module = module
        self.root.current = "manage"
    
    def load_data(self):
        """Carrega dados reais do banco"""
        if not self.current_module:
            return
        
        manage_screen = self.root.get_screen("manage")
        items_list = manage_screen.ids.items_list
        items_list.clear_widgets()
        
        try:
            # Carregar dados baseado no módulo
            if self.current_module == "usuarios":
                items = self.db.execute("SELECT id, nome, email, telefone FROM usuarios ORDER BY nome")
            elif self.current_module == "atracoes":
                items = self.db.execute("SELECT id, nome, categoria, status, altura_minima FROM atracoes ORDER BY nome")
            elif self.current_module == "eventos":
                items = self.db.execute("SELECT id, nome, categoria, horario, local FROM shows_eventos ORDER BY nome")
            elif self.current_module == "hoteis":
                items = self.db.execute("SELECT id, nome, categoria, preco_medio, avaliacao FROM hoteis ORDER BY nome")
            elif self.current_module == "ingressos":
                items = self.db.execute("SELECT id, nome, tipo, valor, descricao FROM tipos_ingressos ORDER BY nome")
            elif self.current_module == "restaurantes":
                items = self.db.execute("SELECT id, nome, tipo, categoria, horario_funcionamento FROM locais_parque WHERE tipo='restaurante' ORDER BY nome")
            else:
                items = []
            
            self.current_items = items
            
            # Criar lista de itens
            for item in items:
                if self.current_module == "usuarios":
                    list_item = ThreeLineListItem(
                        text=item['nome'],
                        secondary_text=item['email'],
                        tertiary_text=f"Tel: {item['telefone'] or 'N/A'}"
                    )
                elif self.current_module == "atracoes":
                    list_item = ThreeLineListItem(
                        text=item['nome'],
                        secondary_text=f"Categoria: {item['categoria']}",
                        tertiary_text=f"Status: {item['status']} | Alt. mín: {item['altura_minima']}m"
                    )
                elif self.current_module == "eventos":
                    list_item = ThreeLineListItem(
                        text=item['nome'],
                        secondary_text=f"{item['categoria']} - {item['horario']}",
                        tertiary_text=f"Local: {item['local']}"
                    )
                elif self.current_module == "hoteis":
                    list_item = ThreeLineListItem(
                        text=item['nome'],
                        secondary_text=f"Categoria: {item['categoria']}",
                        tertiary_text=f"R$ {item['preco_medio']}/dia | ⭐ {item['avaliacao']}"
                    )
                elif self.current_module == "ingressos":
                    list_item = ThreeLineListItem(
                        text=item['nome'],
                        secondary_text=f"Tipo: {item['tipo']} | R$ {item['valor']}",
                        tertiary_text=item['descricao'] or "Sem descrição"
                    )
                elif self.current_module == "restaurantes":
                    list_item = ThreeLineListItem(
                        text=item['nome'],
                        secondary_text=f"{item['tipo']} - {item['categoria']}",
                        tertiary_text=f"Horário: {item['horario_funcionamento'] or 'N/A'}"
                    )
                
                # Botões de ação
                list_item.add_widget(
                    MDIconButton(
                        icon="pencil",
                        theme_icon_color="Custom",
                        icon_color=[0.2, 0.6, 1, 1],
                        pos_hint={"center_y": .5},
                        on_release=lambda x, item_id=item['id']: self.edit_item(item_id)
                    )
                )
                
                list_item.add_widget(
                    MDIconButton(
                        icon="delete",
                        theme_icon_color="Custom", 
                        icon_color=[1, 0.2, 0.2, 1],
                        pos_hint={"center_y": .5},
                        on_release=lambda x, item_id=item['id']: self.confirm_delete(item_id)
                    )
                )
                
                items_list.add_widget(list_item)
                
        except Exception as e:
            print(f"❌ Erro ao carregar dados: {e}")
            self.show_message("Erro ao carregar dados")
    
    def search_items(self, text):
        """Busca em tempo real"""
        if not text:
            self.load_data()
            return
        
        manage_screen = self.root.get_screen("manage")
        items_list = manage_screen.ids.items_list
        items_list.clear_widgets()
        
        # Filtrar itens
        for item in self.current_items:
            if 'nome' in item and text.lower() in item['nome'].lower():
                list_item = TwoLineListItem(
                    text=item['nome'],
                    secondary_text=item.get('email', item.get('categoria', ''))
                )
                items_list.add_widget(list_item)
    
    def add_item(self):
        """Adicionar novo item"""
        add_edit_screen = self.root.get_screen("add_edit")
        add_edit_screen.item_id = 0
        add_edit_screen.module = self.current_module
        self.setup_form(add_edit_screen)
        self.root.current = "add_edit"
    
    def edit_item(self, item_id):
        """Editar item existente"""
        add_edit_screen = self.root.get_screen("add_edit")
        add_edit_screen.item_id = item_id
        add_edit_screen.module = self.current_module
        self.setup_form(add_edit_screen, item_id)
        self.root.current = "add_edit"
    
    def setup_form(self, screen, item_id=0):
        """Configura formulário baseado no módulo"""
        container = screen.ids.form_container
        container.clear_widgets()
        
        if self.current_module == "usuarios":
            container.add_widget(MDTextField(id="nome", hint_text="Nome completo", mode="rectangle"))
            container.add_widget(MDTextField(id="email", hint_text="Email", mode="rectangle"))
            container.add_widget(MDTextField(id="telefone", hint_text="Telefone", mode="rectangle"))
        
        elif self.current_module == "atracoes":
            container.add_widget(MDTextField(id="nome", hint_text="Nome da atração", mode="rectangle"))
            container.add_widget(MDTextField(id="descricao", hint_text="Descrição", mode="rectangle", multiline=True))
            container.add_widget(MDTextField(id="categoria", hint_text="Categoria", mode="rectangle"))
            container.add_widget(MDTextField(id="altura_minima", hint_text="Altura mínima (m)", mode="rectangle"))
            container.add_widget(MDTextField(id="tempo_espera", hint_text="Tempo de espera (min)", mode="rectangle"))
        
        elif self.current_module == "eventos":
            container.add_widget(MDTextField(id="nome", hint_text="Nome do evento", mode="rectangle"))
            container.add_widget(MDTextField(id="categoria", hint_text="Categoria", mode="rectangle"))
            container.add_widget(MDTextField(id="horario", hint_text="Horário", mode="rectangle"))
            container.add_widget(MDTextField(id="local", hint_text="Local", mode="rectangle"))
            container.add_widget(MDTextField(id="descricao", hint_text="Descrição", mode="rectangle", multiline=True))
        
        elif self.current_module == "hoteis":
            container.add_widget(MDTextField(id="nome", hint_text="Nome do hotel", mode="rectangle"))
            container.add_widget(MDTextField(id="categoria", hint_text="Categoria (Luxo, Econômico, etc)", mode="rectangle"))
            container.add_widget(MDTextField(id="preco_medio", hint_text="Preço médio (R$)", mode="rectangle"))
            container.add_widget(MDTextField(id="descricao", hint_text="Descrição", mode="rectangle", multiline=True))
            container.add_widget(MDTextField(id="avaliacao", hint_text="Avaliação (1-5)", mode="rectangle"))
        
        elif self.current_module == "ingressos":
            container.add_widget(MDTextField(id="nome", hint_text="Nome do ingresso", mode="rectangle"))
            container.add_widget(MDTextField(id="tipo", hint_text="Tipo (Diário, VIP, Promocional)", mode="rectangle"))
            container.add_widget(MDTextField(id="valor", hint_text="Valor (R$)", mode="rectangle"))
            container.add_widget(MDTextField(id="descricao", hint_text="Descrição dos benefícios", mode="rectangle", multiline=True))
            container.add_widget(MDTextField(id="beneficios", hint_text="Benefícios inclusos", mode="rectangle", multiline=True))
        
        elif self.current_module == "restaurantes":
            container.add_widget(MDTextField(id="nome", hint_text="Nome do restaurante", mode="rectangle"))
            container.add_widget(MDTextField(id="tipo", hint_text="Tipo (restaurante, lanchonete, pizzaria)", mode="rectangle"))
            container.add_widget(MDTextField(id="categoria", hint_text="Categoria (Alimentação, Fast Food)", mode="rectangle"))
            container.add_widget(MDTextField(id="horario_funcionamento", hint_text="Horário (ex: 09:00 - 22:00)", mode="rectangle"))
            container.add_widget(MDTextField(id="telefone", hint_text="Telefone", mode="rectangle"))
            container.add_widget(MDTextField(id="email", hint_text="Email", mode="rectangle"))
            container.add_widget(MDTextField(id="capacidade", hint_text="Capacidade (pessoas)", mode="rectangle"))
            container.add_widget(MDTextField(id="descricao", hint_text="Descrição", mode="rectangle", multiline=True))
        
        # Carregar dados se editando
        if item_id > 0:
            self.load_item_data(screen, item_id)
    
    def load_item_data(self, screen, item_id):
        """Carrega dados do item para edição"""
        try:
            table_map = {
                "usuarios": "usuarios",
                "atracoes": "atracoes",
                "eventos": "shows_eventos",
                "hoteis": "hoteis",
                "ingressos": "tipos_ingressos",
                "restaurantes": "locais_parque"
            }
            
            table = table_map.get(self.current_module)
            if not table:
                return
            
            result = self.db.execute(f"SELECT * FROM {table} WHERE id=?", (item_id,))
            if not result:
                return
            
            item_data = result[0]
            
            # Preencher campos
            for widget in screen.ids.form_container.children:
                if hasattr(widget, 'id') and widget.id in item_data:
                    widget.text = str(item_data[widget.id] or "")
                    
        except Exception as e:
            print(f"❌ Erro ao carregar dados: {e}")
    
    def save_item(self):
        """Salva item no banco"""
        add_edit_screen = self.root.get_screen("add_edit")
        
        # Coletar dados do formulário
        form_data = {}
        for widget in add_edit_screen.ids.form_container.children:
            if hasattr(widget, 'id') and hasattr(widget, 'text'):
                form_data[widget.id] = widget.text
        
        if self.save_to_database(add_edit_screen.item_id, form_data):
            self.show_message("Item salvo com sucesso!")
            self.go_back()
        else:
            self.show_message("Erro ao salvar item")
    
    def save_to_database(self, item_id, data):
        """Salva no banco infinity.db"""
        try:
            if item_id == 0:  # Novo item
                if self.current_module == "usuarios":
                    self.db.execute(
                        "INSERT INTO usuarios (nome, email, telefone) VALUES (?, ?, ?)",
                        (data.get('nome'), data.get('email'), data.get('telefone'))
                    )
                elif self.current_module == "atracoes":
                    self.db.execute(
                        "INSERT INTO atracoes (nome, descricao, categoria, altura_minima, tempo_espera, status) VALUES (?, ?, ?, ?, ?, 'ativo')",
                        (data.get('nome'), data.get('descricao'), data.get('categoria'), 
                         data.get('altura_minima'), data.get('tempo_espera'))
                    )
                elif self.current_module == "eventos":
                    self.db.execute(
                        "INSERT INTO shows_eventos (nome, categoria, horario, local, descricao, ativo) VALUES (?, ?, ?, ?, ?, 1)",
                        (data.get('nome'), data.get('categoria'), data.get('horario'), 
                         data.get('local'), data.get('descricao'))
                    )
                elif self.current_module == "hoteis":
                    self.db.execute(
                        "INSERT INTO hoteis (nome, categoria, preco_medio, descricao, avaliacao) VALUES (?, ?, ?, ?, ?)",
                        (data.get('nome'), data.get('categoria'), data.get('preco_medio'), 
                         data.get('descricao'), data.get('avaliacao'))
                    )
                elif self.current_module == "ingressos":
                    self.db.execute(
                        "INSERT INTO tipos_ingressos (nome, tipo, valor, descricao, beneficios, ativo) VALUES (?, ?, ?, ?, ?, 1)",
                        (data.get('nome'), data.get('tipo'), data.get('valor'), 
                         data.get('descricao'), data.get('beneficios'))
                    )
                elif self.current_module == "restaurantes":
                    self.db.execute(
                        "INSERT INTO locais_parque (nome, tipo, categoria, horario_funcionamento, telefone, email, capacidade, descricao, ativo) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1)",
                        (data.get('nome'), data.get('tipo'), data.get('categoria'), 
                         data.get('horario_funcionamento'), data.get('telefone'), 
                         data.get('email'), data.get('capacidade'), data.get('descricao'))
                    )
            else:  # Editar item
                if self.current_module == "usuarios":
                    self.db.execute(
                        "UPDATE usuarios SET nome=?, email=?, telefone=? WHERE id=?",
                        (data.get('nome'), data.get('email'), data.get('telefone'), item_id)
                    )
                elif self.current_module == "atracoes":
                    self.db.execute(
                        "UPDATE atracoes SET nome=?, descricao=?, categoria=?, altura_minima=?, tempo_espera=? WHERE id=?",
                        (data.get('nome'), data.get('descricao'), data.get('categoria'), 
                         data.get('altura_minima'), data.get('tempo_espera'), item_id)
                    )
                elif self.current_module == "eventos":
                    self.db.execute(
                        "UPDATE shows_eventos SET nome=?, categoria=?, horario=?, local=?, descricao=? WHERE id=?",
                        (data.get('nome'), data.get('categoria'), data.get('horario'), 
                         data.get('local'), data.get('descricao'), item_id)
                    )
                elif self.current_module == "hoteis":
                    self.db.execute(
                        "UPDATE hoteis SET nome=?, categoria=?, preco_medio=?, descricao=?, avaliacao=? WHERE id=?",
                        (data.get('nome'), data.get('categoria'), data.get('preco_medio'), 
                         data.get('descricao'), data.get('avaliacao'), item_id)
                    )
                elif self.current_module == "ingressos":
                    self.db.execute(
                        "UPDATE tipos_ingressos SET nome=?, tipo=?, valor=?, descricao=?, beneficios=? WHERE id=?",
                        (data.get('nome'), data.get('tipo'), data.get('valor'), 
                         data.get('descricao'), data.get('beneficios'), item_id)
                    )
                elif self.current_module == "restaurantes":
                    self.db.execute(
                        "UPDATE locais_parque SET nome=?, tipo=?, categoria=?, horario_funcionamento=?, telefone=?, email=?, capacidade=?, descricao=? WHERE id=?",
                        (data.get('nome'), data.get('tipo'), data.get('categoria'), 
                         data.get('horario_funcionamento'), data.get('telefone'), 
                         data.get('email'), data.get('capacidade'), data.get('descricao'), item_id)
                    )
            
            return True
        except Exception as e:
            print(f"❌ Erro ao salvar: {e}")
            return False
    
    def confirm_delete(self, item_id):
        """Confirma exclusão"""
        dialog = MDDialog(
            title="⚠️ Confirmar Exclusão",
            text="Esta ação não pode ser desfeita. Deseja realmente excluir este item?",
            buttons=[
                MDFlatButton(
                    text="CANCELAR",
                    on_release=lambda x: dialog.dismiss()
                ),
                MDRaisedButton(
                    text="EXCLUIR",
                    md_bg_color=[1, 0.2, 0.2, 1],
                    on_release=lambda x: self.delete_item(item_id, dialog)
                )
            ]
        )
        dialog.open()
    
    def delete_item(self, item_id, dialog):
        """Exclui item do banco"""
        try:
            table_map = {
                "usuarios": "usuarios",
                "atracoes": "atracoes",
                "eventos": "shows_eventos",
                "hoteis": "hoteis",
                "ingressos": "tipos_ingressos",
                "restaurantes": "locais_parque"
            }
            
            table = table_map.get(self.current_module)
            if table:
                self.db.execute(f"DELETE FROM {table} WHERE id=?", (item_id,))
                self.show_message("Item excluído com sucesso!")
                self.load_data()
            
            dialog.dismiss()
        except Exception as e:
            print(f"❌ Erro ao excluir: {e}")
            self.show_message("Erro ao excluir item")
            dialog.dismiss()
    
    def quick_add(self, module):
        """Adição rápida"""
        self.current_module = module
        self.add_item()
    
    def show_filters(self):
        """Filtros avançados"""
        self.show_message("Filtros em desenvolvimento")
    
    def go_back(self):
        """Navegar para trás"""
        if self.root.current == "add_edit":
            self.root.current = "manage"
        elif self.root.current == "manage":
            self.root.current = "dashboard"
    
    def show_message(self, message):
        """Exibe mensagem"""
        Snackbar(text=message).open()

if __name__ == "__main__":
    AdminPanelApp().run()