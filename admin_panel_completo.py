#!/usr/bin/env python3
"""
Painel Administrativo Profissional - Infinity Park
Sistema de gestão completo com CRUD, métricas em tempo real e design responsivo
"""

import sqlite3
import hashlib
import os
from datetime import datetime, timedelta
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
from kivymd.uix.menu import MDDropdownMenu
from kivy.metrics import dp
from kivy.animation import Animation

KV = """
#:import hex kivy.utils.get_color_from_hex

ScreenManager:
    LoginScreen:
    DashboardScreen:
    ManageScreen:
        name: "manage"
    DetailScreen:
        name: "detail"

<LoginScreen>:
    name: "login"
    MDFloatLayout:
        md_bg_color: hex("#f5f7fa")
        
        # Background gradient effect
        MDCard:
            size_hint: 1, 1
            md_bg_color: hex("#667eea")
            elevation: 0
            radius: [0, 0, 0, 0]
            opacity: 0.1
        
        # Logo/Brand area
        MDBoxLayout:
            orientation: "vertical"
            pos_hint: {"center_x": .5, "top": .85}
            size_hint: None, None
            size: dp(300), dp(120)
            spacing: dp(10)
            
            MDLabel:
                text: "🎢"
                font_size: dp(48)
                halign: "center"
                theme_text_color: "Custom"
                text_color: hex("#667eea")
                size_hint_y: None
                height: dp(60)
            
            MDLabel:
                text: "INFINITY PARK"
                font_style: "H4"
                font_size: dp(28)
                bold: True
                halign: "center"
                theme_text_color: "Custom"
                text_color: hex("#2d3748")
                size_hint_y: None
                height: dp(40)
            
            MDLabel:
                text: "Sistema Administrativo"
                font_style: "Subtitle1"
                halign: "center"
                theme_text_color: "Custom"
                text_color: hex("#718096")
                size_hint_y: None
                height: dp(20)
        
        # Login Card
        MDCard:
            size_hint: None, None
            size: dp(380), dp(420)
            pos_hint: {"center_x": .5, "center_y": .4}
            elevation: 12
            radius: [25, 25, 25, 25]
            md_bg_color: [1, 1, 1, 1]
            
            MDBoxLayout:
                orientation: "vertical"
                padding: dp(40)
                spacing: dp(25)
                
                MDLabel:
                    text: "Acesso Administrativo"
                    font_style: "H6"
                    theme_text_color: "Custom"
                    text_color: hex("#2d3748")
                    halign: "center"
                    size_hint_y: None
                    height: dp(30)
                
                MDTextField:
                    id: username
                    hint_text: "Nome de usuário"
                    icon_left: "account-circle"
                    mode: "rectangle"
                    size_hint_y: None
                    height: dp(60)
                    line_color_focus: hex("#667eea")
                    text_color_focus: hex("#2d3748")
                
                MDTextField:
                    id: password
                    hint_text: "Senha"
                    icon_left: "lock"
                    password: True
                    mode: "rectangle"
                    size_hint_y: None
                    height: dp(60)
                    line_color_focus: hex("#667eea")
                    text_color_focus: hex("#2d3748")
                
                MDRaisedButton:
                    text: "ENTRAR NO SISTEMA"
                    md_bg_color: hex("#667eea")
                    theme_text_color: "Custom"
                    text_color: [1, 1, 1, 1]
                    size_hint_y: None
                    height: dp(50)
                    radius: [25, 25, 25, 25]
                    elevation: 4
                    on_release: app.check_login(username.text, password.text)
                
                MDLabel:
                    id: status_label
                    text: ""
                    theme_text_color: "Error"
                    halign: "center"
                    size_hint_y: None
                    height: dp(30)
<DashboardScreen>:
    name: "dashboard"
    MDBoxLayout:
        orientation: "vertical"
        
        # Header profissional
        MDTopAppBar:
            title: "🎢 INFINITY PARK - Painel Administrativo"
            md_bg_color: hex("#667eea")
            elevation: 8
            left_action_items: [["menu", lambda x: nav_drawer.set_state("open")]]
            right_action_items: [["refresh", lambda x: app.refresh_dashboard()], ["logout", lambda x: app.logout()]]
        
        MDScrollView:
            MDBoxLayout:
                orientation: "vertical"
                padding: dp(20)
                spacing: dp(25)
                size_hint_y: None
                height: self.minimum_height
                adaptive_height: True
                
                # Welcome Section
                MDCard:
                    size_hint_y: None
                    height: dp(80)
                    elevation: 6
                    radius: [20, 20, 20, 20]
                    md_bg_color: hex("#f7fafc")
                    
                    MDBoxLayout:
                        orientation: "horizontal"
                        padding: dp(20)
                        spacing: dp(15)
                        
                        MDLabel:
                            text: "👋"
                            font_size: dp(32)
                            size_hint_x: None
                            width: dp(50)
                            halign: "center"
                            valign: "center"
                        
                        MDBoxLayout:
                            orientation: "vertical"
                            
                            MDLabel:
                                text: "Bem-vindo ao Sistema"
                                font_style: "H6"
                                theme_text_color: "Custom"
                                text_color: hex("#2d3748")
                                size_hint_y: None
                                height: dp(25)
                            
                            MDLabel:
                                id: last_update
                                text: "Última atualização: Agora"
                                font_style: "Caption"
                                theme_text_color: "Custom"
                                text_color: hex("#718096")
                                size_hint_y: None
                                height: dp(20)
                
                # Métricas em tempo real
                MDLabel:
                    text: "📊 Métricas em Tempo Real"
                    font_style: "H6"
                    theme_text_color: "Custom"
                    text_color: hex("#2d3748")
                    size_hint_y: None
                    height: dp(40)
                
                # Grid de métricas responsivo
                MDGridLayout:
                    cols: 2
                    spacing: dp(15)
                    size_hint_y: None
                    height: dp(280)
                    adaptive_height: True
                    
                    # Card Usuários
                    MDCard:
                        elevation: 8
                        radius: [20, 20, 20, 20]
                        md_bg_color: hex("#e6fffa")
                        ripple_behavior: True
                        on_release: app.open_manage("usuarios")
                        
                        MDBoxLayout:
                            orientation: "vertical"
                            padding: dp(20)
                            spacing: dp(10)
                            
                            MDBoxLayout:
                                orientation: "horizontal"
                                size_hint_y: None
                                height: dp(40)
                                
                                MDLabel:
                                    text: "👥"
                                    font_size: dp(28)
                                    size_hint_x: None
                                    width: dp(40)
                                    theme_text_color: "Custom"
                                    text_color: hex("#38b2ac")
                                
                                MDLabel:
                                    text: "Usuários"
                                    font_style: "Subtitle1"
                                    theme_text_color: "Custom"
                                    text_color: hex("#2d3748")
                                    bold: True
                            
                            MDLabel:
                                id: users_count
                                text: "0"
                                font_style: "H4"
                                theme_text_color: "Custom"
                                text_color: hex("#38b2ac")
                                halign: "center"
                                bold: True
                            
                            MDLabel:
                                text: "Cadastrados"
                                font_style: "Caption"
                                theme_text_color: "Custom"
                                text_color: hex("#718096")
                                halign: "center"
                    
                    # Card Atrações
                    MDCard:
                        elevation: 8
                        radius: [20, 20, 20, 20]
                        md_bg_color: hex("#fef5e7")
                        ripple_behavior: True
                        on_release: app.open_manage("atracoes")
                        
                        MDBoxLayout:
                            orientation: "vertical"
                            padding: dp(20)
                            spacing: dp(10)
                            
                            MDBoxLayout:
                                orientation: "horizontal"
                                size_hint_y: None
                                height: dp(40)
                                
                                MDLabel:
                                    text: "🎢"
                                    font_size: dp(28)
                                    size_hint_x: None
                                    width: dp(40)
                                    theme_text_color: "Custom"
                                    text_color: hex("#ed8936")
                                
                                MDLabel:
                                    text: "Atrações"
                                    font_style: "Subtitle1"
                                    theme_text_color: "Custom"
                                    text_color: hex("#2d3748")
                                    bold: True
                            
                            MDLabel:
                                id: atracoes_count
                                text: "0"
                                font_style: "H4"
                                theme_text_color: "Custom"
                                text_color: hex("#ed8936")
                                halign: "center"
                                bold: True
                            
                            MDLabel:
                                text: "Ativas"
                                font_style: "Caption"
                                theme_text_color: "Custom"
                                text_color: hex("#718096")
                                halign: "center"
                    
                    # Card Eventos
                    MDCard:
                        elevation: 8
                        radius: [20, 20, 20, 20]
                        md_bg_color: hex("#faf5ff")
                        ripple_behavior: True
                        on_release: app.open_manage("eventos")
                        
                        MDBoxLayout:
                            orientation: "vertical"
                            padding: dp(20)
                            spacing: dp(10)
                            
                            MDBoxLayout:
                                orientation: "horizontal"
                                size_hint_y: None
                                height: dp(40)
                                
                                MDLabel:
                                    text: "🎭"
                                    font_size: dp(28)
                                    size_hint_x: None
                                    width: dp(40)
                                    theme_text_color: "Custom"
                                    text_color: hex("#9f7aea")
                                
                                MDLabel:
                                    text: "Eventos"
                                    font_style: "Subtitle1"
                                    theme_text_color: "Custom"
                                    text_color: hex("#2d3748")
                                    bold: True
                            
                            MDLabel:
                                id: eventos_count
                                text: "0"
                                font_style: "H4"
                                theme_text_color: "Custom"
                                text_color: hex("#9f7aea")
                                halign: "center"
                                bold: True
                            
                            MDLabel:
                                text: "Programados"
                                font_style: "Caption"
                                theme_text_color: "Custom"
                                text_color: hex("#718096")
                                halign: "center"
                    
                    # Card Restaurantes
                    MDCard:
                        elevation: 8
                        radius: [20, 20, 20, 20]
                        md_bg_color: hex("#f0fff4")
                        ripple_behavior: True
                        on_release: app.open_manage("restaurantes")
                        
                        MDBoxLayout:
                            orientation: "vertical"
                            padding: dp(20)
                            spacing: dp(10)
                            
                            MDBoxLayout:
                                orientation: "horizontal"
                                size_hint_y: None
                                height: dp(40)
                                
                                MDLabel:
                                    text: "🍽️"
                                    font_size: dp(28)
                                    size_hint_x: None
                                    width: dp(40)
                                    theme_text_color: "Custom"
                                    text_color: hex("#48bb78")
                                
                                MDLabel:
                                    text: "Restaurantes"
                                    font_style: "Subtitle1"
                                    theme_text_color: "Custom"
                                    text_color: hex("#2d3748")
                                    bold: True
                            
                            MDLabel:
                                id: restaurantes_count
                                text: "0"
                                font_style: "H4"
                                theme_text_color: "Custom"
                                text_color: hex("#48bb78")
                                halign: "center"
                                bold: True
                            
                            MDLabel:
                                text: "Em operação"
                                font_style: "Caption"
                                theme_text_color: "Custom"
                                text_color: hex("#718096")
                                halign: "center"
                
                # Ações rápidas
                MDLabel:
                    text: "⚡ Ações Rápidas"
                    font_style: "H6"
                    theme_text_color: "Custom"
                    text_color: hex("#2d3748")
                    size_hint_y: None
                    height: dp(40)
                
                MDBoxLayout:
                    orientation: "horizontal"
                    spacing: dp(15)
                    size_hint_y: None
                    height: dp(60)
                    
                    MDRaisedButton:
                        text: "➕ Nova Atração"
                        md_bg_color: hex("#667eea")
                        theme_text_color: "Custom"
                        text_color: [1, 1, 1, 1]
                        radius: [15, 15, 15, 15]
                        on_release: app.quick_add("atracoes")
                    
                    MDRaisedButton:
                        text: "🎭 Novo Evento"
                        md_bg_color: hex("#9f7aea")
                        theme_text_color: "Custom"
                        text_color: [1, 1, 1, 1]
                        radius: [15, 15, 15, 15]
                        on_release: app.quick_add("eventos")
                    
                    MDRaisedButton:
                        text: "📊 Relatórios"
                        md_bg_color: hex("#38b2ac")
                        theme_text_color: "Custom"
                        text_color: [1, 1, 1, 1]
                        radius: [15, 15, 15, 15]
                        on_release: app.show_reports()
        
        MDNavigationDrawer:
            id: nav_drawer
            ContentNavigationDrawer:
                id: content_drawer

<ContentNavigationDrawer@MDBoxLayout>:
    orientation: "vertical"
    spacing: dp(12)
    padding: dp(16)
    md_bg_color: hex("#f7fafc")
    
    # Header do menu
    MDCard:
        size_hint_y: None
        height: dp(80)
        elevation: 4
        radius: [15, 15, 15, 15]
        md_bg_color: hex("#667eea")
        
        MDBoxLayout:
            orientation: "horizontal"
            padding: dp(15)
            spacing: dp(10)
            
            MDLabel:
                text: "🎢"
                font_size: dp(24)
                size_hint_x: None
                width: dp(40)
                theme_text_color: "Custom"
                text_color: [1, 1, 1, 1]
                halign: "center"
                valign: "center"
            
            MDBoxLayout:
                orientation: "vertical"
                
                MDLabel:
                    text: "INFINITY PARK"
                    font_style: "Subtitle1"
                    bold: True
                    theme_text_color: "Custom"
                    text_color: [1, 1, 1, 1]
                    size_hint_y: None
                    height: dp(25)
                
                MDLabel:
                    text: "Sistema de Gestão"
                    font_style: "Caption"
                    theme_text_color: "Custom"
                    text_color: [1, 1, 1, 0.8]
                    size_hint_y: None
                    height: dp(20)
    
    MDLabel:
        text: "📋 MÓDULOS DE GESTÃO"
        font_style: "Overline"
        theme_text_color: "Custom"
        text_color: hex("#718096")
        size_hint_y: None
        height: dp(30)
        bold: True
    
    ScrollView:
        MDList:
            # Gestão de Atrações
            ThreeLineListItem:
                text: "🎢 Atrações"
                secondary_text: "Gerenciar atrações do parque"
                tertiary_text: "Adicionar, editar, remover"
                on_release: app.open_manage("atracoes")
                
                MDIconButton:
                    icon: "chevron-right"
                    pos_hint: {"center_y": .5}
                    theme_icon_color: "Custom"
                    icon_color: hex("#667eea")
            
            # Gestão de Eventos
            ThreeLineListItem:
                text: "🎭 Eventos & Shows"
                secondary_text: "Programação de eventos"
                tertiary_text: "Shows, apresentações, festivais"
                on_release: app.open_manage("eventos")
                
                MDIconButton:
                    icon: "chevron-right"
                    pos_hint: {"center_y": .5}
                    theme_icon_color: "Custom"
                    icon_color: hex("#9f7aea")
            
            # Gestão de Restaurantes
            ThreeLineListItem:
                text: "🍽️ Restaurantes"
                secondary_text: "Estabelecimentos gastronômicos"
                tertiary_text: "Cardápios, horários, reservas"
                on_release: app.open_manage("restaurantes")
                
                MDIconButton:
                    icon: "chevron-right"
                    pos_hint: {"center_y": .5}
                    theme_icon_color: "Custom"
                    icon_color: hex("#48bb78")
            
            # Gestão de Ingressos
            ThreeLineListItem:
                text: "🎫 Ingressos"
                secondary_text: "Tipos e preços de ingressos"
                tertiary_text: "Diário, VIP, promocional"
                on_release: app.open_manage("ingressos")
                
                MDIconButton:
                    icon: "chevron-right"
                    pos_hint: {"center_y": .5}
                    theme_icon_color: "Custom"
                    icon_color: hex("#ed8936")
            
            # Gestão de Hotéis
            ThreeLineListItem:
                text: "🏨 Hotéis"
                secondary_text: "Hospedagem e acomodações"
                tertiary_text: "Quartos, reservas, check-in"
                on_release: app.open_manage("hoteis")
                
                MDIconButton:
                    icon: "chevron-right"
                    pos_hint: {"center_y": .5}
                    theme_icon_color: "Custom"
                    icon_color: hex("#e53e3e")
            
            # Gestão de Usuários
            ThreeLineListItem:
                text: "👥 Usuários"
                secondary_text: "Clientes cadastrados"
                tertiary_text: "Perfis, histórico, preferências"
                on_release: app.open_manage("usuarios")
                
                MDIconButton:
                    icon: "chevron-right"
                    pos_hint: {"center_y": .5}
                    theme_icon_color: "Custom"
                    icon_color: hex("#38b2ac")

<ManageScreen>:
    MDBoxLayout:
        orientation: "vertical"
        
        MDTopAppBar:
            title: root.title
            md_bg_color: hex("#667eea")
            left_action_items: [["arrow-left", lambda x: app.go_back()]]
            right_action_items: [["plus", lambda x: app.add_item(root.table)], ["refresh", lambda x: app.load_items(root.table)]]
        
        # Barra de pesquisa e filtros
        MDCard:
            size_hint_y: None
            height: dp(70)
            elevation: 4
            radius: [0, 0, 0, 0]
            md_bg_color: hex("#f7fafc")
            
            MDBoxLayout:
                orientation: "horizontal"
                padding: dp(15)
                spacing: dp(10)
                
                MDTextField:
                    id: search_field
                    hint_text: "Pesquisar..."
                    icon_left: "magnify"
                    mode: "rectangle"
                    size_hint_x: 0.7
                    on_text: app.filter_items(root.table, self.text)
                
                MDIconButton:
                    icon: "filter-variant"
                    theme_icon_color: "Custom"
                    icon_color: hex("#667eea")
                    size_hint_x: None
                    width: dp(50)
                    on_release: app.show_filters(root.table)
                
                MDIconButton:
                    icon: "sort"
                    theme_icon_color: "Custom"
                    icon_color: hex("#667eea")
                    size_hint_x: None
                    width: dp(50)
                    on_release: app.show_sort_options(root.table)
        
        MDScrollView:
            MDList:
                id: item_list
        
        # Floating Action Button
        MDFloatingActionButton:
            icon: "plus"
            md_bg_color: hex("#667eea")
            pos_hint: {"center_x": .9, "center_y": .1}
            elevation: 8
            on_release: app.add_item(root.table)

<DetailScreen>:
    item_data: {}
    table: ""
    
    MDBoxLayout:
        orientation: "vertical"
        
        MDTopAppBar:
            title: "Detalhes"
            md_bg_color: hex("#667eea")
            left_action_items: [["arrow-left", lambda x: app.go_back()]]
            right_action_items: [["pencil", lambda x: app.edit_current_item()], ["delete", lambda x: app.delete_current_item()]]
        
        MDScrollView:
            MDBoxLayout:
                id: detail_content
                orientation: "vertical"
                padding: dp(20)
                spacing: dp(20)
                size_hint_y: None
                height: self.minimum_height
                adaptive_height: True
"""


class LoginScreen(Screen):
    pass


class DashboardScreen(Screen):
    def on_enter(self):
        """Atualiza métricas quando entra na tela"""
        app = MDApp.get_running_app()
        app.update_dashboard_metrics()
        
        # Atualizar timestamp
        try:
            now = datetime.now().strftime("%d/%m/%Y às %H:%M")
            self.ids.last_update.text = f"Última atualização: {now}"
        except:
            pass


class ManageScreen(Screen):
    title = StringProperty("Gerenciar")
    table = StringProperty("")
    
    def on_enter(self):
        """Carrega dados ao entrar na tela"""
        app = MDApp.get_running_app()
        if self.table:
            app.load_items(self.table)


class DetailScreen(Screen):
    item_data = ObjectProperty({})
    table = StringProperty("")
    item_id = NumericProperty(0)


class AdminPanelApp(MDApp):
    def build(self):
        self.theme_cls.theme_style = "Light"
        self.theme_cls.primary_palette = "Blue"
        
        # Conectar ao banco infinity.db
        self.conn = sqlite3.connect("infinity.db")
        self.create_admin_tables()
        
        # Configurações do app
        self.current_user = None
        self.auto_refresh_event = None
        self.search_filters = {}
        
        return Builder.load_string(KV)
    
    def create_admin_tables(self):
        """Cria tabelas administrativas se não existirem"""
        cur = self.conn.cursor()
        
        # Tabela de administradores
        cur.execute("""
            CREATE TABLE IF NOT EXISTS admin_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP
            )
        """)
        
        # Verificar se admin padrão existe
        cur.execute("SELECT * FROM admin_users WHERE username=?", ("admin",))
        if not cur.fetchone():
            # Criar admin padrão: usuário=admin, senha=admin123
            password_hash = hashlib.sha256("admin123".encode()).hexdigest()
            cur.execute("""
                INSERT INTO admin_users (username, password_hash) 
                VALUES (?, ?)
            """, ("admin", password_hash))
        
        self.conn.commit()
        print("✅ Tabelas administrativas criadas/verificadas")
    
    def check_login(self, username, password):
        """Valida login administrativo"""
        if not username or not password:
            self.show_login_error("Preencha todos os campos")
            return
        
        cur = self.conn.cursor()
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        cur.execute("""
            SELECT id FROM admin_users 
            WHERE username=? AND password_hash=?
        """, (username, password_hash))
        
        if cur.fetchone():
            # Login válido
            cur.execute("""
                UPDATE admin_users 
                SET last_login = CURRENT_TIMESTAMP 
                WHERE username = ?
            """, (username,))
            self.conn.commit()
            
            self.root.current = "dashboard"
            Snackbar(text=f"Bem-vindo, {username}!").open()
        else:
            self.show_login_error("Usuário ou senha inválidos")
    
    def show_login_error(self, message):
        """Mostra erro de login"""
        login_screen = self.root.get_screen("login")
        login_screen.ids.status_label.text = message
        from kivy.clock import Clock
        Clock.schedule_once(lambda dt: setattr(login_screen.ids.status_label, 'text', ''), 3)
    
    def logout(self):
        """Faz logout e volta para tela de login"""
        self.root.current = "login"
        login_screen = self.root.get_screen("login")
        login_screen.ids.username.text = ""
        login_screen.ids.password.text = ""
        Snackbar(text="Logout realizado com sucesso").open()
    
    def update_dashboard_metrics(self):
        """Atualiza as métricas do dashboard"""
        try:
            dashboard = self.root.get_screen("dashboard")
            cur = self.conn.cursor()
            
            # Contar usuários
            cur.execute("SELECT COUNT(*) FROM usuarios")
            users_count = cur.fetchone()[0]
            dashboard.ids.users_count.text = str(users_count)
            
            # Contar atrações
            cur.execute("SELECT COUNT(*) FROM atracoes WHERE status = 'ativo'")
            atracoes_count = cur.fetchone()[0]
            dashboard.ids.atracoes_count.text = str(atracoes_count)
            
            # Contar eventos
            cur.execute("SELECT COUNT(*) FROM shows_eventos WHERE ativo = 1")
            eventos_count = cur.fetchone()[0]
            dashboard.ids.eventos_count.text = str(eventos_count)
            
            # Contar restaurantes
            cur.execute("SELECT COUNT(*) FROM locais_parque WHERE tipo = 'restaurante' AND ativo = 1")
            restaurantes_count = cur.fetchone()[0]
            dashboard.ids.restaurantes_count.text = str(restaurantes_count)
            
            # Contar tipos de ingressos
            cur.execute("SELECT COUNT(*) FROM tipos_ingressos WHERE ativo = 1")
            ingressos_count = cur.fetchone()[0]
            dashboard.ids.ingressos_count.text = str(ingressos_count)
            
            # Contar hotéis
            cur.execute("SELECT COUNT(*) FROM hoteis WHERE ativo = 1")
            hoteis_count = cur.fetchone()[0] if cur.fetchone() else 0
            dashboard.ids.hoteis_count.text = str(hoteis_count)
            
        except Exception as e:
            print(f"Erro ao atualizar métricas: {e}")
    
    def open_manage(self, table):
        """Abre tela de gerenciamento"""
        # Fechar drawer
        dashboard = self.root.get_screen("dashboard")
        dashboard.ids.nav_drawer.set_state("close")
        
        # Configurar tela de gerenciamento
        screen = self.root.get_screen("manage")
        icons = {
            "atracoes": "🎢",
            "eventos": "🎭", 
            "restaurantes": "🍽️",
            "ingressos": "🎫",
            "hoteis": "🏨",
            "usuarios": "👥"
        }
        
        screen.title = f"{icons.get(table, '📋')} Gerenciar {table.capitalize()}"
        screen.table = table
        self.load_items(table)
        self.root.current = "manage"
    
    def load_items(self, table):
        """Carrega itens da tabela"""
        screen = self.root.get_screen("manage")
        screen.ids.item_list.clear_widgets()
        
        cur = self.conn.cursor()
        
        try:
            if table == "atracoes":
                cur.execute("SELECT id, nome, categoria, status FROM atracoes ORDER BY nome")
                for row in cur.fetchall():
                    item = TwoLineListItem(
                        text=row[1],
                        secondary_text=f"Categoria: {row[2]} | Status: {row[3]}",
                        on_release=lambda x, r=row: self.edit_item(table, r[0], r[1])
                    )
                    screen.ids.item_list.add_widget(item)
            
            elif table == "eventos":
                cur.execute("SELECT id, nome, categoria, horario FROM shows_eventos WHERE ativo = 1 ORDER BY nome")
                for row in cur.fetchall():
                    item = TwoLineListItem(
                        text=row[1],
                        secondary_text=f"Categoria: {row[2]} | Horário: {row[3]}",
                        on_release=lambda x, r=row: self.edit_item(table, r[0], r[1])
                    )
                    screen.ids.item_list.add_widget(item)
            
            elif table == "restaurantes":
                cur.execute("SELECT id, nome, categoria, horario_funcionamento FROM locais_parque WHERE tipo = 'restaurante' AND ativo = 1 ORDER BY nome")
                for row in cur.fetchall():
                    item = TwoLineListItem(
                        text=row[1],
                        secondary_text=f"Categoria: {row[2]} | Horário: {row[3]}",
                        on_release=lambda x, r=row: self.edit_item(table, r[0], r[1])
                    )
                    screen.ids.item_list.add_widget(item)
            
            elif table == "ingressos":
                cur.execute("SELECT id, nome, valor, tipo FROM tipos_ingressos WHERE ativo = 1 ORDER BY nome")
                for row in cur.fetchall():
                    item = TwoLineListItem(
                        text=row[1],
                        secondary_text=f"Valor: R$ {row[2]:.2f} | Tipo: {row[3]}",
                        on_release=lambda x, r=row: self.edit_item(table, r[0], r[1])
                    )
                    screen.ids.item_list.add_widget(item)
            
            elif table == "hoteis":
                # Criar tabela de hotéis se não existir
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS hoteis (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        nome TEXT NOT NULL,
                        categoria TEXT,
                        preco_medio REAL,
                        ativo BOOLEAN DEFAULT 1
                    )
                """)
                self.conn.commit()
                
                cur.execute("SELECT id, nome, categoria, preco_medio FROM hoteis WHERE ativo = 1 ORDER BY nome")
                for row in cur.fetchall():
                    item = TwoLineListItem(
                        text=row[1],
                        secondary_text=f"Categoria: {row[2]} | Diária: R$ {row[3]:.2f}",
                        on_release=lambda x, r=row: self.edit_item(table, r[0], r[1])
                    )
                    screen.ids.item_list.add_widget(item)
            
            elif table == "usuarios":
                cur.execute("SELECT id, nome, email, tipo_usuario FROM usuarios ORDER BY nome")
                for row in cur.fetchall():
                    item = TwoLineListItem(
                        text=row[1],
                        secondary_text=f"Email: {row[2]} | Tipo: {row[3]}",
                        on_release=lambda x, r=row: self.edit_item(table, r[0], r[1])
                    )
                    screen.ids.item_list.add_widget(item)
                    
        except Exception as e:
            print(f"Erro ao carregar {table}: {e}")
            Snackbar(text=f"Erro ao carregar {table}").open()
    
    def add_item(self, table):
        """Adiciona novo item"""
        self.dialog = None
        
        # Criar campos baseados na tabela
        content = MDBoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None, height=dp(200))
        
        if table == "atracoes":
            self.nome_field = MDTextField(hint_text="Nome da Atração", mode="rectangle")
            self.categoria_field = MDTextField(hint_text="Categoria", mode="rectangle")
            self.descricao_field = MDTextField(hint_text="Descrição", mode="rectangle")
            content.add_widget(self.nome_field)
            content.add_widget(self.categoria_field)
            content.add_widget(self.descricao_field)
        
        elif table == "eventos":
            self.nome_field = MDTextField(hint_text="Nome do Evento", mode="rectangle")
            self.categoria_field = MDTextField(hint_text="Categoria", mode="rectangle")
            self.horario_field = MDTextField(hint_text="Horário", mode="rectangle")
            content.add_widget(self.nome_field)
            content.add_widget(self.categoria_field)
            content.add_widget(self.horario_field)
        
        elif table == "restaurantes":
            self.nome_field = MDTextField(hint_text="Nome do Restaurante", mode="rectangle")
            self.categoria_field = MDTextField(hint_text="Categoria", mode="rectangle")
            self.horario_field = MDTextField(hint_text="Horário de Funcionamento", mode="rectangle")
            content.add_widget(self.nome_field)
            content.add_widget(self.categoria_field)
            content.add_widget(self.horario_field)
        
        elif table == "ingressos":
            self.nome_field = MDTextField(hint_text="Nome do Ingresso", mode="rectangle")
            self.valor_field = MDTextField(hint_text="Valor (R$)", mode="rectangle")
            self.tipo_field = MDTextField(hint_text="Tipo", mode="rectangle")
            content.add_widget(self.nome_field)
            content.add_widget(self.valor_field)
            content.add_widget(self.tipo_field)
        
        elif table == "hoteis":
            self.nome_field = MDTextField(hint_text="Nome do Hotel", mode="rectangle")
            self.categoria_field = MDTextField(hint_text="Categoria", mode="rectangle")
            self.preco_field = MDTextField(hint_text="Preço da Diária (R$)", mode="rectangle")
            content.add_widget(self.nome_field)
            content.add_widget(self.categoria_field)
            content.add_widget(self.preco_field)
        
        else:
            self.nome_field = MDTextField(hint_text="Nome", mode="rectangle")
            content.add_widget(self.nome_field)
        
        self.dialog = MDDialog(
            title=f"Adicionar {table.capitalize()}",
            type="custom",
            content_cls=content,
            buttons=[
                MDFlatButton(text="Cancelar", on_release=lambda x: self.dialog.dismiss()),
                MDRaisedButton(text="Salvar", on_release=lambda x: self.save_new_item(table))
            ],
        )
        self.dialog.open()
    
    def save_new_item(self, table):
        """Salva novo item no banco"""
        cur = self.conn.cursor()
        
        try:
            if table == "atracoes":
                cur.execute("""
                    INSERT INTO atracoes (nome, categoria, descricao, tempo_espera, status, altura_minima)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (self.nome_field.text, self.categoria_field.text, self.descricao_field.text, 15, 'ativo', 1.0))
            
            elif table == "eventos":
                cur.execute("""
                    INSERT INTO shows_eventos (nome, categoria, horario, local, ativo)
                    VALUES (?, ?, ?, ?, ?)
                """, (self.nome_field.text, self.categoria_field.text, self.horario_field.text, "Teatro Principal", 1))
            
            elif table == "restaurantes":
                cur.execute("""
                    INSERT INTO locais_parque (nome, tipo, categoria, horario_funcionamento, ativo)
                    VALUES (?, ?, ?, ?, ?)
                """, (self.nome_field.text, "restaurante", self.categoria_field.text, self.horario_field.text, 1))
            
            elif table == "ingressos":
                valor = float(self.valor_field.text) if self.valor_field.text else 0.0
                cur.execute("""
                    INSERT INTO tipos_ingressos (nome, valor, tipo, ativo)
                    VALUES (?, ?, ?, ?)
                """, (self.nome_field.text, valor, self.tipo_field.text, 1))
            
            elif table == "hoteis":
                preco = float(self.preco_field.text) if self.preco_field.text else 0.0
                cur.execute("""
                    INSERT INTO hoteis (nome, categoria, preco_medio, ativo)
                    VALUES (?, ?, ?, ?)
                """, (self.nome_field.text, self.categoria_field.text, preco, 1))
            
            self.conn.commit()
            self.dialog.dismiss()
            self.load_items(table)
            Snackbar(text=f"{table.capitalize()} adicionado com sucesso!").open()
            
        except Exception as e:
            print(f"Erro ao salvar: {e}")
            Snackbar(text=f"Erro ao salvar: {e}").open()
    
    def edit_item(self, table, item_id, nome):
        """Edita/exclui item"""
        self.dialog = None
        
        content = MDBoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None, height=dp(100))
        
        self.edit_name = MDTextField(text=nome, mode="rectangle")
        content.add_widget(self.edit_name)
        
        self.dialog = MDDialog(
            title="Editar/Excluir",
            type="custom",
            content_cls=content,
            buttons=[
                MDFlatButton(
                    text="Excluir", 
                    theme_text_color="Custom",
                    text_color=[1, 0, 0, 1],
                    on_release=lambda x: self.delete_item(table, item_id)
                ),
                MDFlatButton(text="Cancelar", on_release=lambda x: self.dialog.dismiss()),
                MDRaisedButton(text="Salvar", on_release=lambda x: self.update_item(table, item_id))
            ],
        )
        self.dialog.open()
    
    def update_item(self, table, item_id):
        """Atualiza item"""
        cur = self.conn.cursor()
        
        try:
            if table == "atracoes":
                cur.execute("UPDATE atracoes SET nome=? WHERE id=?", (self.edit_name.text, item_id))
            elif table == "eventos":
                cur.execute("UPDATE shows_eventos SET nome=? WHERE id=?", (self.edit_name.text, item_id))
            elif table == "restaurantes":
                cur.execute("UPDATE locais_parque SET nome=? WHERE id=?", (self.edit_name.text, item_id))
            elif table == "ingressos":
                cur.execute("UPDATE tipos_ingressos SET nome=? WHERE id=?", (self.edit_name.text, item_id))
            elif table == "hoteis":
                cur.execute("UPDATE hoteis SET nome=? WHERE id=?", (self.edit_name.text, item_id))
            elif table == "usuarios":
                cur.execute("UPDATE usuarios SET nome=? WHERE id=?", (self.edit_name.text, item_id))
            
            self.conn.commit()
            self.dialog.dismiss()
            self.load_items(table)
            Snackbar(text="Item atualizado com sucesso!").open()
            
        except Exception as e:
            print(f"Erro ao atualizar: {e}")
            Snackbar(text=f"Erro ao atualizar: {e}").open()
    
    def delete_item(self, table, item_id):
        """Exclui item"""
        cur = self.conn.cursor()
        
        try:
            if table == "atracoes":
                cur.execute("UPDATE atracoes SET status='inativo' WHERE id=?", (item_id,))
            elif table == "eventos":
                cur.execute("UPDATE shows_eventos SET ativo=0 WHERE id=?", (item_id,))
            elif table == "restaurantes":
                cur.execute("UPDATE locais_parque SET ativo=0 WHERE id=?", (item_id,))
            elif table == "ingressos":
                cur.execute("UPDATE tipos_ingressos SET ativo=0 WHERE id=?", (item_id,))
            elif table == "hoteis":
                cur.execute("UPDATE hoteis SET ativo=0 WHERE id=?", (item_id,))
            elif table == "usuarios":
                cur.execute("DELETE FROM usuarios WHERE id=?", (item_id,))
            
            self.conn.commit()
            self.dialog.dismiss()
            self.load_items(table)
            Snackbar(text="Item excluído com sucesso!").open()
            
        except Exception as e:
            print(f"Erro ao excluir: {e}")
            Snackbar(text=f"Erro ao excluir: {e}").open()
    
    def go_back(self):
        """Volta para o dashboard"""
        self.root.current = "dashboard"


if __name__ == "__main__":
    AdminPanelApp().run()
    
    # ==================== FUNCIONALIDADES AVANÇADAS ====================
    
    def start_auto_refresh(self):
        """Inicia atualização automática das métricas"""
        if self.auto_refresh_event:
            self.auto_refresh_event.cancel()
        
        # Atualizar a cada 30 segundos
        self.auto_refresh_event = Clock.schedule_interval(
            lambda dt: self.update_dashboard_metrics(), 30
        )
    
    def refresh_dashboard(self):
        """Atualiza dashboard manualmente"""
        self.update_dashboard_metrics()
        Snackbar(text="Dashboard atualizado!").open()
    
    def quick_add(self, table):
        """Ação rápida para adicionar item"""
        self.open_manage(table)
        Clock.schedule_once(lambda dt: self.add_item(table), 0.5)
    
    def show_reports(self):
        """Mostra relatórios do sistema"""
        try:
            cur = self.conn.cursor()
            
            # Relatório básico
            cur.execute("SELECT COUNT(*) FROM usuarios")
            total_users = cur.fetchone()[0]
            
            cur.execute("SELECT COUNT(*) FROM atracoes WHERE status = 'ativo'")
            total_atracoes = cur.fetchone()[0]
            
            cur.execute("SELECT COUNT(*) FROM shows_eventos WHERE ativo = 1")
            total_eventos = cur.fetchone()[0]
            
            report_text = f"""
📊 RELATÓRIO GERAL - INFINITY PARK

👥 Usuários Cadastrados: {total_users}
🎢 Atrações Ativas: {total_atracoes}
🎭 Eventos Programados: {total_eventos}

📅 Gerado em: {datetime.now().strftime('%d/%m/%Y às %H:%M')}
            """
            
            dialog = MDDialog(
                title="📊 Relatório do Sistema",
                text=report_text,
                buttons=[
                    MDFlatButton(text="Fechar", on_release=lambda x: dialog.dismiss())
                ]
            )
            dialog.open()
            
        except Exception as e:
            Snackbar(text=f"Erro ao gerar relatório: {e}").open()
    
    def filter_items(self, table, search_text):
        """Filtra itens em tempo real"""
        if not search_text:
            self.load_items(table)
            return
        
        screen = self.root.get_screen("manage")
        screen.ids.item_list.clear_widgets()
        
        cur = self.conn.cursor()
        
        try:
            if table == "atracoes":
                cur.execute("""
                    SELECT id, nome, categoria, status 
                    FROM atracoes 
                    WHERE nome LIKE ? OR categoria LIKE ?
                    ORDER BY nome
                """, (f"%{search_text}%", f"%{search_text}%"))
                
                for row in cur.fetchall():
                    item = TwoLineListItem(
                        text=row[1],
                        secondary_text=f"Categoria: {row[2]} | Status: {row[3]}",
                        on_release=lambda x, r=row: self.show_item_details(table, r[0], r[1])
                    )
                    screen.ids.item_list.add_widget(item)
            
            elif table == "eventos":
                cur.execute("""
                    SELECT id, nome, categoria, horario 
                    FROM shows_eventos 
                    WHERE ativo = 1 AND (nome LIKE ? OR categoria LIKE ?)
                    ORDER BY nome
                """, (f"%{search_text}%", f"%{search_text}%"))
                
                for row in cur.fetchall():
                    item = TwoLineListItem(
                        text=row[1],
                        secondary_text=f"Categoria: {row[2]} | Horário: {row[3]}",
                        on_release=lambda x, r=row: self.show_item_details(table, r[0], r[1])
                    )
                    screen.ids.item_list.add_widget(item)
            
            # Adicionar outros filtros conforme necessário
            
        except Exception as e:
            print(f"Erro ao filtrar {table}: {e}")
    
    def show_filters(self, table):
        """Mostra opções de filtro"""
        Snackbar(text="Filtros avançados em desenvolvimento").open()
    
    def show_sort_options(self, table):
        """Mostra opções de ordenação"""
        Snackbar(text="Opções de ordenação em desenvolvimento").open()
    
    def show_item_details(self, table, item_id, item_name):
        """Mostra detalhes completos do item"""
        try:
            detail_screen = self.root.get_screen("detail")
            detail_screen.table = table
            detail_screen.item_id = item_id
            
            # Carregar dados completos do item
            cur = self.conn.cursor()
            
            if table == "atracoes":
                cur.execute("""
                    SELECT * FROM atracoes WHERE id = ?
                """, (item_id,))
                row = cur.fetchone()
                if row:
                    detail_screen.item_data = {
                        'id': row[0],
                        'nome': row[1],
                        'descricao': row[2],
                        'tempo_espera': row[3],
                        'status': row[4],
                        'altura_minima': row[5],
                        'altura_atracao': row[6],
                        'categoria': row[7],
                        'localizacao': row[8]
                    }
            
            elif table == "eventos":
                cur.execute("""
                    SELECT * FROM shows_eventos WHERE id = ?
                """, (item_id,))
                row = cur.fetchone()
                if row:
                    detail_screen.item_data = {
                        'id': row[0],
                        'nome': row[1],
                        'categoria': row[2],
                        'horario': row[3],
                        'local': row[4],
                        'descricao': row[5],
                        'preco': row[7],
                        'duracao': row[8],
                        'classificacao': row[9]
                    }
            
            self.load_detail_screen(detail_screen)
            self.root.current = "detail"
            
        except Exception as e:
            print(f"Erro ao carregar detalhes: {e}")
            Snackbar(text="Erro ao carregar detalhes").open()
    
    def load_detail_screen(self, screen):
        """Carrega a tela de detalhes com os dados"""
        content = screen.ids.detail_content
        content.clear_widgets()
        
        # Título
        title_card = MDCard(
            size_hint_y=None,
            height=dp(80),
            elevation=4,
            radius=[15, 15, 15, 15],
            md_bg_color=[0.95, 0.95, 1, 1]
        )
        
        title_layout = MDBoxLayout(
            orientation="vertical",
            padding=dp(15),
            spacing=dp(5)
        )
        
        title_label = MDLabel(
            text=screen.item_data.get('nome', 'Item'),
            font_style="H6",
            theme_text_color="Primary",
            bold=True
        )
        
        subtitle_label = MDLabel(
            text=f"ID: {screen.item_data.get('id', 'N/A')} | Tabela: {screen.table}",
            font_style="Caption",
            theme_text_color="Secondary"
        )
        
        title_layout.add_widget(title_label)
        title_layout.add_widget(subtitle_label)
        title_card.add_widget(title_layout)
        content.add_widget(title_card)
        
        # Dados detalhados
        for key, value in screen.item_data.items():
            if key != 'id':
                detail_card = MDCard(
                    size_hint_y=None,
                    height=dp(60),
                    elevation=2,
                    radius=[10, 10, 10, 10],
                    md_bg_color=[1, 1, 1, 1]
                )
                
                detail_layout = MDBoxLayout(
                    orientation="horizontal",
                    padding=dp(15),
                    spacing=dp(10)
                )
                
                key_label = MDLabel(
                    text=f"{key.replace('_', ' ').title()}:",
                    font_style="Subtitle2",
                    theme_text_color="Primary",
                    size_hint_x=0.4,
                    bold=True
                )
                
                value_label = MDLabel(
                    text=str(value) if value is not None else "N/A",
                    font_style="Body2",
                    theme_text_color="Secondary",
                    size_hint_x=0.6
                )
                
                detail_layout.add_widget(key_label)
                detail_layout.add_widget(value_label)
                detail_card.add_widget(detail_layout)
                content.add_widget(detail_card)
    
    def edit_current_item(self):
        """Edita o item atual na tela de detalhes"""
        detail_screen = self.root.get_screen("detail")
        self.edit_item(detail_screen.table, detail_screen.item_id, detail_screen.item_data.get('nome', ''))
    
    def delete_current_item(self):
        """Exclui o item atual na tela de detalhes"""
        detail_screen = self.root.get_screen("detail")
        
        # Confirmar exclusão
        dialog = MDDialog(
            title="⚠️ Confirmar Exclusão",
            text=f"Tem certeza que deseja excluir '{detail_screen.item_data.get('nome', 'este item')}'?",
            buttons=[
                MDFlatButton(text="Cancelar", on_release=lambda x: dialog.dismiss()),
                MDRaisedButton(
                    text="Excluir",
                    theme_text_color="Custom",
                    text_color=[1, 1, 1, 1],
                    md_bg_color=[1, 0, 0, 1],
                    on_release=lambda x: self.confirm_delete(detail_screen, dialog)
                )
            ]
        )
        dialog.open()
    
    def confirm_delete(self, detail_screen, dialog):
        """Confirma e executa a exclusão"""
        self.delete_item(detail_screen.table, detail_screen.item_id)
        dialog.dismiss()
        self.go_back()
    
    def go_back(self):
        """Volta para a tela anterior"""
        current_screen = self.root.current
        
        if current_screen == "detail":
            self.root.current = "manage"
        elif current_screen == "manage":
            self.root.current = "dashboard"
        else:
            self.root.current = "dashboard"


if __name__ == "__main__":
    AdminPanelApp().run()