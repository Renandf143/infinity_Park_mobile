#!/usr/bin/env python3
"""
Painel Administrativo Redesenhado - Infinity Park
Interface intuitiva, funcional e visualmente organizada
"""

import sqlite3
import hashlib
import json
from datetime import datetime
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.properties import StringProperty, NumericProperty, ObjectProperty
from kivy.clock import Clock
from kivymd.app import MDApp
from kivymd.uix.list import OneLineListItem, TwoLineListItem, ThreeLineListItem
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDIconButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.snackbar import Snackbar
from kivymd.uix.card import MDCard
from kivymd.uix.selectioncontrol import MDSwitch
from kivy.metrics import dp

# Interface KV redesenhada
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
                                text: "Sistema Online"
                                font_style: "Subtitle2"
                                theme_text_color: "Custom"
                                text_color: hex("#166534")
                                size_hint_y: None
                                height: dp(20)
                            
                            MDLabel:
                                id: last_sync
                                text: "Sincronizado agora"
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
                        on_release: app.open_module("restaurantes")
                        
                        MDBoxLayout:
                            orientation: "vertical"
                            padding: dp(16)
                            spacing: dp(8)
                            
                            MDLabel:
                                text: "🍽️ Restaurantes"
                                font_style: "Subtitle1"
                                theme_text_color: "Custom"
                                text_color: hex("#059669")
                                size_hint_y: None
                                height: dp(24)
                            
                            MDLabel:
                                id: restaurantes_count
                                text: "0"
                                font_style: "H4"
                                theme_text_color: "Custom"
                                text_color: hex("#10b981")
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
                        on_release: app.quick_add("atracoes")
                    
                    MDRaisedButton:
                        text: "Novo Evento"
                        md_bg_color: hex("#8b5cf6")
                        radius: [8, 8, 8, 8]
                        on_release: app.quick_add("eventos")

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

class DatabaseConnection:
    """Gerenciador de conexão com banco de dados infinity.db"""
    
    def __init__(self):
        self.conn = None
        self.connect()
    
    def connect(self):
        """Conecta ao banco de dados infinity.db existente"""
        try:
            self.conn = sqlite3.connect("infinity.db")
            self.conn.row_factory = sqlite3.Row
            print("✅ Conectado ao banco infinity.db")
            return True
        except Exception as e:
            print(f"❌ Erro na conexão com infinity.db: {e}")
            return False
    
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
        
        # Conectar banco
        self.db = DatabaseConnection()
        self.current_module = ""
        self.current_items = []
        
        return Builder.load_string(KV)
    
    def login(self, username, password):
        """Valida login"""
        if not username or not password:
            self.show_message("Preencha todos os campos")
            return
        
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        result = self.db.execute(
            "SELECT * FROM admin_users WHERE username=? AND password_hash=?",
            (username, password_hash)
        )
        
        if result:
            self.root.current = "dashboard"
            self.update_metrics()
        else:
            self.show_message("Usuário ou senha inválidos")
    
    def logout(self):
        """Faz logout"""
        self.root.current = "login"
        # Limpar campos
        login_screen = self.root.get_screen("login")
        login_screen.ids.username.text = ""
        login_screen.ids.password.text = ""
        login_screen.ids.status_label.text = ""
    
    def update_metrics(self):
        """Atualiza métricas do dashboard"""
        dashboard = self.root.get_screen("dashboard")
        
        # Atualizar contadores
        dashboard.ids.users_count.text = str(self.db.get_count("usuarios"))
        dashboard.ids.atracoes_count.text = str(self.db.get_count("atracoes"))
        dashboard.ids.eventos_count.text = str(self.db.get_count("shows_eventos"))
        dashboard.ids.restaurantes_count.text = str(self.db.get_count("locais_parque"))
        
        # Atualizar timestamp
        now = datetime.now().strftime("%H:%M")
        dashboard.ids.last_sync.text = f"Sincronizado às {now}"
    
    def refresh_data(self):
        """Atualiza dados"""
        self.update_metrics()
        self.show_message("Dados atualizados")
    
    def open_module(self, module):
        """Abre módulo de gerenciamento"""
        self.current_module = module
        manage_screen = self.root.get_screen("manage")
        manage_screen.module = module
        self.root.current = "manage"
    
    def load_data(self):
        """Carrega dados do módulo atual"""
        if not self.current_module:
            return
        
        manage_screen = self.root.get_screen("manage")
        items_list = manage_screen.ids.items_list
        items_list.clear_widgets()
        
        # Mapear tabelas
        table_map = {
            "usuarios": "usuarios",
            "atracoes": "atracoes", 
            "eventos": "shows_eventos",
            "restaurantes": "locais_parque"
        }
        
        table = table_map.get(self.current_module, "")
        if not table:
            return
        
        # Carregar dados
        try:
            if table == "usuarios":
                items = self.db.execute("SELECT id, nome, email FROM usuarios ORDER BY nome")
            elif table == "atracoes":
                items = self.db.execute("SELECT id, nome, categoria, status FROM atracoes ORDER BY nome")
            elif table == "shows_eventos":
                items = self.db.execute("SELECT id, nome, categoria, horario FROM shows_eventos ORDER BY nome")
            elif table == "locais_parque":
                items = self.db.execute("SELECT id, nome, tipo, categoria FROM locais_parque ORDER BY nome")
            else:
                items = []
            
            self.current_items = items
            
            # Adicionar itens à lista
            for item in items:
                if table == "usuarios":
                    list_item = TwoLineListItem(
                        text=item['nome'],
                        secondary_text=item['email']
                    )
                elif table == "atracoes":
                    list_item = TwoLineListItem(
                        text=item['nome'],
                        secondary_text=f"{item['categoria']} - {item['status']}"
                    )
                elif table == "shows_eventos":
                    list_item = TwoLineListItem(
                        text=item['nome'],
                        secondary_text=f"{item['categoria']} - {item['horario']}"
                    )
                elif table == "locais_parque":
                    list_item = TwoLineListItem(
                        text=item['nome'],
                        secondary_text=f"{item['tipo']} - {item['categoria']}"
                    )
                
                # Adicionar botões de ação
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
        """Filtra itens por texto"""
        if not text:
            self.load_data()
            return
        
        # Implementar busca básica
        manage_screen = self.root.get_screen("manage")
        items_list = manage_screen.ids.items_list
        items_list.clear_widgets()
        
        # Filtrar itens atuais
        filtered_items = []
        for item in self.current_items:
            if 'nome' in item and text.lower() in item['nome'].lower():
                filtered_items.append(item)
        
        # Recriar lista filtrada
        for item in filtered_items:
            list_item = TwoLineListItem(
                text=item.get('nome', ''),
                secondary_text=item.get('email', item.get('categoria', ''))
            )
            items_list.add_widget(list_item)
    
    def add_item(self):
        """Adiciona novo item"""
        add_edit_screen = self.root.get_screen("add_edit")
        add_edit_screen.item_id = 0
        add_edit_screen.module = self.current_module
        self.setup_form(add_edit_screen)
        self.root.current = "add_edit"
    
    def edit_item(self, item_id):
        """Edita item existente"""
        add_edit_screen = self.root.get_screen("add_edit")
        add_edit_screen.item_id = item_id
        add_edit_screen.module = self.current_module
        self.setup_form(add_edit_screen, item_id)
        self.root.current = "add_edit"
    
    def setup_form(self, screen, item_id=0):
        """Configura formulário"""
        container = screen.ids.form_container
        container.clear_widgets()
        
        # Campos básicos para todos os módulos
        if self.current_module == "usuarios":
            container.add_widget(MDTextField(
                id="nome",
                hint_text="Nome completo",
                mode="outlined"
            ))
            container.add_widget(MDTextField(
                id="email", 
                hint_text="Email",
                mode="outlined"
            ))
            container.add_widget(MDTextField(
                id="telefone",
                hint_text="Telefone",
                mode="outlined"
            ))
        
        elif self.current_module == "atracoes":
            container.add_widget(MDTextField(
                id="nome",
                hint_text="Nome da atração",
                mode="outlined"
            ))
            container.add_widget(MDTextField(
                id="descricao",
                hint_text="Descrição",
                mode="outlined",
                multiline=True
            ))
            container.add_widget(MDTextField(
                id="categoria",
                hint_text="Categoria (Radical, Família, Aquático)",
                mode="outlined"
            ))
            container.add_widget(MDTextField(
                id="altura_minima",
                hint_text="Altura mínima (m)",
                mode="outlined"
            ))
            container.add_widget(MDTextField(
                id="tempo_espera",
                hint_text="Tempo de espera (min)",
                mode="outlined"
            ))
        
        elif self.current_module == "eventos":
            container.add_widget(MDTextField(
                id="nome",
                hint_text="Nome do evento",
                mode="outlined"
            ))
            container.add_widget(MDTextField(
                id="categoria",
                hint_text="Categoria (Show, Circo, Musical)",
                mode="outlined"
            ))
            container.add_widget(MDTextField(
                id="horario",
                hint_text="Horário (ex: Hoje, 15:30)",
                mode="outlined"
            ))
            container.add_widget(MDTextField(
                id="local",
                hint_text="Local do evento",
                mode="outlined"
            ))
            container.add_widget(MDTextField(
                id="descricao",
                hint_text="Descrição",
                mode="outlined",
                multiline=True
            ))
        
        elif self.current_module == "restaurantes":
            container.add_widget(MDTextField(
                id="nome",
                hint_text="Nome do estabelecimento",
                mode="outlined"
            ))
            container.add_widget(MDTextField(
                id="tipo",
                hint_text="Tipo (restaurante, lanchonete, pizzaria)",
                mode="outlined"
            ))
            container.add_widget(MDTextField(
                id="categoria",
                hint_text="Categoria",
                mode="outlined"
            ))
            container.add_widget(MDTextField(
                id="horario_funcionamento",
                hint_text="Horário de funcionamento",
                mode="outlined"
            ))
            container.add_widget(MDTextField(
                id="telefone",
                hint_text="Telefone",
                mode="outlined"
            ))
        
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
                "restaurantes": "locais_parque"
            }
            
            table = table_map.get(self.current_module)
            if not table:
                return
            
            # Buscar dados do item
            result = self.db.execute(f"SELECT * FROM {table} WHERE id=?", (item_id,))
            if not result:
                return
            
            item_data = result[0]
            
            # Preencher campos do formulário
            for widget in screen.ids.form_container.children:
                if hasattr(widget, 'id') and widget.id in item_data:
                    widget.text = str(item_data[widget.id] or "")
                    
        except Exception as e:
            print(f"❌ Erro ao carregar dados do item: {e}")
    
    def save_item(self):
        """Salva item"""
        add_edit_screen = self.root.get_screen("add_edit")
        
        # Coletar dados do formulário
        form_data = {}
        for widget in add_edit_screen.ids.form_container.children:
            if hasattr(widget, 'id') and hasattr(widget, 'text'):
                form_data[widget.id] = widget.text
        
        # Validar e salvar
        if self.validate_form(form_data):
            if self.save_to_database(add_edit_screen.item_id, form_data):
                self.show_message("Item salvo com sucesso")
                self.go_back()
            else:
                self.show_message("Erro ao salvar item")
        else:
            self.show_message("Preencha todos os campos obrigatórios")
    
    def validate_form(self, data):
        """Valida dados do formulário"""
        if self.current_module == "usuarios":
            return data.get('nome') and data.get('email')
        elif self.current_module == "atracoes":
            return data.get('nome') and data.get('categoria')
        return True
    
    def save_to_database(self, item_id, data):
        """Salva no banco de dados"""
        try:
            table_map = {
                "usuarios": "usuarios",
                "atracoes": "atracoes",
                "eventos": "shows_eventos", 
                "restaurantes": "locais_parque"
            }
            
            table = table_map.get(self.current_module)
            if not table:
                return False
            
            if item_id == 0:  # Novo item
                if self.current_module == "usuarios":
                    self.db.execute(
                        "INSERT INTO usuarios (nome, email, telefone) VALUES (?, ?, ?)",
                        (data.get('nome'), data.get('email'), data.get('telefone'))
                    )
                elif self.current_module == "atracoes":
                    self.db.execute(
                        "INSERT INTO atracoes (nome, descricao, categoria, altura_minima) VALUES (?, ?, ?, ?)",
                        (data.get('nome'), data.get('descricao'), data.get('categoria'), data.get('altura_minima'))
                    )
            else:  # Editar item
                if self.current_module == "usuarios":
                    self.db.execute(
                        "UPDATE usuarios SET nome=?, email=?, telefone=? WHERE id=?",
                        (data.get('nome'), data.get('email'), data.get('telefone'), item_id)
                    )
                elif self.current_module == "atracoes":
                    self.db.execute(
                        "UPDATE atracoes SET nome=?, descricao=?, categoria=?, altura_minima=? WHERE id=?",
                        (data.get('nome'), data.get('descricao'), data.get('categoria'), data.get('altura_minima'), item_id)
                    )
            
            return True
        except Exception as e:
            print(f"❌ Erro ao salvar: {e}")
            return False
    
    def confirm_delete(self, item_id):
        """Confirma exclusão"""
        dialog = MDDialog(
            title="Confirmar Exclusão",
            text="Tem certeza que deseja excluir este item?",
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
        """Exclui item"""
        try:
            table_map = {
                "usuarios": "usuarios",
                "atracoes": "atracoes",
                "eventos": "shows_eventos",
                "restaurantes": "locais_parque"
            }
            
            table = table_map.get(self.current_module)
            if table:
                self.db.execute(f"DELETE FROM {table} WHERE id=?", (item_id,))
                self.show_message("Item excluído com sucesso")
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
        """Mostra filtros"""
        self.show_message("Filtros em desenvolvimento")
    
    def go_back(self):
        """Volta para tela anterior"""
        if self.root.current == "add_edit":
            self.root.current = "manage"
        elif self.root.current == "manage":
            self.root.current = "dashboard"
    
    def show_message(self, message):
        """Mostra mensagem"""
        Snackbar(text=message).open()

if __name__ == "__main__":
    AdminPanelApp().run()