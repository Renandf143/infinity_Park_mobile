#!/usr/bin/env python3
"""
Aplicativo Principal do Painel Administrativo Responsivo - Infinity Park
Sistema completo de gerenciamento adaptado para dispositivos móveis
"""

from kivy.config import Config
from kivy.core.window import Window

# Configuração responsiva - detecta automaticamente o tamanho ideal
import platform

# Configurar tamanho baseado na plataforma
if platform.system() == "Windows":
    # Desktop/Laptop
    Config.set("graphics", "width", "414")   # iPhone 12 Pro Max width
    Config.set("graphics", "height", "896")  # iPhone 12 Pro Max height
    Config.set("graphics", "resizable", True)
    Window.size = (414, 896)
    Window.minimum_width = 320
    Window.minimum_height = 568
else:
    # Mobile/Tablet
    Config.set("graphics", "width", "375")
    Config.set("graphics", "height", "812")
    Config.set("graphics", "resizable", False)
    Window.size = (375, 812)

# Configurações para evitar erro de FBO
Config.set("graphics", "multisamples", "0")
Config.set("graphics", "fbo", "hardware")

from kivymd.app import MDApp
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.clock import Clock

# Importar todas as telas do painel administrativo responsivo
from painel_admin_responsivo import (
    LoginAdminResponsivoScreen,
    DashboardAdminResponsivoScreen,
    GerenciarAtracoesResponsivoScreen,
    EditarAtracaoScreen,
    DatabaseAdminResponsivo,
    ResponsiveLayout
)

# Importar telas extras (adaptadas)
from telas_admin_extras import (
    GerenciarIngressosScreen,
    GerenciarUsuariosScreen,
    ConfiguracoesScreen,
    RelatoriosScreen
)


class PainelAdministrativoResponsivoApp(MDApp):
    """Aplicativo Principal do Painel Administrativo Responsivo"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.admin_logado = None
        self.title = "Painel Admin - Infinity Park"
        
        # Bind para mudanças de tamanho da janela
        Window.bind(on_resize=self.on_window_resize)
    
    def build(self):
        """Constrói a interface do aplicativo"""
        self.theme_cls.theme_style = "Light"
        self.theme_cls.primary_palette = "Blue"
        self.theme_cls.primary_hue = "600"
        self.theme_cls.accent_palette = "Green"
        
        # Configurar cores personalizadas (removido - primary_color é readonly)
        
        # Carregar arquivos KV
        try:
            Builder.load_file('painel_admin_responsivo.kv')
            print("✅ Arquivo KV responsivo carregado")
        except Exception as e:
            print(f"❌ Erro ao carregar KV: {e}")
            return None
        
        # Criar gerenciador de telas
        sm = ScreenManager()
        
        # Adicionar todas as telas responsivas
        sm.add_widget(LoginAdminResponsivoScreen(name="login_admin_responsivo"))
        sm.add_widget(DashboardAdminResponsivoScreen(name="dashboard_admin_responsivo"))
        sm.add_widget(GerenciarAtracoesResponsivoScreen(name="gerenciar_atracoes_responsivo"))
        sm.add_widget(EditarAtracaoScreen(name="editar_atracao"))
        
        # Adicionar telas extras (reutilizadas)
        sm.add_widget(GerenciarIngressosScreen(name="gerenciar_ingressos"))
        sm.add_widget(GerenciarUsuariosScreen(name="gerenciar_usuarios"))
        sm.add_widget(ConfiguracoesScreen(name="configuracoes"))
        sm.add_widget(RelatoriosScreen(name="relatorios"))
        
        # Definir tela inicial
        sm.current = "login_admin_responsivo"
        
        return sm
    
    def on_window_resize(self, window, width, height):
        """Callback para redimensionamento da janela"""
        print(f"🔄 Janela redimensionada: {width}x{height}")
        
        # Determinar tipo de tela
        screen_type = ResponsiveLayout.get_screen_type()
        print(f"📱 Tipo de tela detectado: {screen_type}")
        
        # Agendar reajuste do layout
        Clock.schedule_once(lambda dt: self.reajustar_layouts(), 0.1)
    
    def reajustar_layouts(self):
        """Reajusta todos os layouts responsivos"""
        try:
            root = self.root
            if root and hasattr(root, 'current_screen'):
                current_screen = root.current_screen
                
                # Reajustar layout da tela atual se tiver o método
                if hasattr(current_screen, 'ajustar_layout_responsivo'):
                    current_screen.ajustar_layout_responsivo()
                    print(f"✅ Layout reajustado para: {current_screen.name}")
                
        except Exception as e:
            print(f"❌ Erro ao reajustar layouts: {e}")
    
    def on_start(self):
        """Executado quando o app inicia"""
        print("🚀 Painel Administrativo Responsivo iniciado")
        print(f"📱 Resolução: {Window.width}x{Window.height}")
        print(f"🖥️ Tipo de tela: {ResponsiveLayout.get_screen_type()}")
        print("=" * 50)
        print("📧 Login padrão: admin@infinitypark.com")
        print("🔑 Senha padrão: admin123")
        print("=" * 50)
        
        # Inicializar banco de dados
        try:
            DatabaseAdminResponsivo.inicializar_tabelas_admin()
            print("✅ Banco de dados inicializado")
        except Exception as e:
            print(f"❌ Erro ao inicializar banco: {e}")
        
        # Detectar e configurar para o tipo de dispositivo
        self.configurar_para_dispositivo()
    
    def configurar_para_dispositivo(self):
        """Configura o app baseado no tipo de dispositivo"""
        screen_type = ResponsiveLayout.get_screen_type()
        
        if screen_type == "mobile":
            print("📱 Configuração otimizada para mobile")
            # Configurações específicas para mobile
            self.theme_cls.font_size = "12sp"
            
        elif screen_type == "tablet":
            print("📱 Configuração otimizada para tablet")
            # Configurações específicas para tablet
            self.theme_cls.font_size = "14sp"
            
        else:
            print("🖥️ Configuração otimizada para desktop")
            # Configurações específicas para desktop
            self.theme_cls.font_size = "16sp"
    
    def on_stop(self):
        """Executado quando o app é fechado"""
        print("👋 Painel Administrativo Responsivo encerrado")
    
    def on_pause(self):
        """Executado quando o app é pausado (mobile)"""
        print("⏸️ App pausado")
        return True
    
    def on_resume(self):
        """Executado quando o app é retomado (mobile)"""
        print("▶️ App retomado")


# Adicionar método de inicialização de tabelas se não existir
def inicializar_tabelas_admin():
    """Inicializa as tabelas administrativas"""
    try:
        import sqlite3
        import hashlib
        
        conn = sqlite3.connect("infinity.db")
        cursor = conn.cursor()
        
        # Habilitar foreign keys
        cursor.execute("PRAGMA foreign_keys = ON")
        
        # Tabela de administradores
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS administradores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                senha_hash TEXT NOT NULL,
                nivel_acesso TEXT DEFAULT 'admin',
                ativo BOOLEAN DEFAULT 1,
                ultimo_login DATETIME,
                data_criacao DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Inserir admin padrão se não existir
        cursor.execute("SELECT COUNT(*) FROM administradores")
        if cursor.fetchone()[0] == 0:
            senha_hash = hashlib.sha256("admin123".encode()).hexdigest()
            cursor.execute("""
                INSERT INTO administradores (nome, email, senha_hash, nivel_acesso)
                VALUES (?, ?, ?, ?)
            """, ("Administrador Principal", "admin@infinitypark.com", senha_hash, "super_admin"))
            print("✅ Administrador padrão criado")
        
        conn.commit()
        conn.close()
        print("✅ Tabelas administrativas inicializadas")
        
    except Exception as e:
        print(f"❌ Erro ao inicializar tabelas: {e}")

# Adicionar método à classe se não existir
if not hasattr(DatabaseAdminResponsivo, 'inicializar_tabelas_admin'):
    DatabaseAdminResponsivo.inicializar_tabelas_admin = staticmethod(inicializar_tabelas_admin)


if __name__ == "__main__":
    # Executar o aplicativo responsivo
    try:
        app = PainelAdministrativoResponsivoApp()
        app.run()
    except Exception as e:
        print(f"❌ Erro ao executar aplicativo: {e}")
        import traceback
        traceback.print_exc()