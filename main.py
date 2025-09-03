# Configurações iniciais - DEVEM vir antes de qualquer importação do Kivy
import os
import sys

# Adicionar configurações de compatibilidade
try:
    from config_app import inicializar_configuracoes, get_database_path, verificar_arquivo_existe
    if not inicializar_configuracoes():
        print("❌ Erro na inicialização. Verifique as dependências.")
        sys.exit(1)
except ImportError:
    print("⚠️ Arquivo config_app.py não encontrado. Continuando sem configurações avançadas...")

from kivy.config import Config
from kivy.core.window import Window

# Configuração da tela - mais flexível para diferentes computadores
try:
    Config.set("graphics", "width", "375")
    Config.set("graphics", "height", "812")
    Config.set("graphics", "resizable", True)  # Permitir redimensionamento
    
    # Configurações para evitar erro de FBO
    Config.set("graphics", "multisamples", "0")
    Config.set("graphics", "fbo", "force-hardware")
    
    # Configurações adicionais para compatibilidade
    Config.set("input", "mouse", "mouse,multitouch_on_demand")
    
    # Configuração adicional para mobile/desktop
    Window.size = (375, 812)
    Window.minimum_width = 320
    Window.minimum_height = 568
except Exception as e:
    print(f"⚠️ Aviso na configuração da janela: {e}")

# Importações básicas com tratamento de erro
try:
    from kivy.clock import Clock
    from kivy.uix.scrollview import ScrollView
    from kivymd.app import MDApp
    from kivy.lang import Builder
    from kivy.uix.screenmanager import ScreenManager, Screen
    from kivy.uix.video import Video
    from kivy.uix.image import Image
    from kivymd.uix.fitimage import FitImage
    from kivy.uix.popup import Popup
    import sqlite3
    import hashlib
    import re
    import random
    from datetime import datetime
    from kivymd.uix.list import TwoLineListItem, ThreeLineListItem
    from kivymd.uix.dialog import MDDialog
    from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDIconButton
    from kivymd.uix.textfield import MDTextField
    from kivymd.uix.boxlayout import MDBoxLayout
    from kivymd.uix.label import MDLabel
    from kivymd.uix.snackbar import Snackbar
    from kivymd.uix.card import MDCard
    from kivy.metrics import dp
except ImportError as e:
    print(f"❌ Erro ao importar dependências básicas: {e}")
    print("Execute: pip install kivy kivymd")
    sys.exit(1)

# Importar sistemas com tratamento de erro
try:
    from sistema_ingressos import (
        SelecaoIngressosScreen,
        DetalhesIngressoScreen,
        PagamentoIngressoScreen,
        ConfirmacaoCompraScreen,
        MeusIngressosScreen,
        DatabaseIngressos,
    )
    SISTEMA_INGRESSOS_DISPONIVEL = True
except ImportError as e:
    print(f"⚠️ Sistema de ingressos não disponível: {e}")
    SISTEMA_INGRESSOS_DISPONIVEL = False

try:
    from sistema_hoteis import (
        ListaHoteisScreen,
        DetalhesHotelScreen,
        ReservaHotelScreen,
        PagamentoHotelScreen,
        ConfirmacaoReservaScreen,
        DatabaseHoteis,
    )
    SISTEMA_HOTEIS_DISPONIVEL = True
except ImportError as e:
    print(f"⚠️ Sistema de hotéis não disponível: {e}")
    SISTEMA_HOTEIS_DISPONIVEL = False

# Importações para mapas com tratamento robusto
try:
    from kivy_garden.mapview import MapView, MapMarker
    MAPVIEW_AVAILABLE = True
    print("✅ MapView disponível")
except ImportError:
    MAPVIEW_AVAILABLE = False
    print("⚠️ kivy-garden.mapview não está instalado.")
    print("Para instalar: pip install kivy-garden.mapview")
    
    # Criar classes mock para evitar erros
    class MapView:
        def __init__(self, **kwargs):
            pass
    
    class MapMarker:
        def __init__(self, **kwargs):
            pass


# Função para hash de senhas
def hash_senha(senha):
    return hashlib.sha256(senha.encode()).hexdigest()


# Função para criar popup de atrações no mapa
def criar_popup_atracao(atracao_data, tela_mapa):
    """Cria um popup com informações da atração"""
    try:
        from kivymd.uix.dialog import MDDialog
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.label import MDLabel
        from kivymd.uix.button import MDRaisedButton, MDFlatButton
        from kivymd.uix.card import MDCard
        from kivymd.uix.fitimage import FitImage
        from kivy.metrics import dp

        # Layout principal
        main_layout = MDBoxLayout(
            orientation="vertical", spacing=dp(15), size_hint_y=None, height=dp(300)
        )

        # Card com informações básicas
        info_card = MDCard(
            size_hint_y=None,
            height=dp(150),
            elevation=2,
            radius=[10, 10, 10, 10],
            md_bg_color=[0.95, 0.95, 0.95, 1],
        )

        info_layout = MDBoxLayout(
            orientation="vertical",
            padding=[dp(15), dp(15), dp(15), dp(15)],
            spacing=dp(8),
        )

        # Nome da atração
        nome_label = MDLabel(
            text=atracao_data.get("nome", "Atração"),
            font_size=dp(18),
            bold=True,
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(25),
        )
        info_layout.add_widget(nome_label)

        # Categoria
        categoria_label = MDLabel(
            text=f"Categoria: {atracao_data.get('categoria', 'N/A')}",
            font_size=dp(14),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(20),
        )
        info_layout.add_widget(categoria_label)

        # Tempo de espera
        tempo_label = MDLabel(
            text=f"⏱️ Tempo de espera: {atracao_data.get('tempo_espera', 15)} min",
            font_size=dp(14),
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(20),
        )
        info_layout.add_widget(tempo_label)

        # Altura mínima
        altura_label = MDLabel(
            text=f"📏 Altura mínima: {atracao_data.get('altura_minima', 1.0):.2f}m",
            font_size=dp(14),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(20),
        )
        info_layout.add_widget(altura_label)

        # Descrição
        desc_label = MDLabel(
            text=atracao_data.get("descricao", "Atração emocionante do parque"),
            font_size=dp(12),
            theme_text_color="Secondary",
            text_size=(None, None),
            halign="left",
        )
        info_layout.add_widget(desc_label)

        info_card.add_widget(info_layout)
        main_layout.add_widget(info_card)

        # Botões de ação
        botoes_layout = MDBoxLayout(
            orientation="horizontal", spacing=dp(10), size_hint_y=None, height=dp(50)
        )

        def ir_para_detalhes(*args):
            dialog.dismiss()
            if tela_mapa and hasattr(tela_mapa, "manager"):
                MeuApp.atracao_selecionada = atracao_data
                tela_detalhes = tela_mapa.manager.get_screen("detalhes_atracao")
                tela_detalhes.carregar_atracao(atracao_data)
                tela_mapa.manager.current = "detalhes_atracao"

        def mostrar_rota(*args):
            dialog.dismiss()
            if tela_mapa:
                tela_mapa.local_selecionado = atracao_data
                tela_mapa.mostrar_rota()

        btn_detalhes = MDRaisedButton(
            text="Ver Detalhes",
            md_bg_color=[0.13, 0.45, 0.85, 1],
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1],
            size_hint_x=0.5,
            on_release=ir_para_detalhes,
        )
        botoes_layout.add_widget(btn_detalhes)

        btn_rota = MDRaisedButton(
            text="Como Chegar",
            md_bg_color=[0.2, 0.7, 0.3, 1],
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1],
            size_hint_x=0.5,
            on_release=mostrar_rota,
        )
        botoes_layout.add_widget(btn_rota)

        main_layout.add_widget(botoes_layout)

        # Criar dialog
        dialog = MDDialog(
            title=atracao_data.get("nome", "Atração"),
            type="custom",
            content_cls=main_layout,
            buttons=[
                MDFlatButton(
                    text="FECHAR",
                    theme_text_color="Custom",
                    text_color=[0.5, 0.5, 0.5, 1],
                    on_release=lambda x: dialog.dismiss(),
                )
            ],
        )

        return dialog

    except Exception as e:
        print(f"❌ Erro ao criar popup de atração: {e}")
        return None


# Classe utilitária para gerenciar banco de dados
class DatabaseManager:
    """Gerenciador de conexões e operações do banco de dados"""

    @staticmethod
    def get_connection():
        """Retorna uma conexão com o banco de dados"""
        return sqlite3.connect("infinity.db")

    @staticmethod
    def execute_query(query, params=None, fetch=False):
        """Executa uma query e retorna o resultado se necessário"""
        try:
            conn = DatabaseManager.get_connection()
            cursor = conn.cursor()

            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)

            if fetch:
                result = cursor.fetchall()
            else:
                result = cursor.rowcount

            conn.commit()
            conn.close()
            return result
        except sqlite3.Error as e:
            print(f"Erro no banco de dados: {e}")
            return None

    @staticmethod
    def execute_many(query, params_list):
        """Executa múltiplas queries com diferentes parâmetros"""
        try:
            conn = DatabaseManager.get_connection()
            cursor = conn.cursor()
            cursor.executemany(query, params_list)
            conn.commit()
            conn.close()
            return True
        except sqlite3.Error as e:
            print(f"Erro no banco de dados: {e}")
            return False


# Função para inicializar o banco de dados
def inicializar_banco():
    """Inicializa o banco de dados com todas as tabelas e dados iniciais"""
    try:
        conn = sqlite3.connect("infinity.db")
        cursor = conn.cursor()

        # Habilitar foreign keys
        cursor.execute("PRAGMA foreign_keys = ON")

        # Tabela de usuários
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                senha TEXT NOT NULL,
                data_cadastro DATETIME DEFAULT CURRENT_TIMESTAMP,
                telefone TEXT,
                tipo_usuario TEXT DEFAULT 'cliente'
            )
        """
        )

        # Tabela de atrações
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS atracoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                descricao TEXT,
                tempo_espera INTEGER,
                status TEXT DEFAULT 'ativo',
                altura_minima REAL,
                altura_atracao REAL,
                categoria TEXT,
                localizacao TEXT,
                imagem_path TEXT
            )
        """
        )

        # Tabela de tipos de ingressos
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS tipos_ingressos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                descricao TEXT,
                valor REAL NOT NULL,
                tipo TEXT NOT NULL,
                beneficios TEXT,
                ativo BOOLEAN DEFAULT 1
            )
        """
        )

        # Tabela de favoritos
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS favoritos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER,
                atracao_nome TEXT,
                data_adicao DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (usuario_id) REFERENCES usuarios (id),
                UNIQUE(usuario_id, atracao_nome)
            )
        """
        )

        # Tabela de shows e eventos
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS shows_eventos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                categoria TEXT NOT NULL,
                horario TEXT NOT NULL,
                local TEXT NOT NULL,
                descricao TEXT,
                imagem_path TEXT,
                preco TEXT,
                duracao TEXT,
                classificacao TEXT,
                periodo TEXT,
                destaque BOOLEAN DEFAULT 0,
                ativo BOOLEAN DEFAULT 1,
                data_criacao DATETIME DEFAULT CURRENT_TIMESTAMP,
                data_atualizacao DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """
        )

        # Tabela de zonas interativas do mapa
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS zonas_mapa (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                tipo TEXT NOT NULL,
                categoria TEXT,
                descricao TEXT,
                coordenada_x REAL,
                coordenada_y REAL,
                largura REAL,
                altura REAL,
                ativo BOOLEAN DEFAULT 1,
                dados_extras TEXT,
                data_criacao DATETIME DEFAULT CURRENT_TIMESTAMP,
                data_atualizacao DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """
        )

        # Tabela de locais do parque (restaurantes, lojas, serviços)
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS locais_parque (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                tipo TEXT NOT NULL,
                categoria TEXT,
                descricao TEXT,
                horario_funcionamento TEXT,
                telefone TEXT,
                email TEXT,
                capacidade INTEGER,
                acessibilidade BOOLEAN DEFAULT 0,
                imagem_path TEXT,
                ativo BOOLEAN DEFAULT 1,
                data_criacao DATETIME DEFAULT CURRENT_TIMESTAMP,
                data_atualizacao DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """
        )

        # Tabela de filtros do mapa
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS filtros_mapa (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER,
                filtros_ativos TEXT,
                data_atualizacao DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
            )
        """
        )

        # Inserir dados iniciais das zonas interativas se necessário
        cursor.execute("SELECT COUNT(*) FROM zonas_mapa")
        if cursor.fetchone()[0] == 0:
            zonas_iniciais = [
                (
                    "Montanha Infinita",
                    "atracao",
                    "Radical",
                    "Montanha-russa com loops e quedas vertiginosas",
                    0.65,
                    0.75,
                    60,
                    60,
                    1,
                    '{"tempo_espera": 25, "altura_minima": 1.45}',
                ),
                (
                    "Cascata Azul",
                    "atracao",
                    "Aquático",
                    "Tobogã aquático emocionante",
                    0.3,
                    0.6,
                    50,
                    50,
                    1,
                    '{"tempo_espera": 18, "altura_minima": 1.10}',
                ),
                (
                    "Carrossel Mágico",
                    "atracao",
                    "Família",
                    "Carrossel clássico para toda a família",
                    0.5,
                    0.4,
                    45,
                    45,
                    1,
                    '{"tempo_espera": 10, "altura_minima": 0.90}',
                ),
                (
                    "Restaurante Principal",
                    "restaurante",
                    "Alimentação",
                    "Restaurante com pratos variados",
                    0.4,
                    0.5,
                    40,
                    40,
                    1,
                    '{"horario": "09:00-20:00", "capacidade": 150}',
                ),
                (
                    "Loja de Souvenirs",
                    "loja",
                    "Compras",
                    "Lembranças e produtos exclusivos",
                    0.7,
                    0.3,
                    35,
                    35,
                    1,
                    '{"horario": "09:00-19:00"}',
                ),
                (
                    "Banheiros Zona Central",
                    "banheiro",
                    "Serviços",
                    "Banheiros limpos e acessíveis",
                    0.2,
                    0.3,
                    30,
                    30,
                    1,
                    '{"acessibilidade": true}',
                ),
                (
                    "Primeiros Socorros",
                    "primeiros_socorros",
                    "Emergência",
                    "Atendimento médico de emergência",
                    0.8,
                    0.2,
                    30,
                    30,
                    1,
                    '{"telefone": "(11) 9999-9999", "24h": true}',
                ),
            ]
            cursor.executemany(
                """
                INSERT INTO zonas_mapa (nome, tipo, categoria, descricao, coordenada_x, coordenada_y, largura, altura, ativo, dados_extras)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                zonas_iniciais,
            )

        # Inserir dados iniciais dos locais do parque se necessário
        cursor.execute("SELECT COUNT(*) FROM locais_parque")
        if cursor.fetchone()[0] == 0:
            locais_iniciais = [
                (
                    "Restaurante Principal",
                    "restaurante",
                    "Alimentação",
                    "Restaurante com pratos variados e ambiente familiar",
                    "09:00 - 20:00",
                    "(11) 1234-5678",
                    "restaurante@infinitypark.com",
                    150,
                    1,
                    "assets/imagens/restaurante_principal.png",
                    1,
                ),
                (
                    "Pizzaria do Parque",
                    "restaurante",
                    "Alimentação",
                    "Pizzas artesanais e massas",
                    "11:00 - 22:00",
                    "(11) 1234-5679",
                    "pizzaria@infinitypark.com",
                    80,
                    1,
                    "assets/imagens/pizzaria.png",
                    1,
                ),
                (
                    "Lanchonete Express",
                    "restaurante",
                    "Alimentação",
                    "Lanches rápidos e bebidas",
                    "08:00 - 21:00",
                    "(11) 1234-5680",
                    "lanchonete@infinitypark.com",
                    50,
                    1,
                    "assets/imagens/lanchonete.png",
                    1,
                ),
                (
                    "Loja de Souvenirs Central",
                    "loja",
                    "Compras",
                    "Lembranças e produtos exclusivos do parque",
                    "09:00 - 19:00",
                    "(11) 1234-5681",
                    "loja@infinitypark.com",
                    30,
                    1,
                    "assets/imagens/loja_souvenirs.png",
                    1,
                ),
                (
                    "Loja de Brinquedos",
                    "loja",
                    "Compras",
                    "Brinquedos e jogos para crianças",
                    "09:00 - 18:00",
                    "(11) 1234-5682",
                    "brinquedos@infinitypark.com",
                    25,
                    1,
                    "assets/imagens/loja_brinquedos.png",
                    1,
                ),
                (
                    "Banheiros Zona Norte",
                    "banheiro",
                    "Serviços",
                    "Banheiros com fraldário",
                    "24 horas",
                    None,
                    None,
                    20,
                    1,
                    None,
                    1,
                ),
                (
                    "Banheiros Zona Sul",
                    "banheiro",
                    "Serviços",
                    "Banheiros acessíveis",
                    "24 horas",
                    None,
                    None,
                    20,
                    1,
                    None,
                    1,
                ),
                (
                    "Primeiros Socorros Central",
                    "primeiros_socorros",
                    "Emergência",
                    "Atendimento médico 24h",
                    "24 horas",
                    "(11) 9999-9999",
                    "emergencia@infinitypark.com",
                    10,
                    1,
                    None,
                    1,
                ),
                (
                    "Posto de Informações",
                    "informacao",
                    "Serviços",
                    "Informações e orientações aos visitantes",
                    "08:00 - 20:00",
                    "(11) 1234-5683",
                    "info@infinitypark.com",
                    5,
                    1,
                    None,
                    1,
                ),
            ]
            cursor.executemany(
                """
                INSERT INTO locais_parque (nome, tipo, categoria, descricao, horario_funcionamento, telefone, email, capacidade, acessibilidade, imagem_path, ativo)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                locais_iniciais,
            )

        # Inserir dados iniciais de shows se necessário
        cursor.execute("SELECT COUNT(*) FROM shows_eventos")
        if cursor.fetchone()[0] == 0:
            shows_iniciais = [
                (
                    "Circo Mágico Infinity",
                    "Circo",
                    "Hoje, 15:30 - 16:30",
                    "Teatro Principal",
                    "Espetáculo circense com acrobacias aéreas, malabarismo e números de magia que encantam toda a família.",
                    "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina de shows e eventos/circo magico infinity.png",
                    "Grátis",
                    "60 min",
                    "Livre",
                    "Hoje",
                    1,
                    1,
                ),
                (
                    "Show das Águas Dançantes",
                    "Aquático",
                    "Hoje, 18:00 - 18:30",
                    "Lagoa Central",
                    "Impressionante show de águas dançantes com jatos sincronizados, luzes coloridas e trilha sonora emocionante.",
                    "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina de shows e eventos/show das afuas dancantes.png",
                    "Grátis",
                    "30 min",
                    "Livre",
                    "Hoje",
                    1,
                    1,
                ),
                (
                    "Concerto Rock Infinity",
                    "Musical",
                    "Hoje, 20:00 - 22:00",
                    "Palco ao Ar Livre",
                    "Concerto de rock com bandas locais e nacionais, proporcionando uma noite inesquecível de música e energia.",
                    "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina de shows e eventos/concerto rock infinity.png",
                    "R$ 45,00",
                    "120 min",
                    "12 anos",
                    "Hoje",
                    0,
                    1,
                ),
                (
                    "Aventura dos Pequenos",
                    "Infantil",
                    "Hoje, 14:00 - 14:45",
                    "Área Infantil",
                    "Show interativo especialmente criado para crianças, com personagens animados, músicas e brincadeiras educativas.",
                    "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina de shows e eventos/aventura dos peguenos.png",
                    "Grátis",
                    "45 min",
                    "Livre",
                    "Hoje",
                    0,
                    1,
                ),
                (
                    "Festival de Verão",
                    "Musical",
                    "Amanhã, 19:00 - 23:00",
                    "Praça Central",
                    "Grande festival com múltiplas atrações musicais, food trucks e atividades para toda a família.",
                    "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina principal/Musical Magico.png",
                    "R$ 35,00",
                    "240 min",
                    "Livre",
                    "Amanhã",
                    0,
                    1,
                ),
                (
                    "Noite de Comédia",
                    "Comédia",
                    "Esta Semana, 21:00 - 22:30",
                    "Teatro Secundário",
                    "Stand-up comedy com os melhores humoristas da região, garantindo muitas risadas para o público adulto.",
                    "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina principal/Musical Magico.png",
                    "R$ 25,00",
                    "90 min",
                    "16 anos",
                    "Esta Semana",
                    0,
                    1,
                ),
            ]
            cursor.executemany(
                """
                INSERT INTO shows_eventos (nome, categoria, horario, local, descricao, imagem_path, preco, duracao, classificacao, periodo, destaque, ativo)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                shows_iniciais,
            )

        # Inserir dados iniciais das atrações se necessário
        cursor.execute("SELECT COUNT(*) FROM atracoes")
        if cursor.fetchone()[0] == 0:
            atracoes_iniciais = [
                (
                    "Montanha Infinita",
                    "Montanha-russa com loops e quedas vertiginosas que desafiam a gravidade",
                    25,
                    "ativo",
                    1.45,
                    65.0,
                    "Radical",
                    "Zona Radical",
                    "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/montanha infinita.png",
                ),
                (
                    "Torre Infinita",
                    "Torre de queda livre com 80 metros de altura e vista panorâmica",
                    20,
                    "ativo",
                    1.40,
                    80.0,
                    "Radical",
                    "Zona Aventura",
                    "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/torre infinita.png",
                ),
                (
                    "Tsunami Tropical",
                    "Simulador de tsunami com ondas artificiais e efeitos especiais",
                    30,
                    "ativo",
                    1.30,
                    25.0,
                    "Aquático",
                    "Zona Aquática",
                    "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/tsunami tropical.png",
                ),
                (
                    "Rio Aventura",
                    "Descida de corredeiras em botes infláveis",
                    18,
                    "ativo",
                    1.10,
                    15.0,
                    "Aquático",
                    "Zona Aquática",
                    "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/rio_aventura_1.099Z.png",
                ),
                (
                    "Carrossel Encantado",
                    "Carrossel clássico com cavalos mágicos para toda a família",
                    10,
                    "ativo",
                    0.90,
                    8.0,
                    "Família",
                    "Zona Família",
                    "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/carroceu encantado.png",
                ),
                (
                    "Roda Gigante Infinity",
                    "Roda gigante com 50 metros de altura e cabines climatizadas",
                    15,
                    "ativo",
                    1.00,
                    50.0,
                    "Família",
                    "Zona Central",
                    "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/roda_gigante.405Z.png",
                ),
            ]
            cursor.executemany(
                """
                INSERT INTO atracoes (nome, descricao, tempo_espera, status, altura_minima, altura_atracao, categoria, localizacao, imagem_path)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                atracoes_iniciais,
            )

        # Inserir dados iniciais se necessário
        cursor.execute("SELECT COUNT(*) FROM tipos_ingressos")
        if cursor.fetchone()[0] == 0:
            tipos_ingressos = [
                (
                    "Ingresso Diário",
                    "Acesso a todas as atrações por um dia inteiro.",
                    89.90,
                    "diario",
                    "Acesso completo",
                    1,
                ),
                (
                    "Passe Anual",
                    "Acesso ilimitado por 12 meses.",
                    499.90,
                    "anual",
                    "Acesso ilimitado",
                    1,
                ),
                (
                    "Ingresso VIP",
                    "Acesso prioritário em todas as atrações.",
                    149.90,
                    "vip",
                    "Acesso prioritário",
                    1,
                ),
            ]
            cursor.executemany(
                """
                INSERT INTO tipos_ingressos (nome, descricao, valor, tipo, beneficios, ativo)
                VALUES (?, ?, ?, ?, ?, ?)
            """,
                tipos_ingressos,
            )

        # Criar índices para melhorar performance
        indices = [
            "CREATE INDEX IF NOT EXISTS idx_usuarios_email ON usuarios(email)",
            "CREATE INDEX IF NOT EXISTS idx_favoritos_usuario ON favoritos(usuario_id)",
        ]

        for indice in indices:
            cursor.execute(indice)

        conn.commit()
        conn.close()
        print("✅ Banco de dados inicializado com sucesso")

    except sqlite3.Error as e:
        print(f"❌ Erro ao inicializar banco de dados: {e}")
        if "conn" in locals():
            conn.close()
        raise


# Função para adicionar uma nova atração
def adicionar_atracao(
    nome,
    descricao,
    categoria,
    tempo_espera,
    altura_min,
    altura_atracao,
    localizacao,
    imagem,
):
    """Adiciona uma nova atração ao banco de dados"""
    try:
        conn = sqlite3.connect("infinity.db")
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO atracoes 
            (nome, descricao, categoria, tempo_espera, altura_minima, altura_atracao, localizacao, imagem_path)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                nome,
                descricao,
                categoria,
                tempo_espera,
                altura_min,
                altura_atracao,
                localizacao,
                imagem,
            ),
        )
        conn.commit()
        conn.close()
        return True
    except sqlite3.Error as e:
        print(f"Erro ao adicionar atração: {str(e)}")
        return False


# Funções CRUD para Shows e Eventos
def obter_shows():
    """Obtém todos os shows ativos do banco de dados"""
    try:
        conn = sqlite3.connect("infinity.db")
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, nome, categoria, horario, local, descricao, imagem_path, 
                   preco, duracao, classificacao, periodo, destaque
            FROM shows_eventos 
            WHERE ativo = 1
            ORDER BY destaque DESC, nome ASC
        """
        )

        shows = []
        for row in cursor.fetchall():
            show = {
                "id": row[0],
                "nome": row[1],
                "categoria": row[2],
                "horario": row[3],
                "local": row[4],
                "descricao": row[5],
                "imagem": row[6],
                "preco": row[7],
                "duracao": row[8],
                "classificacao": row[9],
                "periodo": row[10],
                "destaque": bool(row[11]),
            }
            shows.append(show)

        conn.close()
        return shows
    except sqlite3.Error as e:
        print(f"❌ Erro ao obter shows: {e}")
        return []


def adicionar_show(
    nome,
    categoria,
    horario,
    local,
    descricao,
    imagem_path,
    preco,
    duracao,
    classificacao,
    periodo,
    destaque=False,
):
    """Adiciona um novo show ao banco de dados"""
    try:
        conn = sqlite3.connect("infinity.db")
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO shows_eventos 
            (nome, categoria, horario, local, descricao, imagem_path, preco, duracao, classificacao, periodo, destaque)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                nome,
                categoria,
                horario,
                local,
                descricao,
                imagem_path,
                preco,
                duracao,
                classificacao,
                periodo,
                destaque,
            ),
        )

        show_id = cursor.lastrowid
        conn.commit()
        conn.close()
        print(f"✅ Show '{nome}' adicionado com sucesso (ID: {show_id})")
        return show_id
    except sqlite3.Error as e:
        print(f"❌ Erro ao adicionar show: {e}")
        return None


def atualizar_show(
    show_id,
    nome,
    categoria,
    horario,
    local,
    descricao,
    imagem_path,
    preco,
    duracao,
    classificacao,
    periodo,
    destaque=False,
):
    """Atualiza um show existente no banco de dados"""
    try:
        conn = sqlite3.connect("infinity.db")
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE shows_eventos 
            SET nome = ?, categoria = ?, horario = ?, local = ?, descricao = ?, 
                imagem_path = ?, preco = ?, duracao = ?, classificacao = ?, 
                periodo = ?, destaque = ?, data_atualizacao = CURRENT_TIMESTAMP
            WHERE id = ? AND ativo = 1
        """,
            (
                nome,
                categoria,
                horario,
                local,
                descricao,
                imagem_path,
                preco,
                duracao,
                classificacao,
                periodo,
                destaque,
                show_id,
            ),
        )

        if cursor.rowcount > 0:
            conn.commit()
            conn.close()
            print(f"✅ Show ID {show_id} atualizado com sucesso")
            return True
        else:
            conn.close()
            print(f"❌ Show ID {show_id} não encontrado")
            return False
    except sqlite3.Error as e:
        print(f"❌ Erro ao atualizar show: {e}")
        return False


def remover_show(show_id):
    """Remove um show do banco de dados (soft delete)"""
    try:
        conn = sqlite3.connect("infinity.db")
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE shows_eventos 
            SET ativo = 0, data_atualizacao = CURRENT_TIMESTAMP
            WHERE id = ?
        """,
            (show_id,),
        )

        if cursor.rowcount > 0:
            conn.commit()
            conn.close()
            print(f"✅ Show ID {show_id} removido com sucesso")
            return True
        else:
            conn.close()
            print(f"❌ Show ID {show_id} não encontrado")
            return False
    except sqlite3.Error as e:
        print(f"❌ Erro ao remover show: {e}")
        return False


def obter_show_por_id(show_id):
    """Obtém um show específico pelo ID"""
    try:
        conn = sqlite3.connect("infinity.db")
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, nome, categoria, horario, local, descricao, imagem_path, 
                   preco, duracao, classificacao, periodo, destaque
            FROM shows_eventos 
            WHERE id = ? AND ativo = 1
        """,
            (show_id,),
        )

        row = cursor.fetchone()
        conn.close()

        if row:
            return {
                "id": row[0],
                "nome": row[1],
                "categoria": row[2],
                "horario": row[3],
                "local": row[4],
                "descricao": row[5],
                "imagem": row[6],
                "preco": row[7],
                "duracao": row[8],
                "classificacao": row[9],
                "periodo": row[10],
                "destaque": bool(row[11]),
            }
        return None
    except sqlite3.Error as e:
        print(f"❌ Erro ao obter show: {e}")
        return None


# Funções CRUD para Zonas Interativas do Mapa
def obter_zonas_mapa():
    """Obtém todas as zonas interativas ativas do mapa"""
    try:
        conn = sqlite3.connect("infinity.db")
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, nome, tipo, categoria, descricao, coordenada_x, coordenada_y, 
                   largura, altura, dados_extras
            FROM zonas_mapa 
            WHERE ativo = 1
            ORDER BY tipo, nome
        """
        )

        zonas = []
        for row in cursor.fetchall():
            import json

            dados_extras = {}
            try:
                if row[9]:
                    dados_extras = json.loads(row[9])
            except:
                pass

            zona = {
                "id": row[0],
                "nome": row[1],
                "tipo": row[2],
                "categoria": row[3],
                "descricao": row[4],
                "coordenada_x": row[5],
                "coordenada_y": row[6],
                "largura": row[7],
                "altura": row[8],
                "dados_extras": dados_extras,
            }
            zonas.append(zona)

        conn.close()
        return zonas
    except sqlite3.Error as e:
        print(f"❌ Erro ao obter zonas do mapa: {e}")
        return []


def adicionar_zona_mapa(
    nome,
    tipo,
    categoria,
    descricao,
    coord_x,
    coord_y,
    largura,
    altura,
    dados_extras=None,
):
    """Adiciona uma nova zona interativa ao mapa"""
    try:
        import json

        conn = sqlite3.connect("infinity.db")
        cursor = conn.cursor()

        dados_extras_json = json.dumps(dados_extras) if dados_extras else None

        cursor.execute(
            """
            INSERT INTO zonas_mapa 
            (nome, tipo, categoria, descricao, coordenada_x, coordenada_y, largura, altura, dados_extras)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                nome,
                tipo,
                categoria,
                descricao,
                coord_x,
                coord_y,
                largura,
                altura,
                dados_extras_json,
            ),
        )

        zona_id = cursor.lastrowid
        conn.commit()
        conn.close()
        print(f"✅ Zona '{nome}' adicionada com sucesso (ID: {zona_id})")
        return zona_id
    except sqlite3.Error as e:
        print(f"❌ Erro ao adicionar zona: {e}")
        return None


def atualizar_zona_mapa(
    zona_id,
    nome,
    tipo,
    categoria,
    descricao,
    coord_x,
    coord_y,
    largura,
    altura,
    dados_extras=None,
):
    """Atualiza uma zona interativa existente"""
    try:
        import json

        conn = sqlite3.connect("infinity.db")
        cursor = conn.cursor()

        dados_extras_json = json.dumps(dados_extras) if dados_extras else None

        cursor.execute(
            """
            UPDATE zonas_mapa 
            SET nome = ?, tipo = ?, categoria = ?, descricao = ?, 
                coordenada_x = ?, coordenada_y = ?, largura = ?, altura = ?, 
                dados_extras = ?, data_atualizacao = CURRENT_TIMESTAMP
            WHERE id = ? AND ativo = 1
        """,
            (
                nome,
                tipo,
                categoria,
                descricao,
                coord_x,
                coord_y,
                largura,
                altura,
                dados_extras_json,
                zona_id,
            ),
        )

        if cursor.rowcount > 0:
            conn.commit()
            conn.close()
            print(f"✅ Zona ID {zona_id} atualizada com sucesso")
            return True
        else:
            conn.close()
            print(f"❌ Zona ID {zona_id} não encontrada")
            return False
    except sqlite3.Error as e:
        print(f"❌ Erro ao atualizar zona: {e}")
        return False


def remover_zona_mapa(zona_id):
    """Remove uma zona do mapa (soft delete)"""
    try:
        conn = sqlite3.connect("infinity.db")
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE zonas_mapa 
            SET ativo = 0, data_atualizacao = CURRENT_TIMESTAMP
            WHERE id = ?
        """,
            (zona_id,),
        )

        if cursor.rowcount > 0:
            conn.commit()
            conn.close()
            print(f"✅ Zona ID {zona_id} removida com sucesso")
            return True
        else:
            conn.close()
            print(f"❌ Zona ID {zona_id} não encontrada")
            return False
    except sqlite3.Error as e:
        print(f"❌ Erro ao remover zona: {e}")
        return False


# Funções CRUD para Locais do Parque
def obter_locais_parque(tipo=None):
    """Obtém todos os locais ativos do parque, opcionalmente filtrados por tipo"""
    try:
        conn = sqlite3.connect("infinity.db")
        cursor = conn.cursor()

        if tipo:
            cursor.execute(
                """
                SELECT id, nome, tipo, categoria, descricao, horario_funcionamento, 
                       telefone, email, capacidade, acessibilidade, imagem_path
                FROM locais_parque 
                WHERE ativo = 1 AND tipo = ?
                ORDER BY nome
            """,
                (tipo,),
            )
        else:
            cursor.execute(
                """
                SELECT id, nome, tipo, categoria, descricao, horario_funcionamento, 
                       telefone, email, capacidade, acessibilidade, imagem_path
                FROM locais_parque 
                WHERE ativo = 1
                ORDER BY tipo, nome
            """
            )

        locais = []
        for row in cursor.fetchall():
            local = {
                "id": row[0],
                "nome": row[1],
                "tipo": row[2],
                "categoria": row[3],
                "descricao": row[4],
                "horario": row[5],
                "telefone": row[6],
                "email": row[7],
                "capacidade": row[8],
                "acessibilidade": bool(row[9]),
                "imagem": row[10],
            }
            locais.append(local)

        conn.close()
        return locais
    except sqlite3.Error as e:
        print(f"❌ Erro ao obter locais: {e}")
        return []


def adicionar_local_parque(
    nome,
    tipo,
    categoria,
    descricao,
    horario,
    telefone=None,
    email=None,
    capacidade=None,
    acessibilidade=False,
    imagem_path=None,
):
    """Adiciona um novo local ao parque"""
    try:
        conn = sqlite3.connect("infinity.db")
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO locais_parque 
            (nome, tipo, categoria, descricao, horario_funcionamento, telefone, email, capacidade, acessibilidade, imagem_path)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                nome,
                tipo,
                categoria,
                descricao,
                horario,
                telefone,
                email,
                capacidade,
                acessibilidade,
                imagem_path,
            ),
        )

        local_id = cursor.lastrowid
        conn.commit()
        conn.close()
        print(f"✅ Local '{nome}' adicionado com sucesso (ID: {local_id})")
        return local_id
    except sqlite3.Error as e:
        print(f"❌ Erro ao adicionar local: {e}")
        return None


def salvar_filtros_usuario(usuario_id, filtros_ativos):
    """Salva os filtros ativos do usuário"""
    try:
        import json

        conn = sqlite3.connect("infinity.db")
        cursor = conn.cursor()

        filtros_json = json.dumps(filtros_ativos)

        # Verificar se já existe registro para o usuário
        cursor.execute(
            "SELECT id FROM filtros_mapa WHERE usuario_id = ?", (usuario_id,)
        )
        if cursor.fetchone():
            # Atualizar
            cursor.execute(
                """
                UPDATE filtros_mapa 
                SET filtros_ativos = ?, data_atualizacao = CURRENT_TIMESTAMP
                WHERE usuario_id = ?
            """,
                (filtros_json, usuario_id),
            )
        else:
            # Inserir
            cursor.execute(
                """
                INSERT INTO filtros_mapa (usuario_id, filtros_ativos)
                VALUES (?, ?)
            """,
                (usuario_id, filtros_json),
            )

        conn.commit()
        conn.close()
        print(f"✅ Filtros salvos para usuário {usuario_id}")
        return True
    except sqlite3.Error as e:
        print(f"❌ Erro ao salvar filtros: {e}")
        return False


def carregar_filtros_usuario(usuario_id):
    """Carrega os filtros salvos do usuário"""
    try:
        import json

        conn = sqlite3.connect("infinity.db")
        cursor = conn.cursor()
        cursor.execute(
            "SELECT filtros_ativos FROM filtros_mapa WHERE usuario_id = ?",
            (usuario_id,),
        )

        row = cursor.fetchone()
        conn.close()

        if row and row[0]:
            return json.loads(row[0])
        return None
    except sqlite3.Error as e:
        print(f"❌ Erro ao carregar filtros: {e}")
        return None


class TelaLogin(Screen):
    def ir_para_cadastro(self):
        self.manager.current = "cadastro"

    def ir_para_esqueceu_senha(self):
        self.manager.current = "esqueceu_senha"

    def toggle_senha_visibility(self):
        """Alterna visibilidade da senha com animação suave"""
        try:
            from kivy.animation import Animation
            from kivy.clock import Clock
            
            campo_senha = self.ids.senha
            
            # Animação de "pulse" no campo
            pulse_anim = Animation(
                fill_color_focus=[0.9, 0.95, 1, 1], 
                duration=0.1
            ) + Animation(
                fill_color_focus=[1, 1, 1, 1], 
                duration=0.1
            )
            pulse_anim.start(campo_senha)
            
            # Animação de rotação do ícone
            def change_visibility(*args):
                if campo_senha.password:
                    campo_senha.password = False
                    campo_senha.icon_right = "eye"
                    # Feedback visual - cor verde suave
                    campo_senha.icon_right_color_normal = [0.2, 0.7, 0.3, 1]
                    campo_senha.icon_right_color_focus = [0.2, 0.7, 0.3, 1]
                else:
                    campo_senha.password = True
                    campo_senha.icon_right = "eye-off"
                    # Cor padrão
                    campo_senha.icon_right_color_normal = [0.5, 0.5, 0.5, 1]
                    campo_senha.icon_right_color_focus = [0.3, 0.3, 0.3, 1]
            
            # Pequeno delay para efeito mais suave
            Clock.schedule_once(change_visibility, 0.05)
            
        except Exception as e:
            # Fallback simples se animação falhar
            campo_senha = self.ids.senha
            if campo_senha.password:
                campo_senha.password = False
                campo_senha.icon_right = "eye"
            else:
                campo_senha.password = True
                campo_senha.icon_right = "eye-off"

    def validar_login(self):
        email = self.ids.usuario.text.strip()
        senha = self.ids.senha.text

        # Validações básicas
        if not email or not senha:
            self.ids.mensagem.text = "Preencha todos os campos"
            return

        senha_hash = hash_senha(senha)

        query = """
            SELECT id, nome, tipo_usuario, email, telefone, data_cadastro
            FROM usuarios 
            WHERE email = ? AND senha = ?
        """
        resultado = DatabaseManager.execute_query(
            query, (email, senha_hash), fetch=True
        )

        if resultado:
            user_data = resultado[0]
            # Armazenar informações do usuário logado globalmente
            MeuApp.usuario_logado = {
                "id": user_data[0],
                "nome": user_data[1],
                "tipo_usuario": user_data[2],
                "email": user_data[3],
                "telefone": user_data[4] if user_data[4] else "",
                "data_cadastro": user_data[5],
            }
            # Limpar campos
            self.ids.usuario.text = ""
            self.ids.senha.text = ""
            self.ids.mensagem.text = ""
            self.manager.current = "principal"
        else:
            self.ids.mensagem.text = "Email ou senha inválidos"


class TelaCadastro(Screen):
    def ir_para_login(self):
        self.manager.current = "login"

    def toggle_senha_visibility(self):
        """Alterna visibilidade da senha com animação suave"""
        try:
            from kivy.animation import Animation
            from kivy.clock import Clock
            
            campo_senha = self.ids.senha
            
            # Animação de "pulse" no campo
            pulse_anim = Animation(
                fill_color_focus=[0.9, 0.95, 1, 1], 
                duration=0.1
            ) + Animation(
                fill_color_focus=[1, 1, 1, 1], 
                duration=0.1
            )
            pulse_anim.start(campo_senha)
            
            # Animação de rotação do ícone
            def change_visibility(*args):
                if campo_senha.password:
                    campo_senha.password = False
                    campo_senha.icon_right = "eye"
                    # Feedback visual - cor verde suave
                    campo_senha.icon_right_color_normal = [0.2, 0.7, 0.3, 1]
                    campo_senha.icon_right_color_focus = [0.2, 0.7, 0.3, 1]
                else:
                    campo_senha.password = True
                    campo_senha.icon_right = "eye-off"
                    # Cor padrão
                    campo_senha.icon_right_color_normal = [0.5, 0.5, 0.5, 1]
                    campo_senha.icon_right_color_focus = [0.3, 0.3, 0.3, 1]
            
            # Pequeno delay para efeito mais suave
            Clock.schedule_once(change_visibility, 0.05)
            
        except Exception as e:
            # Fallback simples se animação falhar
            campo_senha = self.ids.senha
            if campo_senha.password:
                campo_senha.password = False
                campo_senha.icon_right = "eye"
            else:
                campo_senha.password = True
                campo_senha.icon_right = "eye-off"

    def toggle_confirmar_senha_visibility(self):
        """Alterna visibilidade da confirmação de senha com animação suave"""
        try:
            from kivy.animation import Animation
            from kivy.clock import Clock
            
            campo_senha = self.ids.confirmar_senha
            
            # Animação de "pulse" no campo
            pulse_anim = Animation(
                fill_color_focus=[0.9, 0.95, 1, 1], 
                duration=0.1
            ) + Animation(
                fill_color_focus=[1, 1, 1, 1], 
                duration=0.1
            )
            pulse_anim.start(campo_senha)
            
            # Animação de rotação do ícone
            def change_visibility(*args):
                if campo_senha.password:
                    campo_senha.password = False
                    campo_senha.icon_right = "eye"
                    # Feedback visual - cor verde suave
                    campo_senha.icon_right_color_normal = [0.2, 0.7, 0.3, 1]
                    campo_senha.icon_right_color_focus = [0.2, 0.7, 0.3, 1]
                else:
                    campo_senha.password = True
                    campo_senha.icon_right = "eye-off"
                    # Cor padrão
                    campo_senha.icon_right_color_normal = [0.5, 0.5, 0.5, 1]
                    campo_senha.icon_right_color_focus = [0.3, 0.3, 0.3, 1]
            
            # Pequeno delay para efeito mais suave
            Clock.schedule_once(change_visibility, 0.05)
            
        except Exception as e:
            # Fallback simples se animação falhar
            campo_senha = self.ids.confirmar_senha
            if campo_senha.password:
                campo_senha.password = False
                campo_senha.icon_right = "eye"
            else:
                campo_senha.password = True
                campo_senha.icon_right = "eye-off"

    def validar_email(self, email):
        padrao = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        return re.match(padrao, email)

    def salvar_usuario(self):
        nome = self.ids.nome.text.strip()
        email = self.ids.email.text.strip()
        senha = self.ids.senha.text
        confirmar_senha = self.ids.confirmar_senha.text

        # Validações
        if not nome or not email or not senha or not confirmar_senha:
            self.ids.mensagem.text = "Todos os campos são obrigatórios!"
            return

        if not self.validar_email(email):
            self.ids.mensagem.text = "Email inválido!"
            return

        if senha != confirmar_senha:
            self.ids.mensagem.text = "As senhas não coincidem!"
            return

        if len(senha) < 6:
            self.ids.mensagem.text = "A senha deve ter pelo menos 6 caracteres!"
            return

        # Hash da senha antes de salvar
        senha_hash = hash_senha(senha)

        # Verificar se email já existe
        check_query = "SELECT COUNT(*) FROM usuarios WHERE email = ?"
        result = DatabaseManager.execute_query(check_query, (email,), fetch=True)

        if result and result[0][0] > 0:
            self.ids.mensagem.text = "Email já cadastrado!"
            return

        # Inserir novo usuário
        insert_query = """
            INSERT INTO usuarios (nome, email, senha) 
            VALUES (?, ?, ?)
        """
        success = DatabaseManager.execute_query(insert_query, (nome, email, senha_hash))

        if success is not None:
            self.ids.mensagem.text = "Usuário cadastrado com sucesso!"
            self.ids.mensagem.theme_text_color = "Custom"
            self.ids.mensagem.text_color = [0, 1, 0, 1]  # Verde

            # Limpar campos após cadastro bem sucedido
            self.ids.nome.text = ""
            self.ids.email.text = ""
            self.ids.senha.text = ""
            self.ids.confirmar_senha.text = ""
        else:
            self.ids.mensagem.text = "Erro ao cadastrar usuário!"
            self.ids.mensagem.theme_text_color = "Error"


class TelaEsqueceuSenha(Screen):
    def voltar_login(self):
        self.manager.current = "login"

    def enviar_codigo(self):
        email = self.ids.email_recuperacao.text

        if not email:
            self.ids.mensagem_recuperacao.text = "Digite seu e-mail!"
            return

        if not self.validar_email(email):
            self.ids.mensagem_recuperacao.text = "E-mail inválido!"
            return

        # Aqui você implementaria o envio do código por email
        self.ids.mensagem_recuperacao.text = "Código enviado para seu e-mail!"
        self.ids.mensagem_recuperacao.theme_text_color = "Custom"
        self.ids.mensagem_recuperacao.text_color = [0, 1, 0, 1]  # Verde

    def validar_email(self, email):
        padrao = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        return re.match(padrao, email)


class TelaPrincipal(Screen):
    def on_enter(self, *args):
        """Configurar vídeo quando entrar na tela"""
        from kivy.clock import Clock

        # Aguardar um pouco para garantir que os widgets estejam carregados
        Clock.schedule_once(self._iniciar_video, 0.5)

    def _iniciar_video(self, dt):
        """Inicia o vídeo com delay para evitar problemas de carregamento"""
        from kivy.clock import Clock
        try:
            if hasattr(self.ids, "video_parque"):
                video = self.ids.video_parque
                video_path = "assets/videos/video tela principal/VIDEO DA TELA PRINCIPAL DO PARQUE.mp4"
                
                # Normalizar o caminho para evitar problemas com espaços
                video_path_normalized = os.path.normpath(video_path)
                
                print(f"🎬 Tentando carregar vídeo: {video_path_normalized}")

                # Verificar se o arquivo de vídeo existe
                if os.path.exists(video_path_normalized):
                    print(f"✅ Arquivo de vídeo encontrado: {video_path_normalized}")
                    
                    # Configurar propriedades antes de reproduzir
                    video.volume = 0  # Sem som
                    video.options = {"eos": "loop"}  # Loop automático
                    
                    # Definir o source programaticamente para garantir carregamento
                    video.source = video_path_normalized
                    
                    # Aguardar um pouco para o vídeo carregar
                    Clock.schedule_once(lambda dt: self._reproduzir_video(video), 0.2)
                    
                else:
                    print(f"❌ Arquivo de vídeo não encontrado: {video_path_normalized}")
                    # Tentar caminhos alternativos
                    alternative_paths = [
                        "assets\\videos\\video tela principal\\VIDEO DA TELA PRINCIPAL DO PARQUE.mp4",
                        "./assets/videos/video tela principal/VIDEO DA TELA PRINCIPAL DO PARQUE.mp4",
                        os.path.join("assets", "videos", "video tela principal", "VIDEO DA TELA PRINCIPAL DO PARQUE.mp4")
                    ]
                    
                    for alt_path in alternative_paths:
                        if os.path.exists(alt_path):
                            print(f"✅ Arquivo encontrado em caminho alternativo: {alt_path}")
                            video.source = alt_path
                            Clock.schedule_once(lambda dt: self._reproduzir_video(video), 0.2)
                            return
                    
                    print("❌ Vídeo não encontrado em nenhum caminho. Usando imagem de fallback.")
                    
        except Exception as e:
            print(f"⚠️ Erro ao configurar vídeo: {e}")
    
    def _reproduzir_video(self, video):
        """Reproduz o vídeo após carregamento"""
        try:
            if video.source and os.path.exists(video.source):
                # Tentar reproduzir o vídeo
                video.state = "play"
                print("✅ Vídeo iniciado com sucesso")
                
                # Se o vídeo começar a reproduzir, esconder a imagem de fallback
                if hasattr(self.ids, "fallback_image"):
                    self.ids.fallback_image.opacity = 0
                
                # Verificar se o vídeo está realmente reproduzindo após um tempo
                Clock.schedule_once(lambda dt: self._verificar_video(video), 2.0)
            else:
                print("⚠️ Fonte do vídeo não válida")
                self._usar_fallback_imagem()
        except Exception as video_error:
            print(f"⚠️ Erro ao reproduzir vídeo: {video_error}")
            self._usar_fallback_imagem()
    
    def _verificar_video(self, video):
        """Verifica se o vídeo está reproduzindo corretamente"""
        try:
            # Se o vídeo não está reproduzindo, usar imagem de fallback
            if video.state != "play" or video.duration <= 0:
                print("⚠️ Vídeo não está reproduzindo corretamente. Usando imagem de fallback.")
                self._usar_fallback_imagem()
        except Exception as e:
            print(f"⚠️ Erro ao verificar vídeo: {e}")
            self._usar_fallback_imagem()
    
    def _usar_fallback_imagem(self):
        """Usa imagem de fallback quando o vídeo falha"""
        try:
            # Esconder o vídeo e mostrar a imagem de fallback
            if hasattr(self.ids, "video_parque"):
                self.ids.video_parque.opacity = 0
                self.ids.video_parque.state = "stop"
            
            if hasattr(self.ids, "fallback_image"):
                self.ids.fallback_image.opacity = 1
                
            print("🖼️ Usando imagem de fallback para o banner principal")
        except Exception as e:
            print(f"⚠️ Erro ao configurar fallback: {e}")

    def on_leave(self, *args):
        """Pausar vídeo quando sair da tela"""
        try:
            if hasattr(self.ids, "video_parque") and self.ids.video_parque:
                self.ids.video_parque.state = "stop"
        except Exception as e:
            print(f"⚠️ Erro ao pausar vídeo: {e}")

    def ir_para_atracoes(self):
        self.manager.current = "atracoes"

    def ir_para_ingressos(self):
        self.manager.current = "selecao_ingressos"

    def ir_para_mapa(self):
        self.manager.current = "mapa"

    def ir_para_restaurantes_tela(self):
        self.manager.current = "restaurantes"

    def ir_para_shows(self):
        self.manager.current = "shows_eventos"

    def ir_para_submenu(self):
        self.manager.current = "submenu"

    def ir_para_minha_conta(self):
        self.manager.current = "minha_conta"

    def ir_para_hoteis(self):
        """Navega para a tela de hotéis"""
        print("🏨 Navegando para a tela de hotéis...")
        self.manager.current = "lista_hoteis"

    def ir_para_reservas(self):
        """Navega para a tela de reservas de hotéis"""
        self.manager.current = "lista_hoteis"


class TelaFavoritos(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.favoritos_data = []

    def on_enter(self, *args):
        self.carregar_favoritos()

    def voltar_atracoes(self):
        self.manager.current = "atracoes"

    def carregar_favoritos(self):
        """Carrega as atrações favoritas do usuário"""
        if not hasattr(MeuApp, "usuario_logado") or not MeuApp.usuario_logado:
            self.exibir_mensagem_login()
            return

        query = """
            SELECT atracao_nome, data_adicao FROM favoritos 
            WHERE usuario_id = ?
            ORDER BY data_adicao DESC
        """
        result = DatabaseManager.execute_query(
            query, (MeuApp.usuario_logado["id"],), fetch=True
        )

        if result:
            # Buscar dados completos das atrações favoritas
            self.favoritos_data = []
            for row in result:
                nome_atracao = row[0]
                # Buscar dados da atração na lista de atrações
                for atracao in self.get_atracoes_data():
                    if atracao["nome"] == nome_atracao:
                        self.favoritos_data.append(atracao)
                        break
        else:
            self.favoritos_data = []

        self.exibir_favoritos()

    def get_atracoes_data(self):
        """Retorna os dados das atrações (mesmo que na TelaAtracoes)"""
        return [
            {
                "nome": "Montanha Russa Infinita",
                "categoria": "Radical",
                "altura_min": 1.45,
                "tempo_espera": 25,
                "descricao": "Uma das montanhas-russas mais radicais do parque com loops duplos e inversões extremas. Experimente a adrenalina pura em alta velocidade!",
                "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/montanha infinita.png",
                "status": "Aberto",
                "duracao": "3 min",
                "intensidade": "Extrema",
                "horarios": "09:00 - 18:00",
            },
            {
                "nome": "Cascata Azul",
                "categoria": "Aquático",
                "altura_min": 1.10,
                "tempo_espera": 18,
                "descricao": "Tobogã aquático emocionante com curvas radicais e descidas refrescantes em meio à natureza tropical exuberante.",
                "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/tsunami tropical.png",
                "status": "Aberto",
                "duracao": "4 min",
                "intensidade": "Média",
                "horarios": "10:00 - 17:00",
            },
            {
                "nome": "Roda Gigante Panorâmica",
                "categoria": "Família",
                "altura_min": 0.80,
                "tempo_espera": 8,
                "descricao": "Vista panorâmica incrível de todo o parque a 60 metros de altura. Perfeita para fotos memoráveis e momentos especiais!",
                "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/torre infinita.png",
                "status": "Aberto",
                "duracao": "12 min",
                "intensidade": "Baixa",
                "horarios": "09:00 - 20:00",
            },
            {
                "nome": "Torre do Infinito",
                "categoria": "Radical",
                "altura_min": 1.30,
                "tempo_espera": 15,
                "descricao": "Torre de queda livre que te leva às alturas e depois desce em alta velocidade. Adrenalina pura para os corajosos!",
                "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/torre infinita.png",
                "status": "Aberto",
                "duracao": "2 min",
                "intensidade": "Extrema",
                "horarios": "09:30 - 18:30",
            },
            {
                "nome": "Tsunami Tropical",
                "categoria": "Aquático",
                "altura_min": 1.00,
                "tempo_espera": 20,
                "descricao": "Prepare-se para se molhar nesta emocionante atração aquática com ondas gigantes e quedas surpreendentes.",
                "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/tsunami tropical.png",
                "status": "Aberto",
                "duracao": "5 min",
                "intensidade": "Média",
                "horarios": "10:00 - 17:00",
            },
            {
                "nome": "Carrossel Encantado",
                "categoria": "Família",
                "altura_min": 0.90,
                "tempo_espera": 5,
                "descricao": "Um clássico carrossel mágico perfeito para toda a família se divertir em um ambiente encantado e colorido.",
                "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/carroceu encantado.png",
                "status": "Aberto",
                "duracao": "4 min",
                "intensidade": "Baixa",
                "horarios": "09:00 - 19:00",
            },
            {
                "nome": "Rio Aventura",
                "categoria": "Família",
                "altura_min": 1.00,
                "tempo_espera": 12,
                "descricao": "Uma aventura aquática tranquila pelos rios do parque com paisagens incríveis e natureza exuberante ao redor.",
                "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/rio_aventura_1.099Z.png",
                "status": "Aberto",
                "duracao": "8 min",
                "intensidade": "Baixa",
                "horarios": "09:00 - 18:00",
            },
            {
                "nome": "Mega Coaster",
                "categoria": "Radical",
                "altura_min": 1.40,
                "tempo_espera": 30,
                "descricao": "Montanha-russa com loops e quedas de tirar o fôlego. Uma experiência inesquecível para os amantes de adrenalina!",
                "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/montanha infinita.png",
                "status": "Aberto",
                "duracao": "3 min",
                "intensidade": "Alta",
                "horarios": "09:00 - 18:00",
            },
        ]

    def exibir_favoritos(self):
        """Exibe as atrações favoritas na interface"""
        try:
            container = self.ids.favoritos_container
            container.clear_widgets()

            if not self.favoritos_data:
                # Mensagem quando não há favoritos
                from kivymd.uix.label import MDLabel
                from kivymd.uix.card import MDCard
                from kivymd.uix.boxlayout import MDBoxLayout

                card_vazio = MDCard(
                    size_hint_y=None,
                    height="200dp",
                    elevation=2,
                    radius=[15, 15, 15, 15],
                    md_bg_color=[1, 1, 1, 1],
                    padding="20dp",
                )

                layout_vazio = MDBoxLayout(orientation="vertical", spacing="15dp")

                layout_vazio.add_widget(
                    MDLabel(
                        text="💙",
                        font_size="48sp",
                        halign="center",
                        size_hint_y=None,
                        height="60dp",
                    )
                )

                layout_vazio.add_widget(
                    MDLabel(
                        text="Nenhuma atração favorita ainda",
                        font_size="18sp",
                        bold=True,
                        halign="center",
                        theme_text_color="Primary",
                        size_hint_y=None,
                        height="30dp",
                    )
                )

                layout_vazio.add_widget(
                    MDLabel(
                        text="Explore as atrações e adicione suas favoritas tocando no coração!",
                        font_size="14sp",
                        halign="center",
                        theme_text_color="Secondary",
                        text_size=(None, None),
                        size_hint_y=None,
                        height="50dp",
                    )
                )

                card_vazio.add_widget(layout_vazio)
                container.add_widget(card_vazio)
            else:
                for atracao in self.favoritos_data:
                    card = self.criar_card_favorito(atracao)
                    container.add_widget(card)

            print(f"✅ Exibindo {len(self.favoritos_data)} favoritos")
        except Exception as e:
            print(f"❌ Erro ao exibir favoritos: {e}")

    def criar_card_favorito(self, atracao):
        """Cria um card para atração favorita"""
        from kivymd.uix.card import MDCard
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.label import MDLabel, MDIcon
        from kivymd.uix.button import MDIconButton
        from kivymd.uix.fitimage import FitImage
        from kivy.uix.relativelayout import RelativeLayout

        # Card principal
        card = MDCard(
            size_hint_y=None,
            height="350dp",
            elevation=4,
            radius=[15, 15, 15, 15],
            md_bg_color=[1, 1, 1, 1],
            padding=0,
            ripple_behavior=True,
        )

        # Layout principal
        main_layout = MDBoxLayout(orientation="vertical", spacing=0)

        # Área da imagem
        image_container = RelativeLayout(size_hint_y=0.55, height="192dp")

        # Imagem da atração
        try:
            if os.path.exists(atracao["imagem"]):
                image = FitImage(
                    source=atracao["imagem"],
                    radius=[15, 15, 0, 0],
                    allow_stretch=True,
                    keep_ratio=True,
                )
            else:
                image = MDLabel(
                    text="📷\nImagem não disponível",
                    halign="center",
                    theme_text_color="Secondary",
                    font_size="14sp",
                )
        except:
            image = MDLabel(
                text="📷\nImagem não disponível",
                halign="center",
                theme_text_color="Secondary",
                font_size="14sp",
            )

        image_container.add_widget(image)

        # Botão de remover favorito
        btn_remover = MDIconButton(
            icon="heart",
            theme_icon_color="Custom",
            icon_color=[0.13, 0.45, 0.85, 1],
            size_hint=[None, None],
            size=["42dp", "42dp"],
            pos_hint={"right": 0.95, "top": 0.92},
            md_bg_color=[1, 1, 1, 0.95],
            radius=[21, 21, 21, 21],
            elevation=3,
        )
        btn_remover.bind(on_release=lambda x: self.remover_favorito(atracao["nome"]))
        image_container.add_widget(btn_remover)

        main_layout.add_widget(image_container)

        # Área de informações
        info_layout = MDBoxLayout(
            orientation="vertical",
            padding=["15dp", "12dp", "15dp", "10dp"],
            spacing="8dp",
            size_hint_y=0.45,
        )

        # Nome da atração
        nome_label = MDLabel(
            text=atracao["nome"],
            font_size="18sp",
            bold=True,
            theme_text_color="Primary",
            size_hint_y=None,
            height="25dp",
            halign="center",
        )
        info_layout.add_widget(nome_label)

        # Categoria
        categoria_label = MDLabel(
            text=f"Categoria: {atracao['categoria']}",
            font_size="14sp",
            theme_text_color="Secondary",
            size_hint_y=None,
            height="20dp",
            halign="center",
        )
        info_layout.add_widget(categoria_label)

        # Horários
        horarios_label = MDLabel(
            text=f"Horários: {atracao.get('horarios', '09:00 - 18:00')}",
            font_size="13sp",
            theme_text_color="Secondary",
            size_hint_y=None,
            height="18dp",
            halign="center",
        )
        info_layout.add_widget(horarios_label)

        main_layout.add_widget(info_layout)
        card.add_widget(main_layout)

        return card

    def remover_favorito(self, nome_atracao):
        """Remove uma atração dos favoritos"""
        if not hasattr(MeuApp, "usuario_logado") or not MeuApp.usuario_logado:
            return

        delete_query = """
            DELETE FROM favoritos 
            WHERE usuario_id = ? AND atracao_nome = ?
        """
        success = DatabaseManager.execute_query(
            delete_query, (MeuApp.usuario_logado["id"], nome_atracao)
        )

        if success is not None:
            # Recarregar favoritos
            self.carregar_favoritos()

    def exibir_mensagem_login(self):
        """Exibe mensagem para usuário não logado"""
        try:
            container = self.ids.favoritos_container
            container.clear_widgets()

            from kivymd.uix.label import MDLabel
            from kivymd.uix.card import MDCard
            from kivymd.uix.boxlayout import MDBoxLayout

            card_login = MDCard(
                size_hint_y=None,
                height="200dp",
                elevation=2,
                radius=[15, 15, 15, 15],
                md_bg_color=[1, 1, 1, 1],
                padding="20dp",
            )

            layout_login = MDBoxLayout(orientation="vertical", spacing="15dp")

            layout_login.add_widget(
                MDLabel(
                    text="🔒",
                    font_size="48sp",
                    halign="center",
                    size_hint_y=None,
                    height="60dp",
                )
            )

            layout_login.add_widget(
                MDLabel(
                    text="Faça login para ver seus favoritos",
                    font_size="18sp",
                    bold=True,
                    halign="center",
                    theme_text_color="Primary",
                    size_hint_y=None,
                    height="30dp",
                )
            )

            card_login.add_widget(layout_login)
            container.add_widget(card_login)
        except Exception as e:
            print(f"Erro ao exibir mensagem de login: {e}")


class TelaAtracoes(Screen):
    """Tela de atrações simplificada e funcional"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.atracoes_data = []
        self.categoria_selecionada = "Todas"

    def on_enter(self, *args):
        """Executado quando entra na tela"""
        self.carregar_atracoes_data()
        self.exibir_todas_atracoes()



    def carregar_atracoes_data(self):
        """Carrega as 5 atrações reais do parque"""
        self.atracoes_data = [
            {
                "nome": "Montanha Infinita",
                "categoria": "Radical",
                "altura_min": 1.40,
                "tempo_espera": 15,
                "descricao": "A montanha-russa mais radical do parque com loops duplos e quedas vertiginosas.",
                "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/montanha infinita.png",
                "status": "Aberto",
                "duracao": "3 min",
                "intensidade": "Extrema"
            },
            {
                "nome": "Tsunami Tropical",
                "categoria": "Aquático",
                "altura_min": 1.10,
                "tempo_espera": 12,
                "descricao": "Um parque aquático com tobogãs emocionantes e diversão refrescante.",
                "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/tsunami tropical.png",
                "status": "Aberto",
                "duracao": "5 min",
                "intensidade": "Média"
            },
            {
                "nome": "Torre do Infinito",
                "categoria": "Radical",
                "altura_min": 1.30,
                "tempo_espera": 8,
                "descricao": "Suba aos 100 metros de altura e sinta a queda vertiginosa.",
                "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/torre infinita.png",
                "status": "Aberto",
                "duracao": "2 min",
                "intensidade": "Extrema"
            },
            {
                "nome": "Carrossel Encantado",
                "categoria": "Família",
                "altura_min": 0.90,
                "tempo_espera": 5,
                "descricao": "Um clássico carrossel mágico com cavalos encantados para toda a família.",
                "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/carroceu encantado.png",
                "status": "Aberto",
                "duracao": "4 min",
                "intensidade": "Baixa"
            },
            {
                "nome": "Rio Aventura",
                "categoria": "Família",
                "altura_min": 1.00,
                "tempo_espera": 10,
                "descricao": "Uma aventura aquática tranquila pelos rios do parque com paisagens incríveis.",
                "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/tsunami tropical.png",
                "status": "Aberto",
                "duracao": "8 min",
                "intensidade": "Baixa"
            }
        ]
        print(f"✅ {len(self.atracoes_data)} atrações carregadas")

    def exibir_todas_atracoes(self):
        """Exibe todas as atrações sem filtros complexos"""
        try:
            container = self.ids.container_atracoes
            container.clear_widgets()
            
            print(f"📱 Exibindo {len(self.atracoes_data)} atrações")
            
            for atracao in self.atracoes_data:
                card = self.criar_card_atracao_simples(atracao)
                container.add_widget(card)
                
            print(f"✅ {len(self.atracoes_data)} atrações exibidas com sucesso")
            
        except Exception as e:
            print(f"❌ Erro ao exibir atrações: {e}")

    def filtrar_por_categoria(self, categoria):
        """Filtro simples por categoria"""
        try:
            container = self.ids.container_atracoes
            container.clear_widgets()
            
            if categoria == "Todas":
                atracoes_filtradas = self.atracoes_data
            else:
                atracoes_filtradas = [a for a in self.atracoes_data if a["categoria"] == categoria]
            
            print(f"🔍 Filtro '{categoria}': {len(atracoes_filtradas)} atrações encontradas")
            
            for atracao in atracoes_filtradas:
                card = self.criar_card_atracao_simples(atracao)
                container.add_widget(card)
                
        except Exception as e:
            print(f"❌ Erro ao filtrar por categoria: {e}")

    def filtrar_atracoes(self, texto_busca):
        """Filtra atrações por texto de busca"""
        try:
            if not texto_busca or not texto_busca.strip():
                self.carregar_todas_atracoes()
                return

            texto_busca = texto_busca.strip().lower()

            # Aplicar filtro de categoria primeiro
            if self.categoria_selecionada == "Todas":
                atracoes_base = self.atracoes_data.copy()
            else:
                atracoes_base = [
                    a
                    for a in self.atracoes_data
                    if a["categoria"] == self.categoria_selecionada
                ]

            # Aplicar busca por texto com validação
            atracoes_filtradas = []
            for atracao in atracoes_base:
                try:
                    if (
                        texto_busca in atracao.get("nome", "").lower()
                        or texto_busca in atracao.get("categoria", "").lower()
                        or texto_busca in atracao.get("descricao", "").lower()
                        or texto_busca in atracao.get("intensidade", "").lower()
                    ):
                        atracoes_filtradas.append(atracao)
                except (AttributeError, TypeError):
                    continue  # Pular atrações com dados inválidos

            self.exibir_atracoes(atracoes_filtradas)
        except Exception as e:
            print(f"Erro ao filtrar atrações: {e}")
            self.carregar_todas_atracoes()  # Fallback para carregar todas

    def exibir_atracoes(self, atracoes_filtradas):
        """Exibe as atrações com layout limpo e organizado"""
        try:
            container = self.ids.container_atracoes
            container.clear_widgets()

            if not atracoes_filtradas:
                # Mensagem quando não há atrações
                self.adicionar_mensagem_vazia(container)
                return

            for atracao in atracoes_filtradas:
                card = self.criar_card_atracao_limpo(atracao)
                container.add_widget(card)

            print(f"✅ Exibindo {len(atracoes_filtradas)} atrações")
        except Exception as e:
            print(f"❌ Erro ao exibir atrações: {e}")

    def adicionar_mensagem_vazia(self, container):
        """Adiciona mensagem quando não há atrações para exibir"""
        from kivymd.uix.card import MDCard
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.label import MDLabel
        from kivymd.uix.icon import MDIcon
        from kivy.metrics import dp

        card_vazio = MDCard(
            size_hint_y=None,
            height=dp(200),
            elevation=2,
            radius=[16, 16, 16, 16],
            md_bg_color=[1, 1, 1, 1],
        )

        layout_vazio = MDBoxLayout(
            orientation="vertical",
            padding=[dp(40), dp(40), dp(40), dp(40)],
            spacing=dp(16),
        )

        # Ícone
        icone = MDIcon(
            icon="ferris-wheel",
            font_size=dp(48),
            theme_text_color="Custom",
            text_color=[0.7, 0.7, 0.7, 1],
            halign="center",
            size_hint_y=None,
            height=dp(56),
        )
        layout_vazio.add_widget(icone)

        # Título
        titulo = MDLabel(
            text="Nenhuma atração encontrada",
            font_size=dp(18),
            bold=True,
            theme_text_color="Secondary",
            halign="center",
            size_hint_y=None,
            height=dp(24),
        )
        layout_vazio.add_widget(titulo)

        # Descrição
        descricao = MDLabel(
            text="Tente ajustar os filtros ou buscar por outro termo",
            font_size=dp(14),
            theme_text_color="Secondary",
            halign="center",
            size_hint_y=None,
            height=dp(20),
        )
        layout_vazio.add_widget(descricao)

        card_vazio.add_widget(layout_vazio)
        container.add_widget(card_vazio)

    def criar_card_atracao_simples(self, atracao):
        """Cria um card simples e funcional para a atração"""
        from kivymd.uix.card import MDCard
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.label import MDLabel
        from kivymd.uix.button import MDRaisedButton
        from kivy.uix.image import Image
        from kivy.metrics import dp
        import os

        # Card principal
        card = MDCard(
            size_hint_y=None,
            height=dp(160),
            elevation=3,
            radius=[15, 15, 15, 15],
            md_bg_color=[1, 1, 1, 1],
            padding=dp(15),
            spacing=dp(10)
        )

        # Layout principal horizontal
        layout_principal = MDBoxLayout(
            orientation="horizontal",
            spacing=dp(15)
        )

        # Imagem da atração
        try:
            if os.path.exists(atracao["imagem"]):
                imagem = Image(
                    source=atracao["imagem"],
                    size_hint_x=None,
                    width=dp(120),
                    allow_stretch=True,
                    keep_ratio=True
                )
            else:
                # Imagem placeholder se não encontrar
                imagem = MDCard(
                    size_hint_x=None,
                    width=dp(120),
                    md_bg_color=[0.9, 0.9, 0.9, 1],
                    radius=[10, 10, 10, 10]
                )
                placeholder_label = MDLabel(
                    text="🎢",
                    font_size=dp(40),
                    halign="center",
                    valign="center"
                )
                imagem.add_widget(placeholder_label)
        except:
            # Fallback para erro na imagem
            imagem = MDCard(
                size_hint_x=None,
                width=dp(120),
                md_bg_color=[0.9, 0.9, 0.9, 1],
                radius=[10, 10, 10, 10]
            )

        # Layout de informações
        info_layout = MDBoxLayout(
            orientation="vertical",
            spacing=dp(8)
        )

        # Nome da atração
        nome_label = MDLabel(
            text=atracao["nome"],
            font_size=dp(18),
            bold=True,
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(25)
        )

        # Categoria e tempo de espera
        info_label = MDLabel(
            text=f"{atracao['categoria']} • {atracao['tempo_espera']} min",
            font_size=dp(14),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(20)
        )

        # Descrição
        desc_label = MDLabel(
            text=atracao["descricao"],
            font_size=dp(12),
            theme_text_color="Secondary",
            text_size=(None, None),
            size_hint_y=None,
            height=dp(40)
        )

        # Botão Ver Detalhes
        btn_detalhes = MDRaisedButton(
            text="Ver Detalhes",
            size_hint_y=None,
            height=dp(35),
            md_bg_color=[0.13, 0.45, 0.85, 1],
            on_release=lambda x: self.abrir_detalhes_atracao(atracao)
        )

        # Montar layout
        info_layout.add_widget(nome_label)
        info_layout.add_widget(info_label)
        info_layout.add_widget(desc_label)
        info_layout.add_widget(btn_detalhes)

        layout_principal.add_widget(imagem)
        layout_principal.add_widget(info_layout)
        card.add_widget(layout_principal)

        return card

    def abrir_detalhes_atracao(self, atracao):
        """Abre os detalhes da atração"""
        try:
            # Salvar dados da atração selecionada
            MeuApp.atracao_selecionada = atracao
            
            # Navegar para tela de detalhes
            if self.manager.has_screen("detalhes_atracao"):
                tela_detalhes = self.manager.get_screen("detalhes_atracao")
                tela_detalhes.carregar_atracao(atracao)
                self.manager.current = "detalhes_atracao"
            else:
                print("❌ Tela de detalhes não encontrada")
                
        except Exception as e:
            print(f"❌ Erro ao abrir detalhes: {e}")

    def voltar_principal(self):
        """Volta para a tela principal"""
        self.manager.current = "principal"


class TelaDetalhesAtracao(Screen):
    """Tela de detalhes da atração"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.atracao_atual = None
        
    def carregar_atracao(self, atracao):
        """Carrega os dados da atração"""
        self.atracao_atual = atracao
        print(f"✅ Carregando detalhes de: {atracao['nome']}")
        
    def voltar_atracoes(self):
        """Volta para a tela de atrações"""
        self.manager.current = "atracoes"

    def filtrar_por_categoria(self, categoria):
        """Filtra atrações por categoria com visual moderno"""
        self.categoria_selecionada = categoria

        # Atualizar visual dos chips modernos
        chips_info = [
            ("chip_todas", "Todas"),
            ("chip_familia", "Família"),
            ("chip_infantil", "Infantil"),
            ("chip_aquatico", "Aquático"),
            ("chip_radical", "Radical"),
        ]

        for chip_id, chip_categoria in chips_info:
            try:
                chip = self.ids[chip_id]
                chip_label = chip.children[0]  # O MDLabel dentro do MDCard

                if categoria == chip_categoria:
                    # Chip ativo
                    if categoria == "Todas":
                        chip.md_bg_color = [0.2, 0.7, 0.3, 1]  # Verde para "Todas"
                    else:
                        chip.md_bg_color = [0.13, 0.45, 0.85, 1]  # Azul para outros
                    chip.elevation = 4
                    chip_label.text_color = [1, 1, 1, 1]
                    chip_label.bold = True
                else:
                    # Chip inativo
                    chip.md_bg_color = [1, 1, 1, 1]
                    chip.elevation = 2
                    chip_label.text_color = [0.13, 0.45, 0.85, 1]
                    chip_label.bold = False
            except Exception as e:
                print(f"Erro ao atualizar chip {chip_id}: {e}")

        # Filtrar e carregar atrações
        self.carregar_todas_atracoes()

    def carregar_todas_atracoes(self):
        """Carrega e exibe todas as atrações com filtro aplicado"""
        try:
            container = self.ids.atracoes_container
            container.clear_widgets()

            # Filtrar atrações
            if self.categoria_selecionada == "Todas":
                atracoes_filtradas = self.atracoes_data
            else:
                atracoes_filtradas = [
                    atracao
                    for atracao in self.atracoes_data
                    if atracao.get("categoria", "") == self.categoria_selecionada
                ]

            # Criar cards modernos
            for atracao in atracoes_filtradas:
                card = self.criar_card_atracao_moderno(atracao)
                container.add_widget(card)

            print(
                f"✅ Exibindo {len(atracoes_filtradas)} atrações da categoria '{self.categoria_selecionada}'"
            )

        except Exception as e:
            print(f"❌ Erro ao carregar atrações: {e}")
            import traceback

            traceback.print_exc()

    def carregar_atracoes_data(self):
        """Carrega dados das atrações do banco de dados"""
        try:
            query = """
                SELECT nome, descricao, categoria, tempo_espera, altura_minima, 
                       altura_atracao, localizacao, imagem_path
                FROM atracoes 
                WHERE status = 'ativo'
                ORDER BY categoria, nome
            """
            result = DatabaseManager.execute_query(query, fetch=True)

            self.atracoes_data = []
            if result:
                for row in result:
                    atracao = {
                        "nome": row[0],
                        "descricao": row[1] or "Atração emocionante do parque",
                        "categoria": row[2] or "Família",
                        "tempo_espera": row[3] or 15,
                        "altura_minima": row[4] or 1.0,
                        "altura_atracao": row[5] or 10.0,
                        "localizacao": row[6] or "Parque Principal",
                        "imagem": row[7] or "",
                    }
                    self.atracoes_data.append(atracao)

            # Adicionar atrações padrão se não houver no banco
            if not self.atracoes_data:
                self.atracoes_data = [
                    {
                        "nome": "Montanha Infinita",
                        "descricao": "Montanha-russa com loops e quedas vertiginosas",
                        "categoria": "Radical",
                        "tempo_espera": 25,
                        "altura_minima": 1.45,
                        "altura_atracao": 65.0,
                        "localizacao": "Zona Radical",
                        "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/montanha infinita.png",
                    },
                    {
                        "nome": "Torre Infinita",
                        "descricao": "Torre de queda livre com 80 metros de altura",
                        "categoria": "Radical",
                        "tempo_espera": 20,
                        "altura_minima": 1.40,
                        "altura_atracao": 80.0,
                        "localizacao": "Zona Aventura",
                        "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/torre infinita.png",
                    },
                    {
                        "nome": "Tsunami Tropical",
                        "descricao": "Simulador de tsunami com ondas artificiais",
                        "categoria": "Aquático",
                        "tempo_espera": 30,
                        "altura_minima": 1.30,
                        "altura_atracao": 25.0,
                        "localizacao": "Zona Aquática",
                        "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/tsunami tropical.png",
                    },
                    {
                        "nome": "Carrossel Encantado",
                        "descricao": "Carrossel clássico com cavalos mágicos",
                        "categoria": "Família",
                        "tempo_espera": 10,
                        "altura_minima": 0.90,
                        "altura_atracao": 8.0,
                        "localizacao": "Zona Família",
                        "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/carroceu encantado.png",
                    },
                ]

            print(f"✅ {len(self.atracoes_data)} atrações carregadas")

        except Exception as e:
            print(f"❌ Erro ao carregar atrações: {e}")

    def filtrar_categoria(self, categoria):
        """Filtra atrações por categoria"""
        try:
            self.categoria_selecionada = categoria
            self.carregar_todas_atracoes()
            print(f"🔍 Filtro aplicado: {categoria}")
        except Exception as e:
            print(f"❌ Erro ao filtrar categoria: {e}")

    def carregar_todas_atracoes(self):
        """Carrega e exibe atrações baseado no filtro atual"""
        try:
            if self.categoria_selecionada == "todas":
                atracoes_exibir = self.atracoes_data
            else:
                atracoes_exibir = [
                    a
                    for a in self.atracoes_data
                    if a["categoria"].lower() == self.categoria_selecionada.lower()
                ]

            self.exibir_atracoes(atracoes_exibir)
            print(f"📱 Exibindo {len(atracoes_exibir)} atrações")

        except Exception as e:
            print(f"❌ Erro ao carregar atrações: {e}")

    def exibir_atracoes(self, atracoes):
        """Exibe as atrações na interface com imagens reais"""
        try:
            container = self.ids.container_atracoes
            container.clear_widgets()

            if not atracoes:
                # Mensagem quando não há atrações
                from kivymd.uix.label import MDLabel

                no_results = MDLabel(
                    text="🔍 Nenhuma atração encontrada",
                    font_size="16sp",
                    theme_text_color="Secondary",
                    halign="center",
                    size_hint_y=None,
                    height="100dp",
                )
                container.add_widget(no_results)
                return

            # Criar cards das atrações
            for atracao in atracoes:
                card_atracao = self.criar_card_atracao_com_imagem(atracao)
                container.add_widget(card_atracao)

            print(f"✅ {len(atracoes)} atrações exibidas com imagens")

        except Exception as e:
            print(f"❌ Erro ao exibir atrações: {e}")

    def criar_card_atracao_com_imagem(self, atracao):
        """Cria um card moderno para a atração com imagem real"""
        try:
            from kivymd.uix.card import MDCard
            from kivymd.uix.boxlayout import MDBoxLayout
            from kivymd.uix.label import MDLabel
            from kivymd.uix.button import MDRaisedButton
            from kivymd.uix.fitimage import FitImage
            from kivymd.uix.chip import MDChip
            from kivy.metrics import dp

            # Card principal
            card = MDCard(
                size_hint=(1, None),
                height=dp(140),
                elevation=0,
                md_bg_color=[1, 1, 1, 1],
                radius=[15, 15, 15, 15],
                ripple_behavior=True,
                on_release=lambda x: self.abrir_detalhes_atracao(atracao["nome"]),
            )

            # Layout principal horizontal
            main_layout = MDBoxLayout(
                orientation="horizontal",
                padding=[dp(15), dp(15), dp(15), dp(15)],
                spacing=dp(15),
            )

            # Container da imagem real
            image_container = MDCard(
                size_hint_x=None,
                width=dp(100),
                elevation=0,
                md_bg_color=[0.95, 0.95, 0.95, 1],
                radius=[10, 10, 10, 10],
            )

            # Imagem real da atração
            try:
                imagem_path = atracao.get("imagem", "")
                if not imagem_path:
                    # Mapear imagens baseado no nome
                    nome_lower = atracao["nome"].lower()
                    if "montanha" in nome_lower:
                        imagem_path = "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/montanha infinita.png"
                    elif "torre" in nome_lower:
                        imagem_path = "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/torre infinita.png"
                    elif "tsunami" in nome_lower:
                        imagem_path = "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/tsunami tropical.png"
                    elif "carrossel" in nome_lower:
                        imagem_path = "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/carroceu encantado.png"
                    elif "rio" in nome_lower:
                        imagem_path = "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/rio_aventura_1.099Z.png"
                    elif "roda" in nome_lower:
                        imagem_path = "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/roda_gigante.405Z.png"
                    else:
                        imagem_path = "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/montanha infinita.png"

                imagem_atracao = FitImage(
                    source=imagem_path,
                    allow_stretch=True,
                    keep_ratio=True,
                )
                image_container.add_widget(imagem_atracao)

            except Exception as e:
                print(f"❌ Erro ao carregar imagem para {atracao['nome']}: {e}")
                # Fallback para ícone
                from kivymd.uix.label import MDIcon

                icon_categoria = MDIcon(
                    icon=self.get_categoria_icon(atracao["categoria"]),
                    theme_icon_color="Custom",
                    icon_color=self.get_categoria_icon_color(atracao["categoria"]),
                    halign="center",
                    valign="center",
                    font_size=dp(40),
                )
                image_container.add_widget(icon_categoria)

            # Container das informações
            info_layout = MDBoxLayout(orientation="vertical", spacing=dp(5))

            # Header com nome e categoria
            header_layout = MDBoxLayout(
                orientation="horizontal",
                spacing=dp(10),
                size_hint_y=None,
                height=dp(25),
            )

            nome_label = MDLabel(
                text=atracao["nome"],
                font_size=dp(16),
                bold=True,
                theme_text_color="Primary",
                size_hint_x=0.7,
                halign="left",
            )

            # Chip da categoria
            categoria_chip = MDChip(
                text=atracao["categoria"],
                size_hint_x=None,
                width=dp(70),
                height=dp(25),
                color=self.get_categoria_icon_color(atracao["categoria"]),
            )

            header_layout.add_widget(nome_label)
            header_layout.add_widget(categoria_chip)

            # Descrição
            desc_label = MDLabel(
                text=atracao["descricao"],
                font_size=dp(12),
                theme_text_color="Secondary",
                size_hint_y=None,
                height=dp(30),
                text_size=(None, None),
                halign="left",
            )

            # Informações técnicas
            info_tecnica_layout = MDBoxLayout(
                orientation="horizontal",
                spacing=dp(15),
                size_hint_y=None,
                height=dp(20),
            )

            # Tempo de espera
            tempo_layout = MDBoxLayout(
                orientation="horizontal",
                spacing=dp(5),
                size_hint_x=None,
                width=dp(80),
            )

            from kivymd.uix.label import MDIcon

            tempo_icon = MDIcon(
                icon="clock-outline",
                theme_icon_color="Custom",
                icon_color=[1, 0.6, 0.2, 1],
                size_hint_x=None,
                width=dp(16),
                font_size=dp(14),
            )

            tempo_label = MDLabel(
                text=f"{atracao['tempo_espera']} min",
                font_size=dp(11),
                theme_text_color="Secondary",
                halign="left",
            )

            tempo_layout.add_widget(tempo_icon)
            tempo_layout.add_widget(tempo_label)

            # Altura mínima
            altura_layout = MDBoxLayout(
                orientation="horizontal",
                spacing=dp(5),
                size_hint_x=None,
                width=dp(80),
            )

            altura_icon = MDIcon(
                icon="human-male-height",
                theme_icon_color="Custom",
                icon_color=[0.1, 0.4, 0.8, 1],
                size_hint_x=None,
                width=dp(16),
                font_size=dp(14),
            )

            altura_label = MDLabel(
                text=f"{atracao['altura_minima']:.2f}m",
                font_size=dp(11),
                theme_text_color="Secondary",
                halign="left",
            )

            altura_layout.add_widget(altura_icon)
            altura_layout.add_widget(altura_label)

            info_tecnica_layout.add_widget(tempo_layout)
            info_tecnica_layout.add_widget(altura_layout)

            # Botão de detalhes
            btn_detalhes = MDRaisedButton(
                text="Ver Detalhes",
                md_bg_color=[0.1, 0.4, 0.8, 1],
                theme_text_color="Custom",
                text_color=[1, 1, 1, 1],
                size_hint_y=None,
                height=dp(30),
                size_hint_x=None,
                width=dp(100),
                radius=[15, 15, 15, 15],
                elevation=0,
                font_size=dp(12),
                on_release=lambda x: self.abrir_detalhes_atracao(atracao["nome"]),
            )

            # Montar layout das informações
            info_layout.add_widget(header_layout)
            info_layout.add_widget(desc_label)
            info_layout.add_widget(info_tecnica_layout)
            info_layout.add_widget(btn_detalhes)

            # Montar layout principal
            main_layout.add_widget(image_container)
            main_layout.add_widget(info_layout)

            card.add_widget(main_layout)
            return card

        except Exception as e:
            print(f"❌ Erro ao criar card da atração: {e}")
            return MDCard(size_hint=(1, None), height=dp(100))

    def get_categoria_color(self, categoria):
        """Retorna a cor de fundo baseada na categoria"""
        cores = {
            "Radical": [0.9, 0.2, 0.2, 0.1],
            "Família": [0.7, 0.4, 0.9, 0.1],
            "Aquático": [0.2, 0.6, 0.9, 0.1],
            "Aventura": [0.2, 0.7, 0.3, 0.1],
            "Infantil": [1, 0.8, 0.2, 0.1],
        }
        return cores.get(categoria, [0.9, 0.9, 0.9, 0.1])

    def get_categoria_icon(self, categoria):
        """Retorna o ícone baseado na categoria"""
        icones = {
            "Radical": "roller-coaster",
            "Família": "horse-variant",
            "Aquático": "waves",
            "Aventura": "tower",
            "Infantil": "teddy-bear",
        }
        return icones.get(categoria, "star")

    def get_categoria_icon_color(self, categoria):
        """Retorna a cor do ícone baseada na categoria"""
        cores = {
            "Radical": [0.9, 0.2, 0.2, 1],
            "Família": [0.7, 0.4, 0.9, 1],
            "Aquático": [0.2, 0.6, 0.9, 1],
            "Aventura": [0.2, 0.7, 0.3, 1],
            "Infantil": [1, 0.8, 0.2, 1],
        }
        return cores.get(categoria, [0.5, 0.5, 0.5, 1])

    def toggle_filtros(self):
        """Abre/fecha o painel de filtros avançados"""
        try:
            painel = self.ids.painel_filtros_avancados

            if painel.height == 0:
                # Abrir painel
                painel.height = 280
                painel.opacity = 1
                self.filtros_avancados_aberto = True
                print("🔧 Painel de filtros avançados aberto")
            else:
                # Fechar painel
                painel.height = 0
                painel.opacity = 0
                self.filtros_avancados_aberto = False
                print("🔧 Painel de filtros avançados fechado")

        except Exception as e:
            print(f"❌ Erro ao alternar filtros: {e}")

    def aplicar_filtros_avancados(self):
        """Aplica os filtros avançados selecionados"""
        try:
            tempo_max = self.ids.slider_tempo_espera.value
            altura_max = self.ids.slider_altura_minima.value

            atracoes_filtradas = []
            for atracao in self.atracoes_data:
                tempo_ok = atracao["tempo_espera"] <= tempo_max
                altura_ok = atracao["altura_minima"] <= altura_max

                if tempo_ok and altura_ok:
                    atracoes_filtradas.append(atracao)

            print(
                f"🔧 Filtros aplicados: {len(atracoes_filtradas)} atrações encontradas"
            )

            # Fechar painel
            self.toggle_filtros()

        except Exception as e:
            print(f"❌ Erro ao aplicar filtros avançados: {e}")

    def limpar_filtros_avancados(self):
        """Limpa todos os filtros avançados"""
        try:
            self.ids.slider_tempo_espera.value = 30
            self.ids.slider_altura_minima.value = 1.5
            self.categoria_selecionada = "todas"

            # Resetar chips
            if hasattr(self.ids, "filtro_todas"):
                self.ids.filtro_todas.check = True

            self.carregar_todas_atracoes()
            print("🔧 Filtros avançados limpos")

        except Exception as e:
            print(f"❌ Erro ao limpar filtros: {e}")

    def abrir_detalhes_atracao(self, nome_atracao):
        """Abre a tela de detalhes da atração"""
        try:
            # Encontrar a atração
            atracao = next(
                (a for a in self.atracoes_data if a["nome"] == nome_atracao), None
            )

            if atracao:
                # Definir atração selecionada globalmente
                MeuApp.atracao_selecionada = atracao

                # Carregar dados na tela de detalhes
                tela_detalhes = self.manager.get_screen("detalhes_atracao")
                tela_detalhes.carregar_atracao(atracao)

                # Navegar para detalhes
                self.manager.current = "detalhes_atracao"
                print(f"📱 Abrindo detalhes: {nome_atracao}")
            else:
                print(f"❌ Atração '{nome_atracao}' não encontrada")

        except Exception as e:
            print(f"❌ Erro ao abrir detalhes: {e}")

    def ir_para_detalhes_atracao(self, nome_atracao):
        """Navega para os detalhes da atração (método de compatibilidade)"""
        self.abrir_detalhes_atracao(nome_atracao)


class TelaDetalhesAtracao(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.imagens_galeria = []
        self.atracao_atual = None

    def on_enter(self, *args):
        """Carrega os detalhes quando entra na tela"""
        self.carregar_detalhes()

    def voltar_atracoes(self):
        """Volta para a tela de atrações"""
        self.manager.current = "atracoes"

    def carregar_atracao(self, atracao_data):
        """Método chamado pelo mapa para carregar uma atração específica"""
        try:
            self.atracao_atual = atracao_data
            MeuApp.atracao_selecionada = atracao_data
            print(f"✅ Atração carregada: {atracao_data.get('nome', 'Desconhecida')}")
        except Exception as e:
            print(f"❌ Erro ao carregar atração: {e}")

    def carregar_detalhes(self):
        """Carrega os detalhes da atração selecionada"""
        try:
            # Usar atracao_atual se disponível, senão usar atracao_selecionada
            atracao = self.atracao_atual or getattr(MeuApp, "atracao_selecionada", None)

            if not atracao:
                print("⚠️ Nenhuma atração selecionada")
                return

            # Atualizar informações básicas com verificação de existência dos IDs
            self.atualizar_campo(
                "nome_atracao", atracao.get("nome", "Atração Desconhecida")
            )
            self.atualizar_campo(
                "descricao_atracao",
                atracao.get("descricao", "Descrição não disponível"),
            )

            # Campos específicos com formatação
            altura_min = atracao.get("altura_minima", atracao.get("altura_min", 1.0))
            self.atualizar_campo("altura_minima", f"{altura_min:.2f}m")

            tempo_espera = atracao.get("tempo_espera", 15)
            self.atualizar_campo("tempo_espera", f"{tempo_espera} min")

            duracao = atracao.get("duracao", "3 min")
            self.atualizar_campo("duracao_atracao", str(duracao))

            status = atracao.get("status", "Aberto")
            self.atualizar_campo("status_funcionamento", status)

            localizacao = atracao.get(
                "localizacao", atracao.get("categoria", "Zona Radical")
            )
            self.atualizar_campo("localizacao_atracao", localizacao)

            # Carregar imagens específicas da atração
            self.carregar_imagens_galeria(atracao.get("nome", ""))

            # Atualizar ícone de favorito
            self.atualizar_icone_favorito()

        except Exception as e:
            print(f"❌ Erro ao carregar detalhes da atração: {e}")

    def atualizar_campo(self, campo_id, valor):
        """Atualiza um campo específico se ele existir"""
        try:
            if hasattr(self.ids, campo_id):
                campo = getattr(self.ids, campo_id)
                if hasattr(campo, "text"):
                    campo.text = str(valor)
                    return True
            return False
        except Exception as e:
            print(f"⚠️ Erro ao atualizar campo {campo_id}: {e}")
            return False

    def carregar_imagens_galeria(self, nome_atracao):
        """Carrega as imagens específicas da galeria para cada atração"""
        try:
            # Mapeamento das imagens por atração (nomes exatos do banco de dados)
            imagens_por_atracao = {
                "Montanha Infinita": [
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes da Montanha Infinita/montanha_russa_1.881Z.png",
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes da Montanha Infinita/montanha_russa_2.245Z.png",
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes da Montanha Infinita/montanha_russa_3.869Z.png",
                ],
                "Torre Infinita": [
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes da Torre do Infinito/torre_infinita_1.553Z.png",
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes da Torre do Infinito/torre_infinita_2.345Z.png",
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes da Torre do Infinito/torre_infinita_3.536Z.png",
                ],
                "Tsunami Tropical": [
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes da Tsunami Tropical/tsunami_1.130Z.png",
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes da Tsunami Tropical/tsunami_2.537Z.png",
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes da Tsunami Tropical/tsunami_3.097Z.png",
                ],
                "Rio Aventura": [
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes de Rio Aventura/rio_aventura_1.099Z.png",
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes de Rio Aventura/rio_aventura_2.698Z.png",
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes de Rio Aventura/rio_aventura_3.971Z.png",
                ],
                "Carrossel Encantado": [
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes do Carrossel Encantado/carroceu_1.975Z.png",
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes do Carrossel Encantado/carroceu_2.470Z.png",
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes do Carrossel Encantado/carroceu_3.685Z.png",
                ],
                "Roda Gigante Infinity": [
                    "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/roda_gigante.405Z.png",
                    "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/roda_gigante.405Z.png",
                    "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/roda_gigante.405Z.png",
                ],
                # Nomes alternativos para compatibilidade
                "Montanha Russa Infinita": [
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes da Montanha Infinita/montanha_russa_1.881Z.png",
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes da Montanha Infinita/montanha_russa_2.245Z.png",
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes da Montanha Infinita/montanha_russa_3.869Z.png",
                ],
                "Cascata Azul": [
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes da Tsunami Tropical/tsunami_1.130Z.png",
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes da Tsunami Tropical/tsunami_2.537Z.png",
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes da Tsunami Tropical/tsunami_3.097Z.png",
                ],
                "Carrossel Mágico": [
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes do Carrossel Encantado/carroceu_1.975Z.png",
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes do Carrossel Encantado/carroceu_2.470Z.png",
                    "assets/imagens/imagens_interfaces_park/Atracoes/tela de detalhes/tela de detalhes do Carrossel Encantado/carroceu_3.685Z.png",
                ],
            }

            # Obter imagens para a atração atual
            imagens = imagens_por_atracao.get(nome_atracao, [])

            # Se não encontrar pelo nome exato, tentar busca parcial
            if not imagens:
                for nome_key, imgs in imagens_por_atracao.items():
                    if (
                        nome_atracao.lower() in nome_key.lower()
                        or nome_key.lower() in nome_atracao.lower()
                    ):
                        imagens = imgs
                        break

            # Fallback para imagens específicas da atração se não encontrar na galeria
            if not imagens:
                # Mapear para imagem principal da atração
                imagens_principais = {
                    "Montanha Infinita": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/montanha infinita.png",
                    "Torre Infinita": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/torre infinita.png",
                    "Tsunami Tropical": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/tsunami tropical.png",
                    "Rio Aventura": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/rio_aventura_1.099Z.png",
                    "Carrossel Encantado": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/carroceu encantado.png",
                    "Roda Gigante Infinity": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/roda_gigante.405Z.png",
                }

                imagem_principal = imagens_principais.get(nome_atracao)
                if imagem_principal and os.path.exists(imagem_principal):
                    imagens = [imagem_principal, imagem_principal, imagem_principal]
                else:
                    # Fallback final para montanha infinita
                    imagens = [
                        "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/montanha infinita.png",
                        "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/montanha infinita.png",
                        "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/montanha infinita.png",
                    ]

            self.imagens_galeria = imagens

            # Debug: mostrar quais imagens foram carregadas
            print(f"🖼️ Carregando imagens para '{nome_atracao}':")
            for i, img in enumerate(imagens, 1):
                status = "✅" if os.path.exists(img) else "❌"
                print(f"  {status} Imagem {i}: {os.path.basename(img)}")

            # Atualizar imagem principal
            if imagens and hasattr(self.ids, "imagem_atracao"):
                if os.path.exists(imagens[0]):
                    self.ids.imagem_atracao.source = imagens[0]
                    print(
                        f"✅ Imagem principal definida: {os.path.basename(imagens[0])}"
                    )
                else:
                    print(f"⚠️ Imagem principal não encontrada: {imagens[0]}")

            # Atualizar imagens da galeria
            self.atualizar_galeria_fotos(imagens)

        except Exception as e:
            print(f"❌ Erro ao carregar imagens da galeria: {e}")

    def atualizar_galeria_fotos(self, imagens):
        """Atualiza as fotos da galeria"""
        try:
            for i in range(3):  # Máximo 3 imagens
                foto_id = f"foto_{i+1}"
                if hasattr(self.ids, foto_id):
                    card = getattr(self.ids, foto_id)

                    # Verificar se há imagem disponível
                    if i < len(imagens) and os.path.exists(imagens[i]):
                        # Encontrar o FitImage dentro do MDCard
                        if hasattr(card, "children") and card.children:
                            for child in card.children:
                                if hasattr(child, "source"):
                                    child.source = imagens[i]
                                    break
                        card.opacity = 1
                        card.disabled = False
                    else:
                        # Ocultar card se não há imagem
                        card.opacity = 0.3
                        card.disabled = True

        except Exception as e:
            print(f"❌ Erro ao atualizar galeria: {e}")

    def abrir_imagem_completa(self, indice):
        """Abre a imagem em tela cheia"""
        try:
            if 0 <= indice < len(self.imagens_galeria):
                imagem_path = self.imagens_galeria[indice]

                if os.path.exists(imagem_path):
                    print(f"🖼️ Abrindo imagem: {imagem_path}")
                    self.criar_popup_imagem(imagem_path)
                else:
                    print(f"❌ Imagem não encontrada: {imagem_path}")
            else:
                print(f"❌ Índice inválido: {indice}")

        except Exception as e:
            print(f"❌ Erro ao abrir imagem: {e}")

    def criar_popup_imagem(self, imagem_path):
        """Cria um popup para mostrar a imagem em tela cheia"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.button import MDFlatButton
            from kivymd.uix.fitimage import FitImage
            from kivymd.uix.boxlayout import MDBoxLayout

            # Criar layout para a imagem
            layout = MDBoxLayout(
                orientation="vertical", size_hint_y=None, height="400dp"
            )

            # Adicionar imagem
            imagem = FitImage(source=imagem_path, size_hint_y=None, height="400dp")
            layout.add_widget(imagem)

            # Criar dialog
            dialog = MDDialog(
                type="custom",
                content_cls=layout,
                buttons=[
                    MDFlatButton(
                        text="FECHAR",
                        theme_text_color="Custom",
                        text_color=[0.13, 0.45, 0.85, 1],
                        on_release=lambda x: dialog.dismiss(),
                    )
                ],
            )
            dialog.open()

        except Exception as e:
            print(f"❌ Erro ao criar popup de imagem: {e}")

    def abrir_mapa_completo(self):
        """Abre o mapa com a localização da atração"""
        try:
            # Definir a atração atual no mapa se possível
            if self.atracao_atual:
                # Você pode implementar lógica para destacar a atração no mapa
                pass

            self.manager.current = "mapa"
            print("🗺️ Navegando para o mapa")

        except Exception as e:
            print(f"❌ Erro ao abrir mapa: {e}")

    def toggle_favorito(self):
        """Adiciona ou remove a atração dos favoritos"""
        try:
            if not hasattr(MeuApp, "usuario_logado") or not MeuApp.usuario_logado:
                print("⚠️ Usuário não logado")
                self.mostrar_mensagem_login()
                return

            atracao = self.atracao_atual or getattr(MeuApp, "atracao_selecionada", None)

            if not atracao:
                print("⚠️ Nenhuma atração selecionada")
                return

            usuario_id = MeuApp.usuario_logado["id"]
            nome_atracao = atracao["nome"]

            # Verificar se já está nos favoritos
            check_query = """
                SELECT COUNT(*) FROM favoritos 
                WHERE usuario_id = ? AND atracao_nome = ?
            """
            result = DatabaseManager.execute_query(
                check_query, (usuario_id, nome_atracao), fetch=True
            )

            if result and result[0][0] > 0:
                # Remover dos favoritos
                delete_query = """
                    DELETE FROM favoritos 
                    WHERE usuario_id = ? AND atracao_nome = ?
                """
                success = DatabaseManager.execute_query(
                    delete_query, (usuario_id, nome_atracao)
                )
                if success is not None:
                    print(f"💔 {nome_atracao} removida dos favoritos")
                    self.atualizar_icone_favorito(False)
            else:
                # Adicionar aos favoritos
                insert_query = """
                    INSERT INTO favoritos (usuario_id, atracao_nome) 
                    VALUES (?, ?)
                """
                success = DatabaseManager.execute_query(
                    insert_query, (usuario_id, nome_atracao)
                )
                if success is not None:
                    print(f"❤️ {nome_atracao} adicionada aos favoritos")
                    self.atualizar_icone_favorito(True)

        except Exception as e:
            print(f"❌ Erro ao gerenciar favorito: {e}")

    def atualizar_icone_favorito(self, is_favorito=None):
        """Atualiza o ícone de favorito baseado no status atual"""
        try:
            if not hasattr(MeuApp, "usuario_logado") or not MeuApp.usuario_logado:
                return

            atracao = self.atracao_atual or getattr(MeuApp, "atracao_selecionada", None)
            if not atracao:
                return

            # Se não foi especificado, verificar no banco
            if is_favorito is None:
                usuario_id = MeuApp.usuario_logado["id"]
                nome_atracao = atracao["nome"]

                check_query = """
                    SELECT COUNT(*) FROM favoritos 
                    WHERE usuario_id = ? AND atracao_nome = ?
                """
                result = DatabaseManager.execute_query(
                    check_query, (usuario_id, nome_atracao), fetch=True
                )
                is_favorito = result and result[0][0] > 0

            # Atualizar ícone na toolbar (se existir)
            # Nota: Isso dependeria da implementação específica da toolbar
            print(f"{'❤️' if is_favorito else '🤍'} Status favorito atualizado")

        except Exception as e:
            print(f"❌ Erro ao atualizar ícone favorito: {e}")

    def mostrar_mensagem_login(self):
        """Mostra mensagem pedindo para fazer login"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.button import MDFlatButton

            dialog = MDDialog(
                title="Login Necessário",
                text="Você precisa fazer login para adicionar atrações aos favoritos.",
                buttons=[
                    MDFlatButton(
                        text="CANCELAR",
                        theme_text_color="Custom",
                        text_color=[0.5, 0.5, 0.5, 1],
                        on_release=lambda x: dialog.dismiss(),
                    ),
                    MDFlatButton(
                        text="FAZER LOGIN",
                        theme_text_color="Custom",
                        text_color=[0.13, 0.45, 0.85, 1],
                        on_release=lambda x: self.ir_para_login(dialog),
                    ),
                ],
            )
            dialog.open()

        except Exception as e:
            print(f"❌ Erro ao mostrar mensagem de login: {e}")

    def ir_para_login(self, dialog):
        """Navega para a tela de login"""
        try:
            dialog.dismiss()
            self.manager.current = "login"
        except Exception as e:
            print(f"❌ Erro ao navegar para login: {e}")


class TelaAtracoesFavoritas(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.atracoes_data = []

    def on_enter(self, *args):
        """Carrega os favoritos quando entra na tela"""
        self.carregar_atracoes_data()
        self.carregar_favoritos()

    def voltar_minha_conta(self):
        """Volta para a tela Minha Conta"""
        self.manager.current = "minha_conta"

    def carregar_atracoes_data(self):
        """Carrega os dados das atrações (mesmo do TelaAtracoes)"""
        self.atracoes_data = [
            {
                "nome": "Montanha Infinita",
                "categoria": "Radical",
                "altura_min": 1.40,
                "tempo_espera": 15,
                "descricao": "Uma das montanhas-russas mais radicais do parque com loops e quedas de tirar o fôlego.",
                "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/montanha infinita.png",
                "status": "Aberto",
                "duracao": "3 min",
                "intensidade": "Alta",
                "horarios": "09:00 - 18:00",
            },
            {
                "nome": "Tsunami Tropical",
                "categoria": "Aquático",
                "altura_min": 1.00,
                "tempo_espera": 20,
                "descricao": "Prepare-se para se molhar nesta emocionante atração aquática com quedas e curvas.",
                "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/tsunami tropical.png",
                "status": "Aberto",
                "duracao": "5 min",
                "intensidade": "Média",
                "horarios": "10:00 - 17:00",
            },
            {
                "nome": "Torre do Infinito",
                "categoria": "Radical",
                "altura_min": 1.30,
                "tempo_espera": 10,
                "descricao": "Torre de queda livre que te leva às alturas e depois desce em alta velocidade. Adrenalina pura!",
                "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/torre infinita.png",
                "status": "Aberto",
                "duracao": "2 min",
                "intensidade": "Extrema",
                "horarios": "09:30 - 18:30",
            },
            {
                "nome": "Carrossel Encantado",
                "categoria": "Família",
                "altura_min": 0.90,
                "tempo_espera": 5,
                "descricao": "Um clássico carrossel mágico perfeito para toda a família se divertir.",
                "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/carroceu encantado.png",
                "status": "Aberto",
                "duracao": "4 min",
                "intensidade": "Baixa",
                "horarios": "09:00 - 19:00",
            },
            {
                "nome": "Rio Aventura",
                "categoria": "Família",
                "altura_min": 1.00,
                "tempo_espera": 12,
                "descricao": "Uma aventura aquática tranquila pelos rios do parque com paisagens incríveis.",
                "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/rio aventura.png",
                "status": "Aberto",
                "duracao": "8 min",
                "intensidade": "Baixa",
                "horarios": "09:00 - 18:00",
            },
            {
                "nome": "Roda Gigante Panorâmica",
                "categoria": "Família",
                "altura_min": 0.80,
                "tempo_espera": 8,
                "descricao": "Vista panorâmica incrível de todo o parque a 60 metros de altura.",
                "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/torre infinita.png",
                "status": "Aberto",
                "duracao": "12 min",
                "intensidade": "Baixa",
                "horarios": "09:00 - 20:00",
            },
            {
                "nome": "Cascata Azul",
                "categoria": "Aquático",
                "altura_min": 1.10,
                "tempo_espera": 18,
                "descricao": "Tobogã aquático com curvas radicais e descidas emocionantes em meio à natureza.",
                "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/tsunami tropical.png",
                "status": "Aberto",
                "duracao": "4 min",
                "intensidade": "Média",
                "horarios": "10:00 - 17:00",
            },
            {
                "nome": "Montanha Russa Infinita",
                "categoria": "Radical",
                "altura_min": 1.45,
                "tempo_espera": 25,
                "descricao": "Montanha-russa com loops duplos e inversões extremas para os mais corajosos.",
                "imagem": "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/montanha infinita.png",
                "status": "Aberto",
                "duracao": "3 min",
                "intensidade": "Extrema",
                "horarios": "09:00 - 18:00",
            },
        ]

    def carregar_favoritos(self):
        """Carrega e exibe as atrações favoritas do usuário"""
        try:
            container = self.ids.favoritos_container
            container.clear_widgets()

            if not hasattr(MeuApp, "usuario_logado") or not MeuApp.usuario_logado:
                self.mostrar_mensagem_vazia("Faça login para ver seus favoritos")
                return

            # Buscar favoritos do usuário
            query = """
                SELECT atracao_nome FROM favoritos 
                WHERE usuario_id = ?
                ORDER BY data_adicao DESC
            """
            result = DatabaseManager.execute_query(
                query, (MeuApp.usuario_logado["id"],), fetch=True
            )

            if not result:
                self.mostrar_mensagem_vazia()
                return

            # Filtrar atrações favoritas
            nomes_favoritos = [row[0] for row in result]
            atracoes_favoritas = [
                atracao
                for atracao in self.atracoes_data
                if atracao["nome"] in nomes_favoritos
            ]

            if not atracoes_favoritas:
                self.mostrar_mensagem_vazia()
                return

            # Ocultar mensagem vazia
            self.ids.mensagem_vazia.opacity = 0

            # Criar cards para cada atração favorita
            for atracao in atracoes_favoritas:
                card = self.criar_card_favorito(atracao)
                container.add_widget(card)

            print(f"✅ Carregados {len(atracoes_favoritas)} favoritos")

        except Exception as e:
            print(f"❌ Erro ao carregar favoritos: {e}")
            self.mostrar_mensagem_vazia("Erro ao carregar favoritos")

    def mostrar_mensagem_vazia(self, texto=None):
        """Mostra mensagem quando não há favoritos"""
        if texto is None:
            texto = "Você ainda não tem atrações favoritas.\nToque no coração das atrações para adicioná-las aqui!"

        self.ids.mensagem_vazia.text = texto
        self.ids.mensagem_vazia.opacity = 1

    def criar_card_favorito(self, atracao):
        """Cria um card para atração favorita com layout otimizado"""
        from kivymd.uix.card import MDCard
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.label import MDLabel
        from kivymd.uix.button import MDIconButton
        from kivymd.uix.fitimage import FitImage
        from kivy.uix.relativelayout import RelativeLayout
        from kivymd.uix.gridlayout import MDGridLayout

        # Card principal
        card = MDCard(
            size_hint_y=None,
            height="350dp",
            elevation=4,
            radius=[15, 15, 15, 15],
            md_bg_color=[1, 1, 1, 1],
            padding=0,
            ripple_behavior=True,
        )

        # Layout principal - IMAGEM NO TOPO, INFORMAÇÕES ABAIXO
        main_layout = MDBoxLayout(orientation="vertical", spacing=0)

        # ÁREA DA IMAGEM (60% do card)
        image_container = RelativeLayout(size_hint_y=0.6, height="210dp")

        # Imagem da atração
        try:
            if os.path.exists(atracao["imagem"]):
                image = FitImage(
                    source=atracao["imagem"],
                    radius=[15, 15, 0, 0],
                    allow_stretch=True,
                    keep_ratio=True,
                )
            else:
                image = MDLabel(
                    text="Imagem não disponível",
                    halign="center",
                    theme_text_color="Secondary",
                )
        except:
            image = MDLabel(
                text="Imagem não disponível",
                halign="center",
                theme_text_color="Secondary",
            )

        image_container.add_widget(image)

        # Botão de remover favorito (coração preenchido azul)
        btn_favorito = MDIconButton(
            icon="heart",
            theme_icon_color="Custom",
            icon_color=[0.13, 0.45, 0.85, 1],
            size_hint=[None, None],
            size=["40dp", "40dp"],
            pos_hint={"right": 0.95, "top": 0.9},
            md_bg_color=[1, 1, 1, 0.9],
            radius=[20, 20, 20, 20],
            elevation=2,
        )
        btn_favorito.bind(on_release=lambda x: self.remover_favorito(atracao["nome"]))
        image_container.add_widget(btn_favorito)

        # Badge de categoria
        categoria_card = MDCard(
            size_hint=[None, None],
            size=["80dp", "25dp"],
            pos_hint={"left": 0.05, "top": 0.9},
            elevation=2,
            radius=[12, 12, 12, 12],
            md_bg_color=[0.13, 0.45, 0.85, 1],
        )

        categoria_label = MDLabel(
            text=atracao["categoria"],
            font_size="10sp",
            bold=True,
            halign="center",
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1],
        )
        categoria_card.add_widget(categoria_label)
        image_container.add_widget(categoria_card)

        main_layout.add_widget(image_container)

        # ÁREA DE INFORMAÇÕES (40% do card)
        info_layout = MDBoxLayout(
            orientation="vertical",
            padding=["15dp", "12dp", "15dp", "10dp"],
            spacing="8dp",
            size_hint_y=0.4,
            height="140dp",
        )

        # Nome da atração
        nome_label = MDLabel(
            text=atracao["nome"],
            font_size="18sp",
            bold=True,
            theme_text_color="Primary",
            size_hint_y=None,
            height="25dp",
            halign="center",
        )
        info_layout.add_widget(nome_label)

        # Descrição
        desc_label = MDLabel(
            text=atracao["descricao"],
            font_size="13sp",
            theme_text_color="Secondary",
            size_hint_y=None,
            height="35dp",
            text_size=(None, None),
            halign="center",
            valign="top",
        )
        info_layout.add_widget(desc_label)

        # Grid com informações detalhadas
        info_grid = MDGridLayout(
            cols=2,
            spacing="10dp",
            size_hint_y=None,
            height="50dp",
            adaptive_height=True,
        )

        # Horários
        horarios_box = MDBoxLayout(
            orientation="horizontal", spacing="5dp", size_hint_y=None, height="20dp"
        )

        from kivymd.uix.label import MDIcon

        horarios_box.add_widget(
            MDIcon(
                icon="clock-outline",
                theme_icon_color="Custom",
                icon_color=[0.13, 0.45, 0.85, 1],
                size_hint_x=None,
                width="20dp",
            )
        )

        horarios_box.add_widget(
            MDLabel(
                text=atracao.get("horarios", "09:00 - 18:00"),
                font_size="12sp",
                theme_text_color="Secondary",
            )
        )

        info_grid.add_widget(horarios_box)

        # Altura mínima
        altura_box = MDBoxLayout(
            orientation="horizontal", spacing="5dp", size_hint_y=None, height="20dp"
        )

        altura_box.add_widget(
            MDIcon(
                icon="human-male-height",
                theme_icon_color="Custom",
                icon_color=[0.13, 0.45, 0.85, 1],
                size_hint_x=None,
                width="20dp",
            )
        )

        altura_box.add_widget(
            MDLabel(
                text=f"Min: {atracao['altura_min']:.2f}m",
                font_size="12sp",
                theme_text_color="Secondary",
            )
        )

        info_grid.add_widget(altura_box)

        # Tempo de espera
        espera_box = MDBoxLayout(
            orientation="horizontal", spacing="5dp", size_hint_y=None, height="20dp"
        )

        espera_box.add_widget(
            MDIcon(
                icon="timer-outline",
                theme_icon_color="Custom",
                icon_color=[0.13, 0.45, 0.85, 1],
                size_hint_x=None,
                width="20dp",
            )
        )

        espera_box.add_widget(
            MDLabel(
                text=f"Espera: {atracao['tempo_espera']}min",
                font_size="12sp",
                theme_text_color="Secondary",
            )
        )

        info_grid.add_widget(espera_box)

        # Intensidade
        intensidade_box = MDBoxLayout(
            orientation="horizontal", spacing="5dp", size_hint_y=None, height="20dp"
        )

        intensidade_box.add_widget(
            MDIcon(
                icon="speedometer",
                theme_icon_color="Custom",
                icon_color=[0.13, 0.45, 0.85, 1],
                size_hint_x=None,
                width="20dp",
            )
        )

        intensidade_box.add_widget(
            MDLabel(
                text=atracao["intensidade"],
                font_size="12sp",
                theme_text_color="Secondary",
            )
        )

        info_grid.add_widget(intensidade_box)

        info_layout.add_widget(info_grid)
        main_layout.add_widget(info_layout)
        card.add_widget(main_layout)

        return card

    def remover_favorito(self, nome_atracao):
        """Remove uma atração dos favoritos"""
        if not hasattr(MeuApp, "usuario_logado") or not MeuApp.usuario_logado:
            return

        delete_query = """
            DELETE FROM favoritos 
            WHERE usuario_id = ? AND atracao_nome = ?
        """
        success = DatabaseManager.execute_query(
            delete_query, (MeuApp.usuario_logado["id"], nome_atracao)
        )

        if success is not None:
            print(f"✅ {nome_atracao} removido dos favoritos")
            # Recarregar a lista
            self.carregar_favoritos()


# Placeholder classes for other screens
class TelaSubmenu(Screen):
    """Tela de submenu principal redesenhada"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def on_enter(self, *args):
        """Executado quando entra na tela"""
        pass


class TelaReservaHotel(Screen):
    """Nova tela de reserva de hotel"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.hoteis_disponiveis = []
        self.hotel_selecionado = None

    def on_enter(self, *args):
        """Executado quando entra na tela"""
        self.carregar_hoteis_iniciais()

    def carregar_hoteis_iniciais(self):
        """Carrega a lista inicial de hotéis"""
        try:
            self.hoteis_disponiveis = [
                {
                    "nome": "Infinity Resort",
                    "categoria": "5 estrelas",
                    "descricao": "Hotel de luxo com vista para o parque",
                    "preco_base": 450.00,
                    "amenidades": ["wifi", "piscina", "restaurante", "estacionamento"],
                    "avaliacao": 4.8,
                    "disponivel": True,
                },
                {
                    "nome": "Park Hotel",
                    "categoria": "4 estrelas",
                    "descricao": "Hotel confortável próximo às atrações",
                    "preco_base": 280.00,
                    "amenidades": ["wifi", "restaurante", "estacionamento"],
                    "avaliacao": 4.3,
                    "disponivel": True,
                },
                {
                    "nome": "Budget Inn",
                    "categoria": "3 estrelas",
                    "descricao": "Opção econômica com boa localização",
                    "preco_base": 150.00,
                    "amenidades": ["wifi", "estacionamento"],
                    "avaliacao": 3.9,
                    "disponivel": True,
                },
            ]
            print(f"✅ {len(self.hoteis_disponiveis)} hotéis carregados")
        except Exception as e:
            print(f"❌ Erro ao carregar hotéis: {e}")

    def buscar_hoteis(self):
        """Busca hotéis baseado nos critérios selecionados"""
        try:
            # Validar datas
            checkin = self.ids.data_checkin.text.strip()
            checkout = self.ids.data_checkout.text.strip()
            adultos = self.ids.num_adultos.text.strip()
            criancas = self.ids.num_criancas.text.strip()

            if not checkin or not checkout:
                self.mostrar_mensagem(
                    "Por favor, preencha as datas de check-in e check-out"
                )
                return

            if not adultos:
                adultos = "2"
                self.ids.num_adultos.text = adultos

            if not criancas:
                criancas = "0"
                self.ids.num_criancas.text = criancas

            print(
                f"🔍 Buscando hotéis para {checkin} - {checkout}, {adultos} adultos, {criancas} crianças"
            )
            self.mostrar_mensagem("Busca realizada! Hotéis disponíveis abaixo.")

        except Exception as e:
            print(f"❌ Erro na busca: {e}")
            self.mostrar_mensagem("Erro ao buscar hotéis. Tente novamente.")

    def selecionar_hotel(self, nome_hotel):
        """Seleciona um hotel específico"""
        try:
            hotel = next(
                (h for h in self.hoteis_disponiveis if h["nome"] == nome_hotel), None
            )
            if hotel:
                self.hotel_selecionado = hotel
                print(f"🏨 Hotel selecionado: {nome_hotel}")
                self.mostrar_mensagem(f"Hotel {nome_hotel} selecionado!")
            else:
                print(f"❌ Hotel {nome_hotel} não encontrado")
        except Exception as e:
            print(f"❌ Erro ao selecionar hotel: {e}")

    def ver_detalhes_hotel(self, nome_hotel):
        """Abre os detalhes completos do hotel"""
        try:
            hotel = next(
                (h for h in self.hoteis_disponiveis if h["nome"] == nome_hotel), None
            )
            if hotel:
                self.hotel_selecionado = hotel
                # Navegar para tela de detalhes (implementar se necessário)
                print(f"📋 Abrindo detalhes do {nome_hotel}")
                self.mostrar_detalhes_popup(hotel)
            else:
                print(f"❌ Hotel {nome_hotel} não encontrado")
        except Exception as e:
            print(f"❌ Erro ao ver detalhes: {e}")

    def mostrar_detalhes_popup(self, hotel):
        """Mostra popup com detalhes do hotel"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.boxlayout import MDBoxLayout
            from kivymd.uix.label import MDLabel
            from kivymd.uix.button import MDRaisedButton, MDFlatButton

            content = MDBoxLayout(
                orientation="vertical",
                spacing="10dp",
                size_hint_y=None,
                height="300dp",
                padding=["10dp", "10dp", "10dp", "10dp"],
            )

            # Nome e categoria
            content.add_widget(
                MDLabel(
                    text=f"{hotel['nome']} - {hotel['categoria']}",
                    font_size="18sp",
                    bold=True,
                    theme_text_color="Primary",
                    size_hint_y=None,
                    height="30dp",
                )
            )

            # Descrição
            content.add_widget(
                MDLabel(
                    text=hotel["descricao"],
                    font_size="14sp",
                    theme_text_color="Secondary",
                    size_hint_y=None,
                    height="40dp",
                    text_size=(None, None),
                )
            )

            # Preço
            content.add_widget(
                MDLabel(
                    text=f"A partir de R$ {hotel['preco_base']:.2f}/noite",
                    font_size="16sp",
                    bold=True,
                    theme_text_color="Custom",
                    text_color=[0.2, 0.7, 0.3, 1],
                    size_hint_y=None,
                    height="30dp",
                )
            )

            # Avaliação
            content.add_widget(
                MDLabel(
                    text=f"⭐ {hotel['avaliacao']}/5.0",
                    font_size="14sp",
                    theme_text_color="Primary",
                    size_hint_y=None,
                    height="25dp",
                )
            )

            # Amenidades
            amenidades_text = "Amenidades: " + ", ".join(hotel["amenidades"])
            content.add_widget(
                MDLabel(
                    text=amenidades_text,
                    font_size="12sp",
                    theme_text_color="Secondary",
                    size_hint_y=None,
                    height="40dp",
                    text_size=(None, None),
                )
            )

            # Botão reservar
            btn_reservar = MDRaisedButton(
                text="Reservar Agora",
                md_bg_color=[0.1, 0.4, 0.8, 1],
                theme_text_color="Custom",
                text_color=[1, 1, 1, 1],
                size_hint_y=None,
                height="40dp",
                on_release=lambda x: self.iniciar_reserva(hotel),
            )
            content.add_widget(btn_reservar)

            self.dialog_detalhes = MDDialog(
                title="Detalhes do Hotel",
                type="custom",
                content_cls=content,
                buttons=[
                    MDFlatButton(
                        text="FECHAR",
                        theme_text_color="Custom",
                        text_color=[0.5, 0.5, 0.5, 1],
                        on_release=lambda x: self.dialog_detalhes.dismiss(),
                    )
                ],
            )
            self.dialog_detalhes.open()

        except Exception as e:
            print(f"❌ Erro ao mostrar detalhes: {e}")

    def iniciar_reserva(self, hotel):
        """Inicia o processo de reserva"""
        try:
            self.dialog_detalhes.dismiss()
            self.hotel_selecionado = hotel
            print(f"🎯 Iniciando reserva para {hotel['nome']}")
            self.mostrar_mensagem(f"Reserva iniciada para {hotel['nome']}!")
            # Aqui você pode navegar para uma tela de pagamento/confirmação
        except Exception as e:
            print(f"❌ Erro ao iniciar reserva: {e}")

    def mostrar_mensagem(self, mensagem):
        """Mostra uma mensagem para o usuário"""
        try:
            from kivymd.uix.snackbar import Snackbar

            Snackbar(text=mensagem).open()
        except Exception as e:
            print(f"📱 {mensagem}")
            print(f"❌ Erro ao mostrar snackbar: {e}")


class PopupAtracao(Popup):
    """Popup personalizado para mostrar informações das atrações"""

    def __init__(self, atracao_data, tela_mapa, **kwargs):
        super().__init__(**kwargs)
        self.atracao_data = atracao_data
        self.tela_mapa = tela_mapa
        self.carregar_dados_atracao()

    def carregar_dados_atracao(self):
        """Carrega os dados da atração no popup"""
        try:
            if hasattr(self.ids, "nome_atracao_popup"):
                self.ids.nome_atracao_popup.text = self.atracao_data.get(
                    "nome", "Atração"
                )

            if hasattr(self.ids, "descricao_atracao_popup"):
                self.ids.descricao_atracao_popup.text = self.atracao_data.get(
                    "descricao", "Descrição não disponível"
                )

            if hasattr(self.ids, "tempo_espera_badge"):
                tempo = self.atracao_data.get("tempo_espera", 15)
                self.ids.tempo_espera_badge.text = f"{tempo} min"

            if hasattr(self.ids, "altura_minima_popup"):
                altura = self.atracao_data.get("altura_minima", 1.0)
                self.ids.altura_minima_popup.text = f"{altura:.2f}m"

            if hasattr(self.ids, "duracao_atracao_popup"):
                duracao = self.atracao_data.get("duracao", "3 min")
                self.ids.duracao_atracao_popup.text = str(duracao)

            # Carregar imagem se disponível
            if hasattr(self.ids, "imagem_atracao_popup"):
                imagem_path = self.atracao_data.get(
                    "imagem",
                    "assets/imagens/imagens_interfaces_park/Atracoes/pagina de atracao/montanha infinita.png",
                )
                if os.path.exists(imagem_path):
                    self.ids.imagem_atracao_popup.source = imagem_path

        except Exception as e:
            print(f"❌ Erro ao carregar dados da atração: {e}")

    def ir_para_detalhes(self):
        """Navega para a tela de detalhes da atração"""
        try:
            self.dismiss()
            if self.tela_mapa and self.tela_mapa.manager:
                tela_detalhes = self.tela_mapa.manager.get_screen("detalhes_atracao")
                tela_detalhes.carregar_atracao(self.atracao_data)
                self.tela_mapa.manager.current = "detalhes_atracao"
        except Exception as e:
            print(f"❌ Erro ao ir para detalhes: {e}")

    def mostrar_direcoes(self):
        """Mostra direções para a atração"""
        try:
            self.dismiss()
            print(
                f"🗺️ Mostrando direções para {self.atracao_data.get('nome', 'atração')}"
            )
            # Implementar sistema de direções
        except Exception as e:
            print(f"❌ Erro ao mostrar direções: {e}")


class TelaMapa(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.pontos_interesse = []
        self.filtros_ativos = {
            "atracoes": True,
            "restaurantes": True,
            "lojas": False,
            "servicos": False,
        }
        self.local_selecionado = None
        self._zoom_level = 1.0

    def on_enter(self, *args):
        """Carrega o mapa quando entra na tela"""
        self.carregar_pontos_interesse()
        self.inicializar_pontos_interativos()
        self.configurar_atualizacao_automatica()
        self.atualizar_tempos_espera()

    def carregar_pontos_interesse(self):
        """Carrega os pontos de interesse do parque do banco de dados"""
        try:
            # Buscar atrações do banco
            atracoes_query = "SELECT nome, descricao, categoria, tempo_espera, altura_minima FROM atracoes WHERE status = 'ativo'"
            atracoes_result = DatabaseManager.execute_query(atracoes_query, fetch=True)

            self.pontos_interesse = []

            # Adicionar atrações
            if atracoes_result:
                for row in atracoes_result:
                    self.pontos_interesse.append(
                        {
                            "nome": row[0],
                            "tipo": "atracao",
                            "categoria": row[2] if row[2] else "Família",
                            "descricao": (
                                row[1] if row[1] else "Atração emocionante do parque"
                            ),
                            "tempo_espera": row[3] if row[3] else 15,
                            "altura_minima": row[4] if row[4] else 1.0,
                        }
                    )

            # Adicionar pontos fixos do parque baseados na imagem de referência
            pontos_fixos = [
                {
                    "nome": "Tropical Tower",
                    "tipo": "atracao",
                    "categoria": "Aventura",
                    "descricao": "Torre de aventura com vista panorâmica do parque e atividades radicais",
                    "tempo_espera": 15,
                    "altura_minima": 1.20,
                },
                {
                    "nome": "Central Section",
                    "tipo": "atracao",
                    "categoria": "Família",
                    "descricao": "Castelo central com atrações para toda a família e shows temáticos",
                    "tempo_espera": 20,
                    "altura_minima": 0.90,
                },
                {
                    "nome": "Affintide Tower",
                    "tipo": "atracao",
                    "categoria": "Aquático",
                    "descricao": "Torre aquática com tobogãs e piscinas temáticas",
                    "tempo_espera": 25,
                    "altura_minima": 1.10,
                },
                {
                    "nome": "Tropical Tsunami",
                    "tipo": "atracao",
                    "categoria": "Aquático",
                    "descricao": "Simulador de tsunami com ondas artificiais e efeitos especiais",
                    "tempo_espera": 30,
                    "altura_minima": 1.30,
                },
                {
                    "nome": "Food Source",
                    "tipo": "restaurante",
                    "categoria": "Alimentação",
                    "descricao": "Praça de alimentação com diversas opções culinárias",
                    "horario": "09:00 - 21:00",
                },
                {
                    "nome": "Commodatia Zone",
                    "tipo": "loja",
                    "categoria": "Compras",
                    "descricao": "Zona comercial com lojas temáticas e souvenirs exclusivos",
                    "horario": "09:00 - 20:00",
                },
                {
                    "nome": "Banheiros Norte",
                    "tipo": "banheiro",
                    "categoria": "Serviços",
                    "descricao": "Banheiros com acessibilidade e fraldário",
                    "acessibilidade": True,
                },
                {
                    "nome": "Primeiros Socorros",
                    "tipo": "primeiros_socorros",
                    "categoria": "Emergência",
                    "descricao": "Posto médico com atendimento 24h",
                    "telefone": "(11) 9999-9999",
                },
            ]

            self.pontos_interesse.extend(pontos_fixos)
            print(f"✅ Carregados {len(self.pontos_interesse)} pontos de interesse")

        except Exception as e:
            print(f"❌ Erro ao carregar pontos de interesse: {e}")
            # Fallback com dados básicos
            self.pontos_interesse = [
                {
                    "nome": "Montanha Infinita",
                    "tipo": "atracao",
                    "categoria": "Radical",
                    "descricao": "Montanha-russa com loops e quedas vertiginosas",
                    "tempo_espera": 25,
                    "altura_minima": 1.45,
                }
            ]

    def inicializar_pontos_interativos(self):
        """Inicializa os pontos interativos do mapa"""
        try:
            # Aplicar filtros iniciais
            self.aplicar_filtros_visuais()
            print("✅ Pontos interativos inicializados")
        except Exception as e:
            print(f"❌ Erro ao inicializar pontos: {e}")

    def abrir_popup_atracao(self, nome_atracao):
        """Abre popup com informações da atração"""
        try:
            # Buscar dados da atração
            atracao = next(
                (
                    p
                    for p in self.pontos_interesse
                    if p["nome"] == nome_atracao and p["tipo"] == "atracao"
                ),
                None,
            )

            if atracao:
                self.local_selecionado = atracao

                # Criar e abrir popup
                popup = criar_popup_atracao(atracao, self)
                if popup:
                    popup.open()
                else:
                    # Fallback para painel de informações
                    self.mostrar_painel_info(atracao)
            else:
                print(f"❌ Atração '{nome_atracao}' não encontrada")

        except Exception as e:
            print(f"❌ Erro ao abrir popup da atração: {e}")
            # Fallback para painel de informações
            if "atracao" in locals():
                self.mostrar_painel_info(atracao)

    def abrir_popup_local(self, nome_local, tipo_local):
        """Abre popup com informações de um local (restaurante, loja, etc.)"""
        try:
            # Buscar dados do local
            local = next(
                (
                    p
                    for p in self.pontos_interesse
                    if p["nome"] == nome_local and p["tipo"] == tipo_local
                ),
                None,
            )

            if local:
                self.local_selecionado = local
                self.mostrar_painel_info(local)
            else:
                print(f"❌ Local '{nome_local}' não encontrado")

        except Exception as e:
            print(f"❌ Erro ao abrir popup do local: {e}")

    def mostrar_painel_info(self, local):
        """Mostra o painel de informações do local selecionado"""
        try:
            painel = self.ids.painel_info

            # Atualizar informações do painel
            self.ids.nome_local_selecionado.text = local["nome"]
            self.ids.descricao_local_selecionado.text = local["descricao"]

            # Configurar informações específicas por tipo
            if local["tipo"] == "atracao":
                self.ids.tempo_espera_container.opacity = 1
                self.ids.tempo_espera_container.height = 20
                self.ids.tempo_espera_label.text = (
                    f"Tempo de espera: {local.get('tempo_espera', 15)} min"
                )
                self.ids.botao_detalhes.text = "Ver Detalhes"
            else:
                self.ids.tempo_espera_container.opacity = 0
                self.ids.tempo_espera_container.height = 0
                if local["tipo"] == "restaurante":
                    self.ids.botao_detalhes.text = "Ver Cardápio"
                elif local["tipo"] == "loja":
                    self.ids.botao_detalhes.text = "Ver Produtos"
                else:
                    self.ids.botao_detalhes.text = "Mais Info"

            # Mostrar painel sem animação
            painel.height = 180
            painel.opacity = 1

            print(f"📱 Painel aberto para: {local['nome']}")

        except Exception as e:
            print(f"❌ Erro ao mostrar painel: {e}")

    def fechar_painel_info(self):
        """Fecha o painel de informações"""
        try:
            painel = self.ids.painel_info
            painel.height = 0
            painel.opacity = 0

            self.local_selecionado = None
            print("📱 Painel de informações fechado")

        except Exception as e:
            print(f"❌ Erro ao fechar painel: {e}")

    def toggle_filtros(self):
        """Abre/fecha o painel de filtros"""
        try:
            painel = self.ids.painel_filtros

            if painel.height == 0:
                # Abrir painel
                painel.height = 300
                painel.opacity = 1
                print("🔧 Painel de filtros aberto")
            else:
                # Fechar painel
                painel.height = 0
                painel.opacity = 0
                print("🔧 Painel de filtros fechado")

        except Exception as e:
            print(f"❌ Erro ao alternar filtros: {e}")

    def fechar_painel_filtros(self):
        """Fecha o painel de filtros"""
        try:
            painel = self.ids.painel_filtros
            painel.height = 0
            painel.opacity = 0

            print("🔧 Painel de filtros fechado")

        except Exception as e:
            print(f"❌ Erro ao fechar painel de filtros: {e}")

    def aplicar_filtro(self, tipo_filtro, ativo):
        """Aplica ou remove um filtro específico"""
        try:
            self.filtros_ativos[tipo_filtro] = ativo
            self.aplicar_filtros_visuais()
            print(f"🔧 Filtro '{tipo_filtro}': {'ativo' if ativo else 'inativo'}")

        except Exception as e:
            print(f"❌ Erro ao aplicar filtro: {e}")

    def aplicar_filtros_visuais(self):
        """Aplica os filtros visuais nos pontos do mapa"""
        try:
            # Mapear tipos para IDs dos pontos atualizados
            pontos_map = {
                "atracoes": [
                    "ponto_montanha_infinita",
                    "ponto_torre_infinita",
                    "ponto_tsunami_tropical",
                    "ponto_carrossel_encantado",
                ],
                "restaurantes": ["ponto_restaurante_principal"],
                "lojas": ["ponto_loja_souvenirs"],
                "servicos": ["ponto_banheiros", "ponto_primeiros_socorros"],
            }

            # Aplicar visibilidade baseada nos filtros
            for tipo, pontos in pontos_map.items():
                visivel = self.filtros_ativos.get(tipo, False)
                for ponto_id in pontos:
                    if hasattr(self.ids, ponto_id):
                        ponto = getattr(self.ids, ponto_id)
                        ponto.opacity = 1 if visivel else 0.3
                        ponto.disabled = not visivel

            print("✅ Filtros visuais aplicados")

        except Exception as e:
            print(f"❌ Erro ao aplicar filtros visuais: {e}")

    def atualizar_posicoes_pontos(self):
        """Atualiza as posições dos pontos baseado no zoom atual"""
        try:
            if not hasattr(self.ids, "container_mapa"):
                return

            container = self.ids.container_mapa
            zoom = getattr(self, "_zoom_level", 1.0)

            # Coordenadas relativas dos pontos baseadas na imagem de referência (x, y)
            coordenadas_pontos = {
                "ponto_montanha_infinita": (0.75, 0.45),
                "ponto_torre_infinita": (0.15, 0.75),
                "ponto_tsunami_tropical": (0.45, 0.05),
                "ponto_carrossel_encantado": (0.45, 0.55),
                "ponto_restaurante_principal": (0.45, 0.32),
                "ponto_loja_souvenirs": (0.75, 0.78),
                "ponto_banheiros": (0.20, 0.48),
                "ponto_primeiros_socorros": (0.65, 0.22),
            }

            # Atualizar posições
            for ponto_id, (rel_x, rel_y) in coordenadas_pontos.items():
                if hasattr(self.ids, ponto_id):
                    ponto = getattr(self.ids, ponto_id)
                    ponto.pos = (container.width * rel_x, container.height * rel_y)

        except Exception as e:
            print(f"❌ Erro ao atualizar posições dos pontos: {e}")

    def atualizar_indicador_zoom(self):
        """Atualiza o indicador visual do zoom"""
        try:
            if hasattr(self.ids, "indicador_zoom"):
                zoom = getattr(self, "_zoom_level", 1.0)
                self.ids.indicador_zoom.text = f"{zoom:.1f}x"
        except Exception as e:
            print(f"❌ Erro ao atualizar indicador de zoom: {e}")

    def limpar_filtros(self):
        """Limpa todos os filtros"""
        try:
            # Resetar todos os filtros
            for tipo in self.filtros_ativos:
                self.filtros_ativos[tipo] = True

            # Atualizar switches na interface
            switches = [
                "filtro_atracoes",
                "filtro_restaurantes",
                "filtro_lojas",
                "filtro_servicos",
            ]
            for switch_id in switches:
                if hasattr(self.ids, switch_id):
                    getattr(self.ids, switch_id).active = True

            self.aplicar_filtros_visuais()
            print("🔧 Todos os filtros foram limpos")

        except Exception as e:
            print(f"❌ Erro ao limpar filtros: {e}")

    def centralizar_mapa(self):
        """Centraliza o mapa e reseta o zoom"""
        try:
            if hasattr(self.ids, "scroll_mapa") and hasattr(self.ids, "container_mapa"):
                scroll = self.ids.scroll_mapa
                container = self.ids.container_mapa
                imagem = self.ids.imagem_mapa

                # Resetar zoom para 1.0
                self._zoom_level = 1.0
                base_width = scroll.width
                base_height = scroll.height

                # Resetar tamanhos
                container.size = (base_width, base_height)
                imagem.size = (base_width, base_height)

                # Atualizar indicador de zoom
                self.atualizar_indicador_zoom()

                # Atualizar posições dos pontos
                self.atualizar_posicoes_pontos()

                # Centralizar scroll
                scroll.scroll_x = 0.5
                scroll.scroll_y = 0.5

                print("🎯 Mapa centralizado e zoom resetado")
            else:
                print("🎯 Mapa centralizado (elementos não encontrados)")
        except Exception as e:
            print(f"❌ Erro ao centralizar mapa: {e}")

    def zoom_in(self):
        """Aumenta o zoom do mapa"""
        try:
            if hasattr(self.ids, "container_mapa") and hasattr(self.ids, "imagem_mapa"):
                container = self.ids.container_mapa
                imagem = self.ids.imagem_mapa
                scroll = self.ids.scroll_mapa

                # Obter nível de zoom atual
                current_zoom = getattr(self, "_zoom_level", 1.0)
                new_zoom = min(current_zoom * 1.3, 3.0)  # Máximo 3x zoom

                # Calcular novo tamanho
                base_width = scroll.width
                base_height = scroll.height
                new_width = base_width * new_zoom
                new_height = base_height * new_zoom

                # Aplicar novo tamanho
                container.size = (new_width, new_height)
                imagem.size = (new_width, new_height)

                # Salvar nível de zoom
                self._zoom_level = new_zoom

                # Atualizar indicador de zoom
                self.atualizar_indicador_zoom()

                # Atualizar posições dos pontos
                from kivy.clock import Clock

                Clock.schedule_once(lambda dt: self.atualizar_posicoes_pontos(), 0.1)

                print(f"🔍 Zoom aumentado para {new_zoom:.1f}x")
            else:
                print("🔍 Zoom aumentado (elementos não encontrados)")
        except Exception as e:
            print(f"❌ Erro ao aumentar zoom: {e}")

    def zoom_out(self):
        """Diminui o zoom do mapa"""
        try:
            if hasattr(self.ids, "container_mapa") and hasattr(self.ids, "imagem_mapa"):
                container = self.ids.container_mapa
                imagem = self.ids.imagem_mapa
                scroll = self.ids.scroll_mapa

                # Obter nível de zoom atual
                current_zoom = getattr(self, "_zoom_level", 1.0)
                new_zoom = max(current_zoom / 1.3, 0.7)  # Mínimo 0.7x zoom

                # Calcular novo tamanho
                base_width = scroll.width
                base_height = scroll.height
                new_width = base_width * new_zoom
                new_height = base_height * new_zoom

                # Aplicar novo tamanho
                container.size = (new_width, new_height)
                imagem.size = (new_width, new_height)

                # Salvar nível de zoom
                self._zoom_level = new_zoom

                # Atualizar indicador de zoom
                self.atualizar_indicador_zoom()

                # Atualizar posições dos pontos
                from kivy.clock import Clock

                Clock.schedule_once(lambda dt: self.atualizar_posicoes_pontos(), 0.1)

                print(f"🔍 Zoom diminuído para {new_zoom:.1f}x")
            else:
                print("🔍 Zoom diminuído (elementos não encontrados)")
        except Exception as e:
            print(f"❌ Erro ao diminuir zoom: {e}")

    def ir_para_detalhes(self):
        """Navega para os detalhes do local selecionado"""
        try:
            if self.local_selecionado:
                if self.local_selecionado["tipo"] == "atracao":
                    # Ir para tela de detalhes da atração
                    tela_detalhes = self.manager.get_screen("detalhes_atracao")
                    tela_detalhes.carregar_atracao(self.local_selecionado)
                    self.manager.current = "detalhes_atracao"
                else:
                    print(f"📍 Detalhes de {self.local_selecionado['nome']}")
                    # Implementar telas específicas para outros tipos

        except Exception as e:
            print(f"❌ Erro ao ir para detalhes: {e}")

    def mostrar_rota(self):
        """Mostra a rota para o local selecionado com sistema funcional"""
        try:
            if self.local_selecionado:
                self.abrir_sistema_rotas(self.local_selecionado)

        except Exception as e:
            print(f"❌ Erro ao mostrar rota: {e}")

    def abrir_sistema_rotas(self, destino):
        """Abre o sistema de rotas com navegação passo-a-passo"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.boxlayout import MDBoxLayout
            from kivymd.uix.label import MDLabel
            from kivymd.uix.button import MDRaisedButton, MDFlatButton
            from kivymd.uix.card import MDCard

            # Calcular rota baseada na posição atual (entrada) e destino
            rota_info = self.calcular_rota(destino)

            # Criar conteúdo do dialog de rotas
            content = MDBoxLayout(
                orientation="vertical",
                spacing="15dp",
                size_hint_y=None,
                height="400dp",
                padding=["10dp", "10dp", "10dp", "10dp"],
            )

            # Título da rota
            titulo_card = MDCard(
                size_hint_y=None,
                height="60dp",
                elevation=2,
                radius=[10, 10, 10, 10],
                md_bg_color=[0.13, 0.45, 0.85, 1],
            )

            titulo_layout = MDBoxLayout(
                orientation="horizontal",
                padding=["15dp", "10dp", "15dp", "10dp"],
                spacing="10dp",
            )

            titulo_layout.add_widget(
                MDLabel(
                    text=f"🗺️ Rota para {destino['nome']}",
                    font_size="18sp",
                    bold=True,
                    theme_text_color="Custom",
                    text_color=[1, 1, 1, 1],
                    size_hint_x=0.8,
                )
            )

            titulo_card.add_widget(titulo_layout)
            content.add_widget(titulo_card)

            # Informações da rota
            info_card = MDCard(
                size_hint_y=None,
                height="80dp",
                elevation=1,
                radius=[8, 8, 8, 8],
                md_bg_color=[0.95, 0.95, 0.95, 1],
            )

            info_layout = MDBoxLayout(
                orientation="horizontal",
                padding=["15dp", "10dp", "15dp", "10dp"],
                spacing="15dp",
            )

            info_layout.add_widget(
                MDLabel(
                    text=f"📍 Distância: {rota_info['distancia']}\n⏱️ Tempo estimado: {rota_info['tempo']}",
                    font_size="14sp",
                    theme_text_color="Primary",
                    size_hint_x=0.7,
                )
            )

            info_card.add_widget(info_layout)
            content.add_widget(info_card)

            # Passos da rota
            passos_label = MDLabel(
                text="📋 Instruções de navegação:",
                font_size="16sp",
                bold=True,
                theme_text_color="Primary",
                size_hint_y=None,
                height="30dp",
            )
            content.add_widget(passos_label)

            # Lista de passos
            for i, passo in enumerate(rota_info["passos"], 1):
                passo_card = MDCard(
                    size_hint_y=None,
                    height="50dp",
                    elevation=1,
                    radius=[5, 5, 5, 5],
                    md_bg_color=[1, 1, 1, 1],
                )

                passo_layout = MDBoxLayout(
                    orientation="horizontal",
                    padding=["10dp", "8dp", "10dp", "8dp"],
                    spacing="10dp",
                )

                passo_layout.add_widget(
                    MDLabel(
                        text=f"{i}.",
                        font_size="14sp",
                        bold=True,
                        theme_text_color="Custom",
                        text_color=[0.13, 0.45, 0.85, 1],
                        size_hint_x=None,
                        width="30dp",
                    )
                )

                passo_layout.add_widget(
                    MDLabel(text=passo, font_size="13sp", theme_text_color="Primary")
                )

                passo_card.add_widget(passo_layout)
                content.add_widget(passo_card)

            # Botões de ação
            botoes_layout = MDBoxLayout(
                orientation="horizontal",
                spacing="10dp",
                size_hint_y=None,
                height="50dp",
            )

            btn_iniciar = MDRaisedButton(
                text="🚶 Iniciar Navegação",
                md_bg_color=[0.2, 0.7, 0.3, 1],
                theme_text_color="Custom",
                text_color=[1, 1, 1, 1],
                size_hint_x=0.6,
                on_release=lambda x: self.iniciar_navegacao(destino, rota_info),
            )

            btn_favoritar = MDRaisedButton(
                text="⭐ Salvar Rota",
                md_bg_color=[1, 0.6, 0.2, 1],
                theme_text_color="Custom",
                text_color=[1, 1, 1, 1],
                size_hint_x=0.4,
                on_release=lambda x: self.salvar_rota_favorita(destino, rota_info),
            )

            botoes_layout.add_widget(btn_iniciar)
            botoes_layout.add_widget(btn_favoritar)
            content.add_widget(botoes_layout)

            # Criar e mostrar dialog
            self.dialog_rotas = MDDialog(
                title="Sistema de Navegação",
                type="custom",
                content_cls=content,
                size_hint=(0.9, None),
                height="500dp",
                buttons=[
                    MDFlatButton(
                        text="FECHAR",
                        theme_text_color="Custom",
                        text_color=[0.13, 0.45, 0.85, 1],
                        on_release=lambda x: self.dialog_rotas.dismiss(),
                    )
                ],
            )
            self.dialog_rotas.open()

            print(f"🗺️ Sistema de rotas aberto para: {destino['nome']}")

        except Exception as e:
            print(f"❌ Erro ao abrir sistema de rotas: {e}")

    def calcular_rota(self, destino):
        """Calcula a rota otimizada para o destino"""
        try:
            # Mapeamento de rotas baseado nas localizações reais do parque
            rotas_predefinidas = {
                "Tropical Tower": {
                    "distancia": "320m",
                    "tempo": "4 min",
                    "passos": [
                        "Saia da entrada principal",
                        "Siga pela Avenida Central até a primeira bifurcação",
                        "Vire à esquerda na Alameda Tropical",
                        "Continue reto por 200m até avistar a torre",
                        "A Tropical Tower estará à sua direita",
                    ],
                },
                "Central Section": {
                    "distancia": "250m",
                    "tempo": "3 min",
                    "passos": [
                        "Saia da entrada principal",
                        "Siga pela Avenida Central em direção ao centro",
                        "Passe pela fonte ornamental",
                        "O Castelo Central estará à sua frente",
                        "Entre pela porta principal do castelo",
                    ],
                },
                "Food Source": {
                    "distancia": "180m",
                    "tempo": "2 min",
                    "passos": [
                        "Saia da entrada principal",
                        "Siga pela Avenida Central",
                        "Vire à direita na Praça da Alimentação",
                        "A área Food Source estará à sua esquerda",
                        "Escolha entre os diversos restaurantes disponíveis",
                    ],
                },
                "Affintide Tower": {
                    "distancia": "450m",
                    "tempo": "6 min",
                    "passos": [
                        "Saia da entrada principal",
                        "Siga pela Avenida Central até o centro",
                        "Vire à esquerda na Alameda Aquática",
                        "Desça a rampa em direção à área aquática",
                        "A Affintide Tower estará no final da alameda",
                    ],
                },
                "Tropical Tsunami": {
                    "distancia": "380m",
                    "tempo": "5 min",
                    "passos": [
                        "Saia da entrada principal",
                        "Siga pela Avenida Central até o centro",
                        "Continue reto pela Alameda Sul",
                        "Passe pela ponte ornamental",
                        "O Tropical Tsunami estará à sua frente",
                    ],
                },
                "Commodatia Zone": {
                    "distancia": "290m",
                    "tempo": "4 min",
                    "passos": [
                        "Saia da entrada principal",
                        "Vire à direita na primeira oportunidade",
                        "Siga pela Alameda Comercial",
                        "Passe pelo jardim das palmeiras",
                        "A Commodatia Zone estará à sua direita",
                    ],
                },
                "Montanha Russa Infinita": {
                    "distancia": "350m",
                    "tempo": "5 min",
                    "passos": [
                        "Saia da entrada principal",
                        "Siga pela Avenida Central até o centro",
                        "Vire à direita na Alameda Radical",
                        "Suba a rampa em direção às atrações radicais",
                        "A Montanha Russa estará no topo da colina",
                    ],
                },
            }

            # Retornar rota específica ou genérica
            nome_destino = destino.get("nome", "Local")
            if nome_destino in rotas_predefinidas:
                return rotas_predefinidas[nome_destino]
            else:
                # Rota genérica para locais não mapeados
                return {
                    "distancia": "200m",
                    "tempo": "3 min",
                    "passos": [
                        "Saia da entrada principal",
                        "Siga pela Avenida Central",
                        "Procure pelas placas de sinalização",
                        f"Dirija-se ao {nome_destino}",
                        "Consulte o mapa ou peça ajuda se necessário",
                    ],
                }

        except Exception as e:
            print(f"❌ Erro ao calcular rota: {e}")
            return {
                "distancia": "N/A",
                "tempo": "N/A",
                "passos": ["Erro ao calcular rota"],
            }

    def iniciar_navegacao(self, destino, rota_info):
        """Inicia a navegação passo-a-passo"""
        try:
            self.dialog_rotas.dismiss()

            # Implementar navegação em tempo real
            from kivymd.toast import toast

            toast(f"🧭 Navegação iniciada para {destino['nome']}")

            # Aqui você pode implementar:
            # - GPS tracking
            # - Notificações de direção
            # - Atualização em tempo real da posição
            # - Alertas de chegada

            print(f"🧭 Navegação iniciada para: {destino['nome']}")
            print(f"📍 Primeira instrução: {rota_info['passos'][0]}")

        except Exception as e:
            print(f"❌ Erro ao iniciar navegação: {e}")

    def salvar_rota_favorita(self, destino, rota_info):
        """Salva a rota como favorita para acesso rápido"""
        try:
            if hasattr(MeuApp, "usuario_logado") and MeuApp.usuario_logado:
                # Salvar no banco de dados
                import json

                rota_data = {
                    "destino": destino["nome"],
                    "distancia": rota_info["distancia"],
                    "tempo": rota_info["tempo"],
                    "passos": rota_info["passos"],
                }

                conn = sqlite3.connect("infinity.db")
                cursor = conn.cursor()

                # Criar tabela de rotas favoritas se não existir
                cursor.execute(
                    """
                    CREATE TABLE IF NOT EXISTS rotas_favoritas (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        usuario_id INTEGER,
                        nome_rota TEXT,
                        dados_rota TEXT,
                        data_criacao DATETIME DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
                    )
                """
                )

                cursor.execute(
                    """
                    INSERT INTO rotas_favoritas (usuario_id, nome_rota, dados_rota)
                    VALUES (?, ?, ?)
                """,
                    (
                        MeuApp.usuario_logado["id"],
                        destino["nome"],
                        json.dumps(rota_data),
                    ),
                )

                conn.commit()
                conn.close()

                from kivymd.toast import toast

                toast(f"⭐ Rota para {destino['nome']} salva nos favoritos!")

                print(f"⭐ Rota salva: {destino['nome']}")
            else:
                from kivymd.toast import toast

                toast("⚠️ Faça login para salvar rotas favoritas")

        except Exception as e:
            print(f"❌ Erro ao salvar rota favorita: {e}")

    def voltar_tela_anterior(self):
        """Volta para a tela anterior"""
        self.manager.current = "principal"

    def ir_para_principal(self):
        """Navega para a tela principal"""
        self.manager.current = "principal"

    def ir_para_atracoes(self):
        """Navega para a tela de atrações"""
        self.manager.current = "atracoes"

    def ir_para_ingressos(self):
        """Navega para a tela de ingressos"""
        self.manager.current = "selecao_ingressos"

    def ir_para_perfil(self):
        """Navega para a tela de perfil"""
        self.manager.current = "minha_conta"

    def mostrar_rotas_favoritas(self):
        """Mostra as rotas salvas como favoritas pelo usuário"""
        try:
            if not hasattr(MeuApp, "usuario_logado") or not MeuApp.usuario_logado:
                from kivymd.toast import toast

                toast("⚠️ Faça login para ver rotas favoritas")
                return

            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT nome_rota, dados_rota, data_criacao 
                FROM rotas_favoritas 
                WHERE usuario_id = ? 
                ORDER BY data_criacao DESC
            """,
                (MeuApp.usuario_logado["id"],),
            )

            rotas = cursor.fetchall()
            conn.close()

            if not rotas:
                from kivymd.toast import toast

                toast("📍 Nenhuma rota favorita encontrada")
                return

            # Criar dialog com rotas favoritas
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.boxlayout import MDBoxLayout
            from kivymd.uix.label import MDLabel
            from kivymd.uix.button import MDFlatButton
            from kivymd.uix.card import MDCard

            content = MDBoxLayout(
                orientation="vertical", spacing="10dp", size_hint_y=None, height="300dp"
            )

            for nome_rota, dados_rota, data_criacao in rotas:
                import json

                rota_data = json.loads(dados_rota)

                rota_card = MDCard(
                    size_hint_y=None,
                    height="60dp",
                    elevation=2,
                    radius=[8, 8, 8, 8],
                    md_bg_color=[0.95, 0.95, 0.95, 1],
                    ripple_behavior=True,
                    on_release=lambda x, rota=rota_data: self.usar_rota_favorita(rota),
                )

                rota_layout = MDBoxLayout(
                    orientation="horizontal",
                    padding=["15dp", "10dp", "15dp", "10dp"],
                    spacing="10dp",
                )

                rota_layout.add_widget(
                    MDLabel(
                        text=f"📍 {nome_rota}\n⏱️ {rota_data['tempo']} • 📏 {rota_data['distancia']}",
                        font_size="13sp",
                        theme_text_color="Primary",
                    )
                )

                rota_card.add_widget(rota_layout)
                content.add_widget(rota_card)

            dialog = MDDialog(
                title="⭐ Rotas Favoritas",
                type="custom",
                content_cls=content,
                buttons=[
                    MDFlatButton(
                        text="FECHAR",
                        theme_text_color="Custom",
                        text_color=[0.13, 0.45, 0.85, 1],
                        on_release=lambda x: dialog.dismiss(),
                    )
                ],
            )
            dialog.open()

        except Exception as e:
            print(f"❌ Erro ao mostrar rotas favoritas: {e}")

    def usar_rota_favorita(self, rota_data):
        """Usa uma rota favorita salva"""
        try:
            # Simular destino baseado nos dados da rota
            destino_simulado = {"nome": rota_data["destino"], "tipo": "atracao"}

            rota_info = {
                "distancia": rota_data["distancia"],
                "tempo": rota_data["tempo"],
                "passos": rota_data["passos"],
            }

            self.abrir_sistema_rotas_favorita(destino_simulado, rota_info)

        except Exception as e:
            print(f"❌ Erro ao usar rota favorita: {e}")

    def abrir_sistema_rotas_favorita(self, destino, rota_info):
        """Abre sistema de rotas para uma rota favorita"""
        try:
            # Usar o mesmo sistema de rotas normal
            self.abrir_sistema_rotas(destino)
        except Exception as e:
            print(f"❌ Erro ao abrir sistema de rotas favorita: {e}")

    def toggle_filtros(self):
        """Abre/fecha o painel de filtros"""
        try:
            painel = self.ids.painel_filtros

            if painel.height == 0:
                # Abrir painel
                painel.height = 300
                painel.opacity = 1
                print("🔧 Painel de filtros aberto")
            else:
                # Fechar painel
                painel.height = 0
                painel.opacity = 0
                print("🔧 Painel de filtros fechado")

        except Exception as e:
            print(f"❌ Erro ao alternar filtros: {e}")
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.boxlayout import MDBoxLayout
            from kivymd.uix.label import MDLabel
            from kivymd.uix.button import MDRaisedButton, MDFlatButton

            content = MDBoxLayout(
                orientation="vertical", spacing="15dp", size_hint_y=None, height="250dp"
            )

            content.add_widget(
                MDLabel(
                    text=f"🗺️ Rota Favorita: {destino['nome']}\n📍 {rota_info['distancia']} • ⏱️ {rota_info['tempo']}",
                    font_size="16sp",
                    theme_text_color="Primary",
                    halign="center",
                    size_hint_y=None,
                    height="60dp",
                )
            )

            btn_usar = MDRaisedButton(
                text="🚶 Usar Esta Rota",
                md_bg_color=[0.2, 0.7, 0.3, 1],
                theme_text_color="Custom",
                text_color=[1, 1, 1, 1],
                size_hint_y=None,
                height="50dp",
                on_release=lambda x: self.iniciar_navegacao(destino, rota_info),
            )

            content.add_widget(btn_usar)

            dialog = MDDialog(
                title="⭐ Rota Favorita",
                type="custom",
                content_cls=content,
                buttons=[
                    MDFlatButton(
                        text="CANCELAR",
                        theme_text_color="Custom",
                        text_color=[0.13, 0.45, 0.85, 1],
                        on_release=lambda x: dialog.dismiss(),
                    )
                ],
            )
            dialog.open()

        except Exception as e:
            print(f"❌ Erro ao abrir rota favorita: {e}")

    def obter_tempo_espera_atual(self, nome_atracao):
        """Obtém o tempo de espera atual de uma atração"""
        try:
            # Simular tempos de espera dinâmicos baseados no horário
            import datetime

            hora_atual = datetime.datetime.now().hour

            # Tempos base das atrações
            tempos_base = {
                "Tropical Tower": 15,
                "Central Section": 20,
                "Affintide Tower": 25,
                "Tropical Tsunami": 30,
                "Montanha Russa Infinita": 35,
            }

            tempo_base = tempos_base.get(nome_atracao, 20)

            # Ajustar baseado no horário (mais movimento entre 14h-17h)
            if 14 <= hora_atual <= 17:
                multiplicador = 1.5  # 50% mais tempo nos horários de pico
            elif 10 <= hora_atual <= 13 or 18 <= hora_atual <= 20:
                multiplicador = 1.2  # 20% mais tempo em horários moderados
            else:
                multiplicador = 0.8  # 20% menos tempo em horários calmos

            tempo_atual = int(tempo_base * multiplicador)
            return max(tempo_atual, 5)  # Mínimo 5 minutos

        except Exception as e:
            print(f"❌ Erro ao obter tempo de espera: {e}")
            return 15

    def atualizar_tempos_espera(self):
        """Atualiza os tempos de espera de todas as atrações"""
        try:
            atracoes = [
                "Tropical Tower",
                "Central Section",
                "Affintide Tower",
                "Tropical Tsunami",
                "Montanha Russa Infinita",
            ]

            for atracao in atracoes:
                novo_tempo = self.obter_tempo_espera_atual(atracao)

                # Atualizar no banco de dados se existir
                conn = sqlite3.connect("infinity.db")
                cursor = conn.cursor()
                cursor.execute(
                    """
                    UPDATE atracoes 
                    SET tempo_espera = ? 
                    WHERE nome = ?
                """,
                    (novo_tempo, atracao),
                )
                conn.commit()
                conn.close()

            print("✅ Tempos de espera atualizados")

        except Exception as e:
            print(f"❌ Erro ao atualizar tempos de espera: {e}")

    def configurar_atualizacao_automatica(self):
        """Configura atualização automática dos tempos de espera"""
        try:
            from kivy.clock import Clock

            # Atualizar tempos de espera a cada 5 minutos
            Clock.schedule_interval(lambda dt: self.atualizar_tempos_espera(), 300)

            print("⏰ Atualização automática configurada (5 min)")

        except Exception as e:
            print(f"❌ Erro ao configurar atualização automática: {e}")

    def selecionar_local(self, nome_local):
        """Seleciona um local específico no mapa"""
        try:
            # Buscar o local nos pontos de interesse
            local = next(
                (
                    p
                    for p in self.pontos_interesse
                    if nome_local.lower() in p["nome"].lower()
                ),
                None,
            )

            if local:
                self.local_selecionado = local
                self.mostrar_painel_info(local)
                print(f"📍 Local selecionado: {nome_local}")
            else:
                # Criar local genérico se não encontrado
                local_generico = {
                    "nome": nome_local,
                    "tipo": "area",
                    "categoria": "Geral",
                    "descricao": f"Área {nome_local} do parque com diversas atrações e serviços",
                }
                self.local_selecionado = local_generico
                self.mostrar_painel_info(local_generico)
                print(f"📍 Área selecionada: {nome_local}")

        except Exception as e:
            print(f"❌ Erro ao selecionar local: {e}")

    def selecionar_ponto(self, nome_ponto, tipo_ponto):
        """Seleciona um ponto específico no mapa"""
        try:
            # Buscar o ponto nos pontos de interesse
            ponto = next(
                (
                    p
                    for p in self.pontos_interesse
                    if p["nome"] == nome_ponto and p["tipo"] == tipo_ponto
                ),
                None,
            )

            if not ponto:
                # Criar dados do ponto se não encontrado
                dados_pontos = {
                    "Montanha Infinita": {
                        "nome": "Montanha Infinita",
                        "tipo": "atracao",
                        "categoria": "Radical",
                        "descricao": "Montanha-russa com loops e quedas vertiginosas",
                        "tempo_espera": 25,
                        "altura_minima": 1.45,
                    },
                    "Torre Infinita": {
                        "nome": "Torre Infinita",
                        "tipo": "atracao",
                        "categoria": "Aventura",
                        "descricao": "Torre de queda livre com vista panorâmica",
                        "tempo_espera": 20,
                        "altura_minima": 1.40,
                    },
                    "Tsunami Tropical": {
                        "nome": "Tsunami Tropical",
                        "tipo": "atracao",
                        "categoria": "Aquático",
                        "descricao": "Simulador de tsunami com ondas artificiais",
                        "tempo_espera": 30,
                        "altura_minima": 1.30,
                    },
                    "Carrossel Encantado": {
                        "nome": "Carrossel Encantado",
                        "tipo": "atracao",
                        "categoria": "Família",
                        "descricao": "Carrossel clássico para toda a família",
                        "tempo_espera": 10,
                        "altura_minima": 0.90,
                    },
                    "Restaurante Principal": {
                        "nome": "Restaurante Principal",
                        "tipo": "restaurante",
                        "categoria": "Alimentação",
                        "descricao": "Restaurante com pratos variados e ambiente familiar",
                        "horario": "09:00 - 20:00",
                    },
                    "Loja de Souvenirs": {
                        "nome": "Loja de Souvenirs",
                        "tipo": "loja",
                        "categoria": "Compras",
                        "descricao": "Lembranças e produtos exclusivos do parque",
                        "horario": "09:00 - 19:00",
                    },
                    "Banheiros": {
                        "nome": "Banheiros",
                        "tipo": "banheiro",
                        "categoria": "Serviços",
                        "descricao": "Banheiros limpos com acessibilidade",
                        "acessibilidade": True,
                    },
                    "Primeiros Socorros": {
                        "nome": "Primeiros Socorros",
                        "tipo": "emergencia",
                        "categoria": "Emergência",
                        "descricao": "Atendimento médico 24h",
                        "telefone": "(11) 9999-9999",
                    },
                }

                ponto = dados_pontos.get(
                    nome_ponto,
                    {
                        "nome": nome_ponto,
                        "tipo": tipo_ponto,
                        "categoria": "Geral",
                        "descricao": f"Local {nome_ponto} do parque",
                    },
                )

            self.local_selecionado = ponto
            self.mostrar_painel_info(ponto)
            print(f"📍 Ponto selecionado: {nome_ponto}")

        except Exception as e:
            print(f"❌ Erro ao selecionar ponto: {e}")

    def mostrar_minha_localizacao(self):
        """Mostra a localização atual do usuário no mapa"""
        try:
            from kivymd.toast import toast

            toast("📍 Você está na entrada principal do parque")

            # Centralizar mapa na entrada
            self.centralizar_mapa()
            print("📍 Localização atual mostrada")

        except Exception as e:
            print(f"❌ Erro ao mostrar localização: {e}")

    def reproduzir_audio(self):
        """Reproduz áudio guia do mapa"""
        try:
            from kivymd.toast import toast

            # Simular reprodução de áudio guia
            mensagens_audio = [
                "🔊 Bem-vindo ao Infinity Park! Use o mapa para navegar pelo parque.",
                "🔊 Toque nos ícones para ver informações detalhadas de cada local.",
                "🔊 Use os controles de zoom para uma melhor visualização.",
                "🔊 Ative os filtros para encontrar rapidamente o que procura.",
            ]

            import random

            mensagem = random.choice(mensagens_audio)
            toast(mensagem)

            print("🔊 Áudio guia reproduzido")

        except Exception as e:
            print(f"❌ Erro ao reproduzir áudio: {e}")

    def tracar_rota(self):
        """Abre interface para traçar rota personalizada"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.boxlayout import MDBoxLayout
            from kivymd.uix.label import MDLabel
            from kivymd.uix.button import MDRaisedButton, MDFlatButton
            from kivymd.uix.selectioncontrol import MDCheckbox
            from kivymd.uix.card import MDCard

            # Criar conteúdo do dialog
            content = MDBoxLayout(
                orientation="vertical",
                spacing="10dp",
                size_hint_y=None,
                height="350dp",
                padding=["15dp", "15dp", "15dp", "15dp"],
            )

            # Título
            content.add_widget(
                MDLabel(
                    text="🗺️ Selecione os locais para sua rota personalizada:",
                    font_size="16sp",
                    bold=True,
                    theme_text_color="Primary",
                    size_hint_y=None,
                    height="40dp",
                )
            )

            # Lista de locais disponíveis
            self.locais_rota_selecionados = []

            locais_principais = [
                "Tropical Tower",
                "Central Section",
                "Food Source",
                "Affintide Tower",
                "Tropical Tsunami",
                "Commodatia Zone",
            ]

            for local in locais_principais:
                local_card = MDCard(
                    size_hint_y=None,
                    height="40dp",
                    elevation=1,
                    radius=[5, 5, 5, 5],
                    md_bg_color=[0.95, 0.95, 0.95, 1],
                )

                local_layout = MDBoxLayout(
                    orientation="horizontal",
                    padding=["10dp", "5dp", "10dp", "5dp"],
                    spacing="10dp",
                )

                checkbox = MDCheckbox(
                    size_hint_x=None,
                    width="30dp",
                    on_active=lambda checkbox, active, nome=local: self.toggle_local_rota(
                        nome, active
                    ),
                )

                local_layout.add_widget(checkbox)
                local_layout.add_widget(
                    MDLabel(text=local, font_size="14sp", theme_text_color="Primary")
                )

                local_card.add_widget(local_layout)
                content.add_widget(local_card)

            # Botão para gerar rota
            btn_gerar = MDRaisedButton(
                text="🚶 Gerar Rota Otimizada",
                md_bg_color=[0.13, 0.45, 0.85, 1],
                theme_text_color="Custom",
                text_color=[1, 1, 1, 1],
                size_hint_y=None,
                height="45dp",
                on_release=lambda x: self.gerar_rota_personalizada(),
            )
            content.add_widget(btn_gerar)

            # Criar e mostrar dialog
            self.dialog_tracar_rota = MDDialog(
                title="Traçar Rota Personalizada",
                type="custom",
                content_cls=content,
                buttons=[
                    MDFlatButton(
                        text="CANCELAR",
                        theme_text_color="Custom",
                        text_color=[0.5, 0.5, 0.5, 1],
                        on_release=lambda x: self.dialog_tracar_rota.dismiss(),
                    )
                ],
            )
            self.dialog_tracar_rota.open()

        except Exception as e:
            print(f"❌ Erro ao traçar rota: {e}")

    def toggle_local_rota(self, nome_local, ativo):
        """Adiciona ou remove local da rota personalizada"""
        try:
            if ativo and nome_local not in self.locais_rota_selecionados:
                self.locais_rota_selecionados.append(nome_local)
            elif not ativo and nome_local in self.locais_rota_selecionados:
                self.locais_rota_selecionados.remove(nome_local)

            print(f"🗺️ Locais selecionados: {self.locais_rota_selecionados}")

        except Exception as e:
            print(f"❌ Erro ao toggle local da rota: {e}")

    def gerar_rota_personalizada(self):
        """Gera rota otimizada com os locais selecionados"""
        try:
            if not self.locais_rota_selecionados:
                from kivymd.toast import toast

                toast("⚠️ Selecione pelo menos um local para a rota")
                return

            self.dialog_tracar_rota.dismiss()

            # Calcular rota otimizada
            rota_otimizada = self.otimizar_rota(self.locais_rota_selecionados)

            # Mostrar rota gerada
            self.mostrar_rota_gerada(rota_otimizada)

        except Exception as e:
            print(f"❌ Erro ao gerar rota personalizada: {e}")

    def otimizar_rota(self, locais):
        """Otimiza a ordem dos locais para menor distância"""
        try:
            # Algoritmo simples de otimização baseado em posições conhecidas
            ordem_otimizada = []

            # Ordenar por proximidade geográfica (baseado nas coordenadas do mapa)
            coordenadas = {
                "Tropical Tower": (0.15, 0.75),
                "Central Section": (0.45, 0.55),
                "Food Source": (0.45, 0.35),
                "Affintide Tower": (0.25, 0.15),
                "Tropical Tsunami": (0.45, 0.05),
                "Commodatia Zone": (0.75, 0.80),
            }

            # Começar pela entrada (0.5, 0.0) e encontrar o mais próximo
            posicao_atual = (0.5, 0.0)
            locais_restantes = locais.copy()

            while locais_restantes:
                # Encontrar local mais próximo
                local_mais_proximo = min(
                    locais_restantes,
                    key=lambda l: (
                        (coordenadas.get(l, (0.5, 0.5))[0] - posicao_atual[0]) ** 2
                        + (coordenadas.get(l, (0.5, 0.5))[1] - posicao_atual[1]) ** 2
                    )
                    ** 0.5,
                )

                ordem_otimizada.append(local_mais_proximo)
                posicao_atual = coordenadas.get(local_mais_proximo, (0.5, 0.5))
                locais_restantes.remove(local_mais_proximo)

            # Calcular distância total e tempo estimado
            distancia_total = len(ordem_otimizada) * 200  # 200m por local em média
            tempo_total = len(ordem_otimizada) * 3  # 3 min por local em média

            return {
                "locais": ordem_otimizada,
                "distancia_total": f"{distancia_total}m",
                "tempo_total": f"{tempo_total} min",
                "otimizada": True,
            }

        except Exception as e:
            print(f"❌ Erro ao otimizar rota: {e}")
            return {
                "locais": locais,
                "distancia_total": "N/A",
                "tempo_total": "N/A",
                "otimizada": False,
            }

    def mostrar_rota_gerada(self, rota):
        """Mostra a rota personalizada gerada"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.boxlayout import MDBoxLayout
            from kivymd.uix.label import MDLabel
            from kivymd.uix.button import MDRaisedButton, MDFlatButton
            from kivymd.uix.card import MDCard

            content = MDBoxLayout(
                orientation="vertical",
                spacing="10dp",
                size_hint_y=None,
                height="400dp",
                padding=["15dp", "15dp", "15dp", "15dp"],
            )

            # Informações da rota
            info_card = MDCard(
                size_hint_y=None,
                height="60dp",
                elevation=2,
                radius=[10, 10, 10, 10],
                md_bg_color=[0.13, 0.45, 0.85, 1],
            )

            info_layout = MDBoxLayout(
                orientation="vertical", padding=["15dp", "10dp", "15dp", "10dp"]
            )

            info_layout.add_widget(
                MDLabel(
                    text=f"🗺️ Rota Personalizada Otimizada",
                    font_size="16sp",
                    bold=True,
                    theme_text_color="Custom",
                    text_color=[1, 1, 1, 1],
                    size_hint_y=None,
                    height="25dp",
                )
            )

            info_layout.add_widget(
                MDLabel(
                    text=f"📏 {rota['distancia_total']} • ⏱️ {rota['tempo_total']}",
                    font_size="14sp",
                    theme_text_color="Custom",
                    text_color=[1, 1, 1, 0.8],
                    size_hint_y=None,
                    height="20dp",
                )
            )

            info_card.add_widget(info_layout)
            content.add_widget(info_card)

            # Lista de locais na ordem otimizada
            content.add_widget(
                MDLabel(
                    text="📋 Ordem de visitação:",
                    font_size="16sp",
                    bold=True,
                    theme_text_color="Primary",
                    size_hint_y=None,
                    height="30dp",
                )
            )

            for i, local in enumerate(rota["locais"], 1):
                local_card = MDCard(
                    size_hint_y=None,
                    height="40dp",
                    elevation=1,
                    radius=[5, 5, 5, 5],
                    md_bg_color=[0.95, 0.95, 0.95, 1],
                )

                local_layout = MDBoxLayout(
                    orientation="horizontal",
                    padding=["10dp", "8dp", "10dp", "8dp"],
                    spacing="10dp",
                )

                local_layout.add_widget(
                    MDLabel(
                        text=f"{i}.",
                        font_size="14sp",
                        bold=True,
                        theme_text_color="Custom",
                        text_color=[0.13, 0.45, 0.85, 1],
                        size_hint_x=None,
                        width="30dp",
                    )
                )

                local_layout.add_widget(
                    MDLabel(text=local, font_size="14sp", theme_text_color="Primary")
                )

                local_card.add_widget(local_layout)
                content.add_widget(local_card)

            # Botões de ação
            botoes_layout = MDBoxLayout(
                orientation="horizontal",
                spacing="10dp",
                size_hint_y=None,
                height="45dp",
            )

            btn_iniciar = MDRaisedButton(
                text="🚶 Iniciar Rota",
                md_bg_color=[0.2, 0.7, 0.3, 1],
                theme_text_color="Custom",
                text_color=[1, 1, 1, 1],
                size_hint_x=0.6,
                on_release=lambda x: self.iniciar_rota_personalizada(rota),
            )

            btn_salvar = MDRaisedButton(
                text="⭐ Salvar",
                md_bg_color=[1, 0.6, 0.2, 1],
                theme_text_color="Custom",
                text_color=[1, 1, 1, 1],
                size_hint_x=0.4,
                on_release=lambda x: self.salvar_rota_personalizada(rota),
            )

            botoes_layout.add_widget(btn_iniciar)
            botoes_layout.add_widget(btn_salvar)
            content.add_widget(botoes_layout)

            # Criar e mostrar dialog
            self.dialog_rota_gerada = MDDialog(
                title="Rota Personalizada",
                type="custom",
                content_cls=content,
                buttons=[
                    MDFlatButton(
                        text="FECHAR",
                        theme_text_color="Custom",
                        text_color=[0.5, 0.5, 0.5, 1],
                        on_release=lambda x: self.dialog_rota_gerada.dismiss(),
                    )
                ],
            )
            self.dialog_rota_gerada.open()

        except Exception as e:
            print(f"❌ Erro ao mostrar rota gerada: {e}")

    def iniciar_rota_personalizada(self, rota):
        """Inicia navegação da rota personalizada"""
        try:
            self.dialog_rota_gerada.dismiss()

            from kivymd.toast import toast

            toast(
                f"🧭 Rota personalizada iniciada! Primeiro destino: {rota['locais'][0]}"
            )

            print(f"🧭 Rota personalizada iniciada com {len(rota['locais'])} locais")

        except Exception as e:
            print(f"❌ Erro ao iniciar rota personalizada: {e}")

    def salvar_rota_personalizada(self, rota):
        """Salva a rota personalizada nos favoritos"""
        try:
            if hasattr(MeuApp, "usuario_logado") and MeuApp.usuario_logado:
                import json

                rota_data = {
                    "tipo": "personalizada",
                    "locais": rota["locais"],
                    "distancia_total": rota["distancia_total"],
                    "tempo_total": rota["tempo_total"],
                }

                conn = sqlite3.connect("infinity.db")
                cursor = conn.cursor()

                cursor.execute(
                    """
                    INSERT INTO rotas_favoritas (usuario_id, nome_rota, dados_rota)
                    VALUES (?, ?, ?)
                """,
                    (
                        MeuApp.usuario_logado["id"],
                        f"Rota Personalizada ({len(rota['locais'])} locais)",
                        json.dumps(rota_data),
                    ),
                )

                conn.commit()
                conn.close()

                from kivymd.toast import toast

                toast("⭐ Rota personalizada salva nos favoritos!")

            else:
                from kivymd.toast import toast

                toast("⚠️ Faça login para salvar rotas")

        except Exception as e:
            print(f"❌ Erro ao salvar rota personalizada: {e}")

    def mostrar_estatisticas_parque(self):
        """Mostra estatísticas em tempo real do parque"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.boxlayout import MDBoxLayout
            from kivymd.uix.label import MDLabel
            from kivymd.uix.button import MDFlatButton
            from kivymd.uix.card import MDCard
            import random
            import datetime

            # Gerar estatísticas simuladas
            hora_atual = datetime.datetime.now().hour

            # Simular ocupação baseada no horário
            if 10 <= hora_atual <= 12:
                ocupacao_geral = random.randint(60, 80)
            elif 13 <= hora_atual <= 17:
                ocupacao_geral = random.randint(80, 95)
            elif 18 <= hora_atual <= 20:
                ocupacao_geral = random.randint(50, 70)
            else:
                ocupacao_geral = random.randint(20, 40)

            visitantes_hoje = random.randint(2500, 4500)
            atracao_mais_popular = random.choice(
                ["Montanha Infinita", "Tropical Tsunami", "Torre Infinita"]
            )
            tempo_medio_espera = random.randint(15, 35)

            content = MDBoxLayout(
                orientation="vertical",
                spacing="15dp",
                size_hint_y=None,
                height="400dp",
                padding=["15dp", "15dp", "15dp", "15dp"],
            )

            # Título
            titulo_card = MDCard(
                size_hint_y=None,
                height="50dp",
                elevation=2,
                radius=[10, 10, 10, 10],
                md_bg_color=[0.13, 0.45, 0.85, 1],
            )

            titulo_layout = MDBoxLayout(
                orientation="horizontal", padding=["15dp", "10dp", "15dp", "10dp"]
            )

            titulo_layout.add_widget(
                MDLabel(
                    text="📊 Estatísticas do Parque em Tempo Real",
                    font_size="16sp",
                    bold=True,
                    theme_text_color="Custom",
                    text_color=[1, 1, 1, 1],
                )
            )

            titulo_card.add_widget(titulo_layout)
            content.add_widget(titulo_card)

            # Estatísticas
            estatisticas = [
                (
                    "👥 Ocupação Atual",
                    f"{ocupacao_geral}%",
                    (
                        [0.2, 0.7, 0.3, 1]
                        if ocupacao_geral < 70
                        else (
                            [1, 0.6, 0.2, 1]
                            if ocupacao_geral < 85
                            else [1, 0.2, 0.2, 1]
                        )
                    ),
                ),
                ("🎢 Visitantes Hoje", f"{visitantes_hoje:,}", [0.13, 0.45, 0.85, 1]),
                ("⭐ Atração Mais Popular", atracao_mais_popular, [1, 0.6, 0.2, 1]),
                (
                    "⏱️ Tempo Médio de Espera",
                    f"{tempo_medio_espera} min",
                    [0.8, 0.4, 0.8, 1],
                ),
                ("🍔 Restaurantes Abertos", "8/10", [0.2, 0.7, 0.3, 1]),
                ("🛍️ Lojas Abertas", "12/15", [0.2, 0.7, 0.3, 1]),
            ]

            for titulo, valor, cor in estatisticas:
                stat_card = MDCard(
                    size_hint_y=None,
                    height="50dp",
                    elevation=1,
                    radius=[8, 8, 8, 8],
                    md_bg_color=[0.95, 0.95, 0.95, 1],
                )

                stat_layout = MDBoxLayout(
                    orientation="horizontal",
                    padding=["15dp", "10dp", "15dp", "10dp"],
                    spacing="10dp",
                )

                stat_layout.add_widget(
                    MDLabel(
                        text=titulo,
                        font_size="14sp",
                        theme_text_color="Primary",
                        size_hint_x=0.6,
                    )
                )

                stat_layout.add_widget(
                    MDLabel(
                        text=valor,
                        font_size="14sp",
                        bold=True,
                        theme_text_color="Custom",
                        text_color=cor,
                        size_hint_x=0.4,
                        halign="right",
                    )
                )

                stat_card.add_widget(stat_layout)
                content.add_widget(stat_card)

            # Criar e mostrar dialog
            dialog = MDDialog(
                title="Estatísticas do Parque",
                type="custom",
                content_cls=content,
                buttons=[
                    MDFlatButton(
                        text="ATUALIZAR",
                        theme_text_color="Custom",
                        text_color=[0.13, 0.45, 0.85, 1],
                        on_release=lambda x: (
                            dialog.dismiss(),
                            self.mostrar_estatisticas_parque(),
                        ),
                    ),
                    MDFlatButton(
                        text="FECHAR",
                        theme_text_color="Custom",
                        text_color=[0.5, 0.5, 0.5, 1],
                        on_release=lambda x: dialog.dismiss(),
                    ),
                ],
            )
            dialog.open()

        except Exception as e:
            print(f"❌ Erro ao mostrar estatísticas: {e}")

    def selecionar_ponto(self, nome_ponto, tipo_ponto):
        """Seleciona um ponto no mapa e mostra suas informações"""
        try:
            # Buscar informações do ponto
            ponto_info = self.obter_info_ponto(nome_ponto, tipo_ponto)

            if ponto_info:
                self.local_selecionado = ponto_info
                self.mostrar_painel_info_ponto(ponto_info)
                print(f"📍 Ponto selecionado: {nome_ponto}")
            else:
                print(f"❌ Ponto '{nome_ponto}' não encontrado")

        except Exception as e:
            print(f"❌ Erro ao selecionar ponto: {e}")

    def obter_info_ponto(self, nome_ponto, tipo_ponto):
        """Obtém informações detalhadas de um ponto"""
        try:
            # Dados dos pontos baseados no mapa
            pontos_info = {
                "Montanha Infinita": {
                    "nome": "Montanha Infinita",
                    "tipo": "atracao",
                    "categoria": "Radical",
                    "descricao": "Montanha-russa com loops e quedas vertiginosas",
                    "tempo_espera": 25,
                    "altura_minima": 1.45,
                },
                "Torre Infinita": {
                    "nome": "Torre Infinita",
                    "tipo": "atracao",
                    "categoria": "Radical",
                    "descricao": "Torre de queda livre com 80 metros de altura",
                    "tempo_espera": 20,
                    "altura_minima": 1.40,
                },
                "Tsunami Tropical": {
                    "nome": "Tsunami Tropical",
                    "tipo": "atracao",
                    "categoria": "Aquático",
                    "descricao": "Simulador de tsunami com ondas artificiais",
                    "tempo_espera": 30,
                    "altura_minima": 1.30,
                },
                "Carrossel Encantado": {
                    "nome": "Carrossel Encantado",
                    "tipo": "atracao",
                    "categoria": "Família",
                    "descricao": "Carrossel clássico com cavalos mágicos",
                    "tempo_espera": 10,
                    "altura_minima": 0.90,
                },
                "Restaurante Principal": {
                    "nome": "Restaurante Principal",
                    "tipo": "restaurante",
                    "categoria": "Alimentação",
                    "descricao": "Restaurante com pratos variados e ambiente familiar",
                    "horario": "09:00 - 20:00",
                },
                "Loja de Souvenirs": {
                    "nome": "Loja de Souvenirs",
                    "tipo": "loja",
                    "categoria": "Compras",
                    "descricao": "Lembranças e produtos exclusivos do parque",
                    "horario": "09:00 - 19:00",
                },
                "Banheiros": {
                    "nome": "Banheiros",
                    "tipo": "banheiro",
                    "categoria": "Serviços",
                    "descricao": "Banheiros limpos e acessíveis",
                    "acessibilidade": True,
                },
                "Primeiros Socorros": {
                    "nome": "Primeiros Socorros",
                    "tipo": "emergencia",
                    "categoria": "Emergência",
                    "descricao": "Atendimento médico de emergência",
                    "telefone": "(11) 9999-9999",
                },
            }

            return pontos_info.get(nome_ponto)

        except Exception as e:
            print(f"❌ Erro ao obter info do ponto: {e}")
            return None

    def mostrar_painel_info_ponto(self, ponto_info):
        """Mostra o painel de informações do ponto selecionado"""
        try:
            painel = self.ids.painel_info

            # Atualizar informações do painel
            self.ids.nome_local_selecionado.text = ponto_info["nome"]
            self.ids.descricao_local_selecionado.text = ponto_info["descricao"]

            # Configurar informações específicas por tipo
            if ponto_info["tipo"] == "atracao":
                self.ids.info_especifica_container.opacity = 1
                self.ids.info_especifica_container.height = 25
                self.ids.info_especifica_label.text = f"⏱️ {ponto_info.get('tempo_espera', 15)} min • 📏 {ponto_info.get('altura_minima', 1.0):.2f}m"
                self.ids.botao_detalhes.text = "Ver Detalhes"
            elif ponto_info["tipo"] == "restaurante":
                self.ids.info_especifica_container.opacity = 1
                self.ids.info_especifica_container.height = 25
                self.ids.info_especifica_label.text = (
                    f"🕒 {ponto_info.get('horario', 'Consulte horários')}"
                )
                self.ids.botao_detalhes.text = "Ver Cardápio"
            elif ponto_info["tipo"] == "loja":
                self.ids.info_especifica_container.opacity = 1
                self.ids.info_especifica_container.height = 25
                self.ids.info_especifica_label.text = (
                    f"🕒 {ponto_info.get('horario', 'Consulte horários')}"
                )
                self.ids.botao_detalhes.text = "Ver Produtos"
            else:
                self.ids.info_especifica_container.opacity = 0
                self.ids.info_especifica_container.height = 0
                self.ids.botao_detalhes.text = "Mais Info"

            # Mostrar painel
            painel.height = 180
            painel.opacity = 1

            print(f"📱 Painel aberto para: {ponto_info['nome']}")

        except Exception as e:
            print(f"❌ Erro ao mostrar painel: {e}")

    def reproduzir_audio(self):
        """Reproduz áudio guia do mapa"""
        try:
            print("🎧 Áudio guia reproduzido")
            from kivymd.toast import toast

            toast("🎧 Áudio guia iniciado")
        except Exception as e:
            print(f"❌ Erro ao reproduzir áudio: {e}")

    def mostrar_minha_localizacao(self):
        """Mostra a localização atual do usuário no mapa"""
        try:
            print("📍 Mostrando localização atual")
            from kivymd.toast import toast

            toast("📍 Você está na entrada principal")
        except Exception as e:
            print(f"❌ Erro ao mostrar localização: {e}")


class TelaRestaurantes(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.restaurantes_data = []
        self.categoria_selecionada = "Fast Food"
        self.search_visible = False

    def on_enter(self, *args):
        """Carrega os restaurantes quando entra na tela"""
        self.carregar_restaurantes_data()
        self.carregar_restaurantes()

    def voltar_principal(self):
        """Volta para a tela principal"""
        self.manager.current = "principal"

    def carregar_restaurantes_data(self):
        """Carrega os dados dos restaurantes seguindo a imagem"""
        self.restaurantes_data = [
            {
                "nome": "Burger House",
                "categoria": "Fast Food",
                "avaliacao": 4.5,
                "tempo_entrega": "15-25 min",
                "descricao": "Fast Food • Hambúrgueres • $$",
                "imagem": "assets/imagens/imagens_interfaces_park/Restaurantes/pagina de restaurantes/burguer house.png",
                "preco_medio": "$$",
                "status": "Aberto",
                "promocao": "30% OFF",
            },
            {
                "nome": "Bella Italia",
                "categoria": "Italiano",
                "avaliacao": 4.8,
                "tempo_entrega": "25-35 min",
                "descricao": "Pizza • Pasta • $$$",
                "imagem": "assets/imagens/imagens_interfaces_park/Restaurantes/pagina de restaurantes/bella italia.png",
                "preco_medio": "$$$",
                "status": "Aberto",
                "promocao": None,
            },
            {
                "nome": "Chicken Express",
                "categoria": "Fast Food",
                "avaliacao": 4.3,
                "tempo_entrega": "10-20 min",
                "descricao": "Fast Food • Frango • $",
                "imagem": "assets/imagens/imagens_interfaces_park/Restaurantes/pagina de restaurantes/chiken express.png",
                "preco_medio": "$",
                "status": "Aberto",
                "promocao": "Entrega Grátis",
            },
            {
                "nome": "Sushi Palace",
                "categoria": "Asiático",
                "avaliacao": 4.6,
                "tempo_entrega": "30-40 min",
                "descricao": "Japonês • Sushi • $$$$",
                "imagem": "assets/imagens/imagens_interfaces_park/Restaurantes/pagina de restaurantes/sushi palace.png",
                "preco_medio": "$$$$",
                "status": "Aberto",
                "promocao": None,
            },
            {
                "nome": "Verde Vida",
                "categoria": "Vegetariano",
                "avaliacao": 4.7,
                "tempo_entrega": "20-30 min",
                "descricao": "Vegetariano • Saudável • $$",
                "imagem": "assets/imagens/imagens_interfaces_park/Restaurantes/pagina de restaurantes/verde vida.png",
                "preco_medio": "$$",
                "status": "Aberto",
                "promocao": "Orgânico",
            },
        ]

    def toggle_search(self):
        """Abre/fecha a barra de busca"""
        from kivy.animation import Animation
        from kivy.metrics import dp

        barra_busca = self.ids.barra_busca

        if not self.search_visible:
            # Abrir busca
            anim = Animation(height=dp(72), opacity=1, duration=0.3)
            anim.start(barra_busca)
            self.search_visible = True
            from kivy.clock import Clock

            Clock.schedule_once(
                lambda dt: setattr(self.ids.campo_busca, "focus", True), 0.4
            )
        else:
            # Fechar busca
            anim = Animation(height=0, opacity=0, duration=0.3)
            anim.start(barra_busca)
            self.search_visible = False
            self.ids.campo_busca.text = ""
            self.carregar_restaurantes()

    def filtrar_por_categoria(self, categoria):
        """Filtra restaurantes por categoria"""
        self.categoria_selecionada = categoria

        # Atualizar visual dos chips
        chips_info = [
            ("chip_fast_food", "Fast Food"),
            ("chip_italiano", "Italiano"),
            ("chip_asiatico", "Asiático"),
            ("chip_vegetariano", "Vegetariano"),
        ]

        for chip_id, chip_categoria in chips_info:
            try:
                chip = self.ids[chip_id]
                chip_label = chip.children[0]

                if categoria == chip_categoria:
                    # Chip ativo
                    chip.md_bg_color = [1, 0.4, 0.2, 1]  # Laranja
                    chip.elevation = 4
                    chip_label.text_color = [1, 1, 1, 1]
                    chip_label.bold = True
                else:
                    # Chip inativo
                    chip.md_bg_color = [1, 1, 1, 1]
                    chip.elevation = 2
                    chip_label.text_color = [0.13, 0.45, 0.85, 1]
                    chip_label.bold = False
            except Exception as e:
                print(f"Erro ao atualizar chip {chip_id}: {e}")

        self.carregar_restaurantes()

    def filtrar_restaurantes(self, texto):
        """Filtra restaurantes por texto de busca"""
        if not texto.strip():
            self.carregar_restaurantes()
            return

        texto_lower = texto.lower()
        restaurantes_filtrados = [
            rest
            for rest in self.restaurantes_data
            if texto_lower in rest["nome"].lower()
            or texto_lower in rest["descricao"].lower()
            or texto_lower in rest["categoria"].lower()
        ]

        self.exibir_restaurantes(restaurantes_filtrados)

    def carregar_restaurantes(self):
        """Carrega e exibe os restaurantes filtrados"""
        # Filtrar por categoria
        if self.categoria_selecionada == "Todos":
            restaurantes_filtrados = self.restaurantes_data
        else:
            restaurantes_filtrados = [
                rest
                for rest in self.restaurantes_data
                if rest["categoria"] == self.categoria_selecionada
            ]

        self.exibir_restaurantes(restaurantes_filtrados)

    def exibir_restaurantes(self, restaurantes):
        """Exibe os restaurantes na interface"""
        try:
            container = self.ids.grid_restaurantes
            container.clear_widgets()

            for restaurante in restaurantes:
                card = self.criar_card_restaurante_moderno(restaurante)
                container.add_widget(card)

            print(f"✅ Exibindo {len(restaurantes)} restaurantes")
        except Exception as e:
            print(f"❌ Erro ao exibir restaurantes: {e}")

    def criar_card_restaurante_moderno(self, restaurante):
        """Cria um card moderno para restaurante seguindo a imagem"""
        from kivymd.uix.card import MDCard
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.label import MDLabel, MDIcon
        from kivymd.uix.button import MDRaisedButton, MDIconButton
        from kivymd.uix.fitimage import FitImage
        from kivy.uix.relativelayout import RelativeLayout
        from kivy.metrics import dp

        # Card principal - igual à imagem
        card = MDCard(
            size_hint_y=None,
            height=dp(320),
            elevation=3,
            radius=[16, 16, 16, 16],
            md_bg_color=[1, 1, 1, 1],
            padding=0,
            ripple_behavior=True,
            on_release=lambda x: self.ir_para_detalhes_restaurante(restaurante["nome"]),
        )

        # Layout principal
        main_layout = MDBoxLayout(orientation="vertical", spacing=0)

        # Container da imagem
        image_container = RelativeLayout(size_hint_y=None, height=dp(180))

        # Imagem do restaurante
        try:
            image = FitImage(
                source=restaurante.get("imagem", "assets/imagens/placeholder.png"),
                radius=[16, 16, 0, 0],
                allow_stretch=True,
                keep_ratio=True,
            )
            image_container.add_widget(image)
        except Exception as e:
            print(f"Erro ao carregar imagem: {e}")
            # Placeholder
            placeholder = MDCard(
                md_bg_color=[0.95, 0.95, 0.95, 1], radius=[16, 16, 0, 0]
            )
            placeholder_icon = MDIcon(
                icon="silverware-fork-knife",
                theme_icon_color="Custom",
                icon_color=[0.6, 0.6, 0.6, 1],
                icon_size=dp(50),
                halign="center",
                valign="center",
            )
            placeholder.add_widget(placeholder_icon)
            image_container.add_widget(placeholder)

        # Botão favorito - canto superior direito
        favorito_btn = MDIconButton(
            icon="heart-outline",
            theme_icon_color="Custom",
            icon_color=[1, 1, 1, 1],
            pos_hint={"right": 0.95, "top": 0.9},
            size_hint=(None, None),
            size=(dp(40), dp(40)),
            on_release=lambda x: self.favoritar_restaurante(restaurante),
        )
        image_container.add_widget(favorito_btn)

        # Badge de promoção (se houver)
        if restaurante.get("promocao"):
            promo_badge = MDCard(
                size_hint=(None, None),
                size=(dp(80), dp(28)),
                pos_hint={"left": 0.05, "top": 0.9},
                elevation=4,
                md_bg_color=[1, 0.4, 0.2, 0.9],
                radius=[14, 14, 14, 14],
            )

            promo_label = MDLabel(
                text=restaurante["promocao"],
                font_size=dp(10),
                bold=True,
                theme_text_color="Custom",
                text_color=[1, 1, 1, 1],
                halign="center",
                valign="center",
            )
            promo_badge.add_widget(promo_label)
            image_container.add_widget(promo_badge)

        main_layout.add_widget(image_container)

        # Área de informações
        info_layout = MDBoxLayout(
            orientation="vertical",
            padding=[dp(16), dp(12), dp(16), dp(12)],
            spacing=dp(8),
            size_hint_y=None,
            height=dp(140),
        )

        # Nome do restaurante
        nome_label = MDLabel(
            text=restaurante["nome"],
            font_size=dp(18),
            bold=True,
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(24),
        )
        info_layout.add_widget(nome_label)

        # Avaliação e tempo
        rating_layout = MDBoxLayout(
            orientation="horizontal", size_hint_y=None, height=dp(20), spacing=dp(8)
        )

        # Estrelas
        stars_layout = MDBoxLayout(
            orientation="horizontal", size_hint_x=0.4, spacing=dp(2)
        )

        # Adicionar estrelas baseado na avaliação
        avaliacao = restaurante.get("avaliacao", 0)
        for i in range(5):
            star_icon = "star" if i < int(avaliacao) else "star-outline"
            star = MDIcon(
                icon=star_icon,
                theme_icon_color="Custom",
                icon_color=[1, 0.8, 0.2, 1],
                size_hint_x=None,
                width=dp(12),
            )
            stars_layout.add_widget(star)

        rating_layout.add_widget(stars_layout)

        # Avaliação numérica
        rating_label = MDLabel(
            text=f"{avaliacao}",
            font_size=dp(12),
            theme_text_color="Secondary",
            size_hint_x=0.2,
        )
        rating_layout.add_widget(rating_label)

        # Tempo de entrega
        tempo_label = MDLabel(
            text=f"⏱ {restaurante['tempo_entrega']}",
            font_size=dp(12),
            theme_text_color="Secondary",
            size_hint_x=0.4,
            halign="right",
        )
        rating_layout.add_widget(tempo_label)

        info_layout.add_widget(rating_layout)

        # Descrição
        desc_label = MDLabel(
            text=restaurante["descricao"],
            font_size=dp(12),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(32),
        )
        info_layout.add_widget(desc_label)

        # Botão Ver Cardápio
        botao_cardapio = MDRaisedButton(
            text="Ver Cardápio",
            md_bg_color=[1, 0.4, 0.2, 1],
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1],
            size_hint_y=None,
            height=dp(36),
            font_size=dp(12),
            radius=[18, 18, 18, 18],
            elevation=2,
            on_release=lambda x: self.ir_para_cardapio(restaurante),
        )
        info_layout.add_widget(botao_cardapio)

        main_layout.add_widget(info_layout)
        card.add_widget(main_layout)

        return card

    def favoritar_restaurante(self, restaurante):
        """Adiciona/remove restaurante dos favoritos"""
        try:
            print(f"❤️ Restaurante '{restaurante['nome']}' favoritado")
            from kivymd.toast import toast

            toast(f"'{restaurante['nome']}' adicionado aos favoritos!")
        except Exception as e:
            print(f"❌ Erro ao favoritar restaurante: {e}")

    def ir_para_detalhes_restaurante(self, nome_restaurante):
        """Navega para os detalhes do restaurante"""
        for restaurante in self.restaurantes_data:
            if restaurante["nome"] == nome_restaurante:
                MeuApp.restaurante_selecionado = restaurante
                break
        self.manager.current = "detalhes_restaurante"

    def ir_para_cardapio(self, restaurante):
        """Navega para o cardápio do restaurante"""
        MeuApp.restaurante_selecionado = restaurante
        self.manager.current = "cardapio_restaurante"


class TelaDetalhesRestaurante(Screen):
    """Tela de detalhes do restaurante"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.restaurante = None

    def on_enter(self, *args):
        """Carrega os detalhes quando a tela é exibida"""
        if hasattr(MeuApp, "restaurante_selecionado"):
            self.restaurante = MeuApp.restaurante_selecionado
            self.carregar_detalhes()

    def carregar_detalhes(self):
        """Carrega os detalhes do restaurante"""
        if not self.restaurante:
            return

        # Implementar carregamento dos detalhes
        print(f"Carregando detalhes de: {self.restaurante['nome']}")

    def voltar(self):
        """Volta para a tela de restaurantes"""
        self.manager.current = "restaurantes"


class TelaCardapioRestaurante(Screen):
    """Tela do cardápio do restaurante"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.restaurante = None
        self.cardapio_data = []
        self.categoria_selecionada = "Pratos Principais"

    def on_enter(self, *args):
        """Carrega o cardápio quando a tela é exibida"""
        if hasattr(MeuApp, "restaurante_selecionado"):
            self.restaurante = MeuApp.restaurante_selecionado
            self.carregar_cardapio_data()
            self.carregar_informacoes_restaurante()
            self.carregar_cardapio()

    def carregar_informacoes_restaurante(self):
        """Carrega as informações do restaurante no header"""
        if not self.restaurante:
            return

        try:
            self.ids.nome_restaurante.text = self.restaurante["nome"]
            self.ids.categoria_restaurante.text = (
                f"{self.restaurante['categoria']} • {self.restaurante['preco_medio']}"
            )
            self.ids.avaliacao_restaurante.text = f"⭐ {self.restaurante['avaliacao']}"
            self.ids.imagem_restaurante.source = self.restaurante.get(
                "imagem", "assets/imagens/placeholder.png"
            )
        except Exception as e:
            print(f"Erro ao carregar informações: {e}")

    def carregar_cardapio_data(self):
        """Carrega os dados do cardápio baseado no restaurante"""
        if not self.restaurante:
            return

        categoria = self.restaurante.get("categoria", "Fast Food")

        if categoria == "Fast Food":
            self.cardapio_data = [
                {
                    "nome": "Burger Clássico",
                    "descricao": "Hambúrguer com carne, queijo, alface e tomate",
                    "preco": 25.90,
                    "categoria": "Pratos Principais",
                    "imagem": "assets/imagens/cardapio/burger_classico.png",
                },
                {
                    "nome": "Batata Frita",
                    "descricao": "Porção de batatas fritas crocantes",
                    "preco": 12.90,
                    "categoria": "Acompanhamentos",
                    "imagem": "assets/imagens/cardapio/batata_frita.png",
                },
                {
                    "nome": "Refrigerante",
                    "descricao": "Coca-Cola, Pepsi ou Guaraná 350ml",
                    "preco": 6.90,
                    "categoria": "Bebidas",
                    "imagem": "assets/imagens/cardapio/refrigerante.png",
                },
                {
                    "nome": "Milkshake",
                    "descricao": "Milkshake cremoso sabores variados",
                    "preco": 14.90,
                    "categoria": "Sobremesas",
                    "imagem": "assets/imagens/cardapio/milkshake.png",
                },
            ]
        elif categoria == "Italiano":
            self.cardapio_data = [
                {
                    "nome": "Pizza Margherita",
                    "descricao": "Molho de tomate, mussarela e manjericão",
                    "preco": 42.90,
                    "categoria": "Pratos Principais",
                    "imagem": "assets/imagens/cardapio/pizza_margherita.png",
                },
                {
                    "nome": "Lasanha Bolonhesa",
                    "descricao": "Lasanha tradicional com molho bolonhesa",
                    "preco": 38.90,
                    "categoria": "Pratos Principais",
                    "imagem": "assets/imagens/cardapio/lasanha.png",
                },
                {
                    "nome": "Vinho Tinto",
                    "descricao": "Taça de vinho tinto italiano",
                    "preco": 18.90,
                    "categoria": "Bebidas",
                    "imagem": "assets/imagens/cardapio/vinho.png",
                },
                {
                    "nome": "Tiramisu",
                    "descricao": "Sobremesa italiana tradicional",
                    "preco": 16.90,
                    "categoria": "Sobremesas",
                    "imagem": "assets/imagens/cardapio/tiramisu.png",
                },
            ]
        else:
            # Cardápio genérico
            self.cardapio_data = [
                {
                    "nome": "Prato do Dia",
                    "descricao": "Especialidade da casa",
                    "preco": 29.90,
                    "categoria": "Pratos Principais",
                    "imagem": "assets/imagens/cardapio/prato_dia.png",
                },
                {
                    "nome": "Suco Natural",
                    "descricao": "Suco de frutas frescas",
                    "preco": 8.90,
                    "categoria": "Bebidas",
                    "imagem": "assets/imagens/cardapio/suco.png",
                },
            ]

    def filtrar_cardapio(self, categoria):
        """Filtra o cardápio por categoria"""
        self.categoria_selecionada = categoria

        # Atualizar visual dos chips
        chips_info = [
            ("chip_pratos_principais", "Pratos Principais"),
            ("chip_bebidas", "Bebidas"),
            ("chip_sobremesas", "Sobremesas"),
        ]

        for chip_id, chip_categoria in chips_info:
            try:
                chip = self.ids[chip_id]
                chip_label = chip.children[0]

                if categoria == chip_categoria:
                    chip.md_bg_color = [1, 0.4, 0.2, 1]
                    chip.elevation = 4
                    chip_label.text_color = [1, 1, 1, 1]
                    chip_label.bold = True
                else:
                    chip.md_bg_color = [1, 1, 1, 1]
                    chip.elevation = 2
                    chip_label.text_color = [0.13, 0.45, 0.85, 1]
                    chip_label.bold = False
            except Exception as e:
                print(f"Erro ao atualizar chip {chip_id}: {e}")

        self.carregar_cardapio()

    def carregar_cardapio(self):
        """Carrega e exibe os itens do cardápio"""
        try:
            container = self.ids.container_cardapio
            container.clear_widgets()

            # Filtrar itens por categoria
            itens_filtrados = [
                item
                for item in self.cardapio_data
                if item["categoria"] == self.categoria_selecionada
            ]

            for item in itens_filtrados:
                card = self.criar_card_item_cardapio(item)
                container.add_widget(card)

            print(
                f"✅ Exibindo {len(itens_filtrados)} itens da categoria '{self.categoria_selecionada}'"
            )
        except Exception as e:
            print(f"❌ Erro ao carregar cardápio: {e}")

    def criar_card_item_cardapio(self, item):
        """Cria um card para item do cardápio"""
        from kivymd.uix.card import MDCard
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.label import MDLabel, MDIcon
        from kivymd.uix.button import MDRaisedButton, MDIconButton
        from kivymd.uix.fitimage import FitImage
        from kivy.metrics import dp

        # Card do item
        card = MDCard(
            size_hint_y=None,
            height=dp(120),
            elevation=2,
            radius=[12, 12, 12, 12],
            md_bg_color=[1, 1, 1, 1],
            padding=[dp(12), dp(12), dp(12), dp(12)],
        )

        # Layout horizontal
        layout = MDBoxLayout(orientation="horizontal", spacing=dp(12))

        # Imagem do item
        try:
            image = FitImage(
                source=item.get("imagem", "assets/imagens/placeholder.png"),
                size_hint_x=None,
                width=dp(80),
                radius=[8, 8, 8, 8],
            )
        except:
            image = MDCard(
                size_hint_x=None,
                width=dp(80),
                md_bg_color=[0.95, 0.95, 0.95, 1],
                radius=[8, 8, 8, 8],
            )
            placeholder_icon = MDIcon(
                icon="food",
                theme_icon_color="Custom",
                icon_color=[0.6, 0.6, 0.6, 1],
                halign="center",
                valign="center",
            )
            image.add_widget(placeholder_icon)

        layout.add_widget(image)

        # Informações do item
        info_layout = MDBoxLayout(orientation="vertical", spacing=dp(4))

        # Nome
        nome_label = MDLabel(
            text=item["nome"],
            font_size=dp(16),
            bold=True,
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(20),
        )
        info_layout.add_widget(nome_label)

        # Descrição
        desc_label = MDLabel(
            text=item["descricao"],
            font_size=dp(12),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(32),
            text_size=(None, None),
        )
        info_layout.add_widget(desc_label)

        # Preço
        preco_layout = MDBoxLayout(
            orientation="horizontal", size_hint_y=None, height=dp(36)
        )

        preco_label = MDLabel(
            text=f"R$ {item['preco']:.2f}",
            font_size=dp(18),
            bold=True,
            theme_text_color="Custom",
            text_color=[1, 0.4, 0.2, 1],
            halign="left",
        )
        preco_layout.add_widget(preco_label)

        info_layout.add_widget(preco_layout)
        layout.add_widget(info_layout)
        card.add_widget(layout)

        return card



    def voltar(self):
        """Volta para a tela de restaurantes"""
        self.manager.current = "restaurantes"

    def ir_para_detalhes_restaurante(self, nome_restaurante):
        """Navega para os detalhes do restaurante"""
        # Armazenar o restaurante selecionado globalmente
        for restaurante in self.restaurantes_data:
            if restaurante["nome"] == nome_restaurante:
                MeuApp.restaurante_selecionado = restaurante
                break

        self.manager.current = "detalhes_restaurante"


class TelaDetalhesRestaurante(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def on_enter(self, *args):
        """Carrega os detalhes quando entra na tela"""
        self.carregar_detalhes()

    def voltar_restaurantes(self):
        """Volta para a tela de restaurantes"""
        self.manager.current = "restaurantes"

    def carregar_detalhes(self):
        """Carrega os detalhes do restaurante selecionado"""
        try:
            if (
                hasattr(MeuApp, "restaurante_selecionado")
                and MeuApp.restaurante_selecionado
            ):
                restaurante = MeuApp.restaurante_selecionado

                # Atualizar informações na tela
                self.ids.nome_restaurante.text = restaurante["nome"]
                self.ids.categoria_restaurante.text = restaurante["categoria"]
                self.ids.descricao_restaurante.text = restaurante["descricao"]
                self.ids.preco_medio.text = restaurante["preco_medio"]
                self.ids.tempo_entrega.text = restaurante["tempo_entrega"]
                self.ids.especialidade.text = restaurante["especialidade"]

                # Carregar imagem se existir
                if "imagem" in restaurante:
                    self.ids.imagem_restaurante.source = restaurante["imagem"]

        except Exception as e:
            print(f"❌ Erro ao carregar detalhes do restaurante: {e}")

    def toggle_favorito(self):
        """Adiciona/remove restaurante dos favoritos"""
        # Implementar lógica de favoritos para restaurantes se necessário
        pass

    def ver_cardapio_completo(self):
        """Navega para o cardápio completo do restaurante"""
        self.manager.current = "cardapio_restaurante"

    def como_chegar(self):
        """Mostra como chegar ao restaurante"""
        print("🗺️ Abrindo localização do restaurante")
        # Implementar navegação para o mapa ou GPS
        pass

    def ligar_restaurante(self):
        """Liga para o restaurante"""
        print("📞 Ligando para o restaurante")
        # Implementar funcionalidade de ligação
        pass

    def fazer_reserva(self):
        """Faz uma reserva no restaurante"""
        print("🍽️ Fazendo reserva no restaurante")
        # Implementar sistema de reservas
        pass

    def ir_para_principal(self):
        """Volta para a tela principal"""
        self.manager.current = "principal"


class TelaShowsEventos(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.shows_data = []
        self.shows_filtrados = []
        self.filtro_atual = "Hoje"
        self.busca_ativa = False

    def on_enter(self, *args):
        """Carrega os shows quando entra na tela"""
        self.carregar_shows_data()
        self.filtrar_por_periodo("Hoje")

    def voltar_principal(self):
        """Volta para a tela principal"""
        self.manager.current = "principal"

    def abrir_busca(self):
        """Abre/fecha a barra de busca"""
        from kivy.animation import Animation
        from kivy.metrics import dp

        barra_busca = self.ids.barra_busca

        if not self.busca_ativa:
            # Abrir busca
            anim = Animation(height=dp(56), opacity=1, duration=0.3)
            anim.start(barra_busca)
            self.busca_ativa = True
            # Focar no campo de busca
            Clock.schedule_once(lambda dt: self.ids.campo_busca.focus, 0.4)
        else:
            # Fechar busca
            anim = Animation(height=0, opacity=0, duration=0.3)
            anim.start(barra_busca)
            self.busca_ativa = False
            self.ids.campo_busca.text = ""
            self.filtrar_por_periodo(self.filtro_atual)

    def buscar_shows(self, texto):
        """Busca shows pelo texto digitado"""
        if not texto.strip():
            self.filtrar_por_periodo(self.filtro_atual)
            return

        texto_lower = texto.lower()
        shows_encontrados = []

        for show in self.shows_data:
            if (
                texto_lower in show["nome"].lower()
                or texto_lower in show["categoria"].lower()
                or texto_lower in show["local"].lower()
                or texto_lower in show["descricao"].lower()
            ):
                shows_encontrados.append(show)

        self.shows_filtrados = shows_encontrados
        self.carregar_shows()

    def carregar_shows_data(self):
        """Carrega os dados dos shows e eventos do banco de dados"""
        self.shows_data = obter_shows()
        print(f"✅ {len(self.shows_data)} shows carregados do banco de dados")

    def filtrar_por_periodo(self, periodo):
        """Filtra shows por período com visual moderno"""
        self.filtro_atual = periodo

        # Atualizar visual dos chips modernos
        chips_info = [
            ("chip_hoje", "Hoje"),
            ("chip_proximos", "Próximos"),
            ("chip_destaques", "Destaques"),
        ]

        for chip_id, chip_periodo in chips_info:
            try:
                chip = self.ids[chip_id]
                chip_label = chip.children[0]  # O MDLabel dentro do MDCard

                if periodo == chip_periodo:
                    # Chip ativo
                    chip.md_bg_color = [0.13, 0.45, 0.85, 1]
                    chip.elevation = 4
                    chip_label.text_color = [1, 1, 1, 1]
                    chip_label.bold = True
                else:
                    # Chip inativo
                    chip.md_bg_color = [1, 1, 1, 1]
                    chip.elevation = 2
                    chip_label.text_color = [0.13, 0.45, 0.85, 1]
                    chip_label.bold = False
            except Exception as e:
                print(f"Erro ao atualizar chip {chip_id}: {e}")

        # Filtrar shows
        if periodo == "Destaques":
            self.shows_filtrados = [
                show for show in self.shows_data if show.get("destaque", False)
            ]
        elif periodo == "Hoje":
            self.shows_filtrados = [
                show for show in self.shows_data if "Hoje" in show.get("periodo", "")
            ]
        elif periodo == "Próximos":
            self.shows_filtrados = [
                show
                for show in self.shows_data
                if show.get("periodo", "") in ["Próximos", "Amanhã"]
            ]
        else:
            self.shows_filtrados = [
                show for show in self.shows_data if show.get("periodo", "") == periodo
            ]

        print(f"🔍 Filtro '{periodo}': {len(self.shows_filtrados)} shows encontrados")
        self.carregar_shows()

    def carregar_shows(self):
        """Carrega e exibe os shows na interface"""
        try:
            container = self.ids.grid_shows
            container.clear_widgets()

            for show in self.shows_filtrados:
                card = self.criar_card_show(show)
                container.add_widget(card)

            print(f"✅ Exibindo {len(self.shows_filtrados)} shows")
        except Exception as e:
            print(f"❌ Erro ao exibir shows: {e}")

    def criar_card_show(self, show):
        """Cria um card moderno para show/evento sem sobreposições"""
        from kivymd.uix.card import MDCard
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.label import MDLabel, MDIcon
        from kivymd.uix.button import MDRaisedButton, MDIconButton
        from kivymd.uix.fitimage import FitImage
        from kivy.uix.relativelayout import RelativeLayout
        from kivy.metrics import dp

        # Card principal com elevação reduzida para evitar bugs
        card = MDCard(
            size_hint_y=None,
            height=dp(360),
            elevation=3,  # Reduzido para evitar bugs de sombra
            radius=[16, 16, 16, 16],
            md_bg_color=[1, 1, 1, 1],
            padding=0,
            ripple_behavior=True,
            on_release=lambda x: self.ir_para_detalhes_show(show["nome"]),
        )

        # Layout principal
        main_layout = MDBoxLayout(orientation="vertical", spacing=0)

        # Container da imagem sem overlay complexo
        image_container = RelativeLayout(size_hint_y=None, height=dp(200))

        # Imagem do show
        try:
            imagem_path = self.obter_imagem_show(show)
            image = FitImage(
                source=imagem_path,
                radius=[16, 16, 0, 0],
                allow_stretch=True,
                keep_ratio=True,
            )
            image_container.add_widget(image)
        except Exception as e:
            print(f"Erro ao carregar imagem: {e}")
            # Placeholder simples
            placeholder = MDCard(
                md_bg_color=[0.95, 0.95, 0.95, 1], radius=[16, 16, 0, 0]
            )
            placeholder_icon = MDIcon(
                icon="drama-masks",
                theme_icon_color="Custom",
                icon_color=[0.6, 0.6, 0.6, 1],
                icon_size=dp(50),
                halign="center",
                valign="center",
            )
            placeholder.add_widget(placeholder_icon)
            image_container.add_widget(placeholder)

        main_layout.add_widget(image_container)

        # Área de informações organizada
        info_layout = MDBoxLayout(
            orientation="vertical",
            padding=[dp(16), dp(12), dp(16), dp(12)],
            spacing=dp(8),
            size_hint_y=None,
            height=dp(160),
        )

        # Header com nome e preço
        header_layout = MDBoxLayout(
            orientation="horizontal", size_hint_y=None, height=dp(28)
        )

        nome_label = MDLabel(
            text=show["nome"],
            font_size=dp(16),
            bold=True,
            theme_text_color="Primary",
            size_hint_x=0.7,
            text_size=(None, None),
            halign="left",
        )
        header_layout.add_widget(nome_label)

        # Badge de preço integrado
        preco_cor = (
            [0.2, 0.7, 0.3, 1] if show["preco"] == "Grátis" else [1, 0.4, 0.2, 1]
        )
        preco_label = MDLabel(
            text=show["preco"],
            font_size=dp(12),
            bold=True,
            theme_text_color="Custom",
            text_color=preco_cor,
            size_hint_x=0.3,
            halign="right",
        )
        header_layout.add_widget(preco_label)
        info_layout.add_widget(header_layout)

        # Categoria
        categoria_label = MDLabel(
            text=show.get("categoria", "Show"),
            font_size=dp(11),
            theme_text_color="Custom",
            text_color=[0.13, 0.45, 0.85, 1],
            size_hint_y=None,
            height=dp(16),
        )
        info_layout.add_widget(categoria_label)

        # Informações básicas
        info_grid = MDBoxLayout(
            orientation="vertical", spacing=dp(4), size_hint_y=None, height=dp(40)
        )

        # Horário
        horario_layout = MDBoxLayout(
            orientation="horizontal", spacing=dp(6), size_hint_y=None, height=dp(18)
        )
        horario_layout.add_widget(
            MDIcon(
                icon="clock-outline",
                theme_icon_color="Custom",
                icon_color=[0.6, 0.6, 0.6, 1],
                size_hint_x=None,
                width=dp(14),
            )
        )
        horario_layout.add_widget(
            MDLabel(
                text=show["horario"], font_size=dp(12), theme_text_color="Secondary"
            )
        )
        info_grid.add_widget(horario_layout)

        # Local
        local_layout = MDBoxLayout(
            orientation="horizontal", spacing=dp(6), size_hint_y=None, height=dp(18)
        )
        local_layout.add_widget(
            MDIcon(
                icon="map-marker",
                theme_icon_color="Custom",
                icon_color=[0.6, 0.6, 0.6, 1],
                size_hint_x=None,
                width=dp(14),
            )
        )
        local_layout.add_widget(
            MDLabel(text=show["local"], font_size=dp(12), theme_text_color="Secondary")
        )
        info_grid.add_widget(local_layout)
        info_layout.add_widget(info_grid)

        # Descrição resumida
        desc_text = show.get("descricao", "")
        if len(desc_text) > 60:
            desc_text = desc_text[:57] + "..."

        desc_label = MDLabel(
            text=desc_text,
            font_size=dp(11),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(24),
            text_size=(None, None),
            halign="left",
        )
        info_layout.add_widget(desc_label)

        # Botão de ação único
        if show["preco"] == "Grátis":
            botao_texto = "Ver Detalhes"
            botao_cor = [0.2, 0.7, 0.3, 1]
        else:
            botao_texto = "Comprar"
            botao_cor = [1, 0.4, 0.2, 1]

        botao_acao = MDRaisedButton(
            text=botao_texto,
            md_bg_color=botao_cor,
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1],
            size_hint_y=None,
            height=dp(36),
            font_size=dp(12),
            radius=[18, 18, 18, 18],
            elevation=2,
            on_release=lambda x: self.acao_show(show),
        )
        info_layout.add_widget(botao_acao)

        main_layout.add_widget(info_layout)
        card.add_widget(main_layout)

        return card

    def obter_imagem_show(self, show):
        """Mapeia a imagem correta para cada show"""
        nome_show = show["nome"].lower()

        # Mapeamento de imagens específicas
        mapeamento_imagens = {
            "circo mágico infinity": "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina de shows e eventos/circo magico infinity.png",
            "show das águas dançantes": "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina de shows e eventos/show das afuas dancantes.png",
            "concerto rock infinity": "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina de shows e eventos/concerto rock infinity.png",
            "aventura dos pequenos": "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina de shows e eventos/aventura dos peguenos.png",
            "festival de verão": "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina principal/Musical Magico.png",
        }

        # Buscar imagem específica
        for nome_key, imagem_path in mapeamento_imagens.items():
            if nome_key in nome_show:
                return imagem_path

        # Imagem padrão baseada na categoria
        categoria = show.get("categoria", "").lower()
        if "circo" in categoria:
            return "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina de shows e eventos/circo magico infinity.png"
        elif "musical" in categoria:
            return "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina principal/Musical Magico.png"
        elif "aquático" in categoria:
            return "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina de shows e eventos/show das afuas dancantes.png"
        elif "infantil" in categoria:
            return "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina de shows e eventos/aventura dos peguenos.png"

        # Imagem padrão
        return show.get("imagem_path", "assets/imagens/placeholder.png")

    def favoritar_show(self, show):
        """Adiciona/remove show dos favoritos"""
        try:
            print(f"❤️ Show '{show['nome']}' favoritado")
            from kivymd.toast import toast

            toast(f"'{show['nome']}' adicionado aos favoritos!")
        except Exception as e:
            print(f"❌ Erro ao favoritar show: {e}")

    def compartilhar_show(self, show):
        """Compartilha informações do show"""
        try:
            print(f"📤 Compartilhando show '{show['nome']}'")
            from kivymd.toast import toast

            toast(f"Compartilhando '{show['nome']}'...")
        except Exception as e:
            print(f"❌ Erro ao compartilhar show: {e}")

    def acao_show(self, show):
        """Ação do botão do show (ver detalhes ou adicionar ao calendário)"""
        if show["preco"] == "Grátis":
            self.ir_para_detalhes_show(show["nome"])
        else:
            self.adicionar_ao_calendario(show)

    def adicionar_ao_calendario(self, show):
        """Adiciona o show ao calendário do usuário"""
        try:
            # Aqui você pode implementar a lógica para adicionar ao calendário
            # Por exemplo, salvar no banco de dados local ou integrar com calendário do sistema
            print(f"✅ Show '{show['nome']}' adicionado ao calendário")

            # Mostrar feedback visual
            from kivymd.toast import toast

            toast(f"'{show['nome']}' adicionado ao calendário!")

        except Exception as e:
            print(f"❌ Erro ao adicionar ao calendário: {e}")

    def ir_para_detalhes_show(self, nome_show):
        """Navega para os detalhes do show"""
        # Armazenar o show selecionado globalmente
        for show in self.shows_data:
            if show["nome"] == nome_show:
                MeuApp.show_selecionado = show
                break

        self.manager.current = "detalhes_show"

    def adicionar_novo_show(
        self,
        nome,
        categoria,
        horario,
        local,
        descricao,
        imagem_path,
        preco,
        duracao,
        classificacao,
        periodo,
        destaque=False,
    ):
        """Adiciona um novo show ao banco de dados"""
        show_id = adicionar_show(
            nome,
            categoria,
            horario,
            local,
            descricao,
            imagem_path,
            preco,
            duracao,
            classificacao,
            periodo,
            destaque,
        )
        if show_id:
            self.carregar_shows_data()  # Recarrega os dados
            self.filtrar_por_periodo(self.filtro_atual)  # Reaplica o filtro atual
            return show_id
        return None

    def editar_show(
        self,
        show_id,
        nome,
        categoria,
        horario,
        local,
        descricao,
        imagem_path,
        preco,
        duracao,
        classificacao,
        periodo,
        destaque=False,
    ):
        """Edita um show existente"""
        sucesso = atualizar_show(
            show_id,
            nome,
            categoria,
            horario,
            local,
            descricao,
            imagem_path,
            preco,
            duracao,
            classificacao,
            periodo,
            destaque,
        )
        if sucesso:
            self.carregar_shows_data()  # Recarrega os dados
            self.filtrar_por_periodo(self.filtro_atual)  # Reaplica o filtro atual
        return sucesso

    def excluir_show(self, show_id):
        """Exclui um show do banco de dados"""
        sucesso = remover_show(show_id)
        if sucesso:
            self.carregar_shows_data()  # Recarrega os dados
            self.filtrar_por_periodo(self.filtro_atual)  # Reaplica o filtro atual
        return sucesso

    def obter_show_por_nome(self, nome_show):
        """Obtém um show específico pelo nome"""
        for show in self.shows_data:
            if show["nome"] == nome_show:
                return show
        return None

    def recarregar_shows(self):
        """Recarrega todos os shows do banco de dados"""
        self.carregar_shows_data()
        self.filtrar_por_periodo(self.filtro_atual)

    def exemplo_adicionar_show(self):
        """Exemplo de como adicionar um novo show programaticamente"""
        novo_show_id = self.adicionar_novo_show(
            nome="Show de Exemplo",
            categoria="Musical",
            horario="Hoje, 19:00 - 20:00",
            local="Palco Central",
            descricao="Este é um exemplo de como adicionar um novo show ao banco de dados.",
            imagem_path="assets/imagens/placeholder.png",
            preco="R$ 30,00",
            duracao="60 min",
            classificacao="Livre",
            periodo="Hoje",
            destaque=False,
        )

        if novo_show_id:
            print(f"✅ Show de exemplo criado com ID: {novo_show_id}")
        else:
            print("❌ Erro ao criar show de exemplo")

        return novo_show_id


class TelaDetalhesShow(Screen):
    """Tela de detalhes de shows/eventos com design profissional e minimalista"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.evento_atual = None
        self.is_favorito = False
        self.galeria_imagens = []

    def on_enter(self, *args):
        """Carrega os detalhes quando entra na tela"""
        self.carregar_detalhes_evento()

    def carregar_detalhes_evento(self):
        """Carrega os detalhes do evento selecionado"""
        try:
            if hasattr(MeuApp, "show_selecionado") and MeuApp.show_selecionado:
                self.evento_atual = MeuApp.show_selecionado
                self.atualizar_interface()
                self.verificar_favorito()
                print(f"✅ Detalhes carregados para: {self.evento_atual.get('nome')}")
            else:
                print("❌ Nenhum evento selecionado")

        except Exception as e:
            print(f"❌ Erro ao carregar detalhes: {e}")

    def atualizar_interface(self):
        """Atualiza todos os elementos da interface com os dados do evento"""
        try:
            evento = self.evento_atual

            # Hero Section
            self.ids.nome_evento_hero.text = evento.get("nome", "Evento")
            self.ids.data_evento_hero.text = evento.get("horario", "")
            self.ids.local_evento_hero.text = evento.get("local", "")

            # Chips de categoria e preço
            self.ids.categoria_evento_chip.text = evento.get("categoria", "Evento")
            preco = evento.get("preco", "Grátis")
            self.ids.preco_evento_chip.text = preco

            # Definir cor do chip de preço
            if preco == "Grátis":
                self.ids.preco_evento_chip.color = [0.2, 0.7, 0.3, 1]
            else:
                self.ids.preco_evento_chip.color = [1, 0.4, 0.2, 1]

            # Descrição
            self.ids.descricao_evento.text = evento.get(
                "descricao", "Descrição não disponível"
            )

            # Informações detalhadas
            self.ids.duracao_evento.text = evento.get("duracao", "60 min")
            self.ids.classificacao_evento.text = evento.get("classificacao", "Livre")
            self.ids.capacidade_evento.text = "500 pessoas"  # Valor padrão
            self.ids.status_evento.text = "Vagas disponíveis"

            # Localização
            self.ids.endereco_evento.text = (
                f"{evento.get('local', '')} - Área Central do Parque"
            )

            # Botão de ação principal
            self.ids.preco_evento_botao.text = preco
            if preco == "Grátis":
                self.ids.botao_acao_principal.text = "Participar Gratuitamente"
                self.ids.preco_evento_botao.text_color = [0.2, 0.7, 0.3, 1]
            else:
                self.ids.botao_acao_principal.text = f"Comprar por {preco}"
                self.ids.preco_evento_botao.text_color = [1, 0.4, 0.2, 1]

            # Carregar imagem principal
            self.carregar_imagem_evento()

        except Exception as e:
            print(f"❌ Erro ao atualizar interface: {e}")

    def carregar_imagem_evento(self):
        """Carrega a imagem principal do evento"""
        try:
            evento = self.evento_atual
            imagem_path = evento.get("imagem_path", "")

            # Se não tiver imagem específica, usar baseado no nome
            if not imagem_path:
                nome_evento = evento.get("nome", "").lower()
                if "circo" in nome_evento:
                    imagem_path = "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina de shows e eventos/circo magico infinity.png"
                elif "águas" in nome_evento or "agua" in nome_evento:
                    imagem_path = "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina de shows e eventos/show das afuas dancantes.png"
                elif "rock" in nome_evento or "concerto" in nome_evento:
                    imagem_path = "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina de shows e eventos/concerto rock infinity.png"
                elif "aventura" in nome_evento or "pequenos" in nome_evento:
                    imagem_path = "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina de shows e eventos/aventura dos peguenos.png"
                else:
                    imagem_path = "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina principal/Musical Magico.png"

            self.ids.imagem_evento_hero.source = imagem_path

        except Exception as e:
            print(f"❌ Erro ao carregar imagem: {e}")

    def acao_principal_evento(self):
        """Ação do botão principal (participar ou comprar)"""
        try:
            evento = self.evento_atual
            preco = evento.get("preco", "Grátis")

            if preco == "Grátis":
                self.participar_evento_gratuito()
            else:
                self.comprar_ingresso_evento()

        except Exception as e:
            print(f"❌ Erro na ação principal: {e}")

    def participar_evento_gratuito(self):
        """Registra participação em evento gratuito"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.button import MDFlatButton, MDRaisedButton

            def confirmar_participacao(*args):
                dialog.dismiss()
                self.registrar_participacao()

            dialog = MDDialog(
                title="Confirmar Participação",
                text=f"Deseja confirmar sua participação no evento '{self.evento_atual.get('nome')}'?",
                buttons=[
                    MDFlatButton(
                        text="CANCELAR",
                        theme_text_color="Custom",
                        text_color=[0.5, 0.5, 0.5, 1],
                        on_release=lambda x: dialog.dismiss(),
                    ),
                    MDRaisedButton(
                        text="CONFIRMAR",
                        md_bg_color=[0.1, 0.4, 0.8, 1],
                        theme_text_color="Custom",
                        text_color=[1, 1, 1, 1],
                        on_release=confirmar_participacao,
                    ),
                ],
            )
            dialog.open()

        except Exception as e:
            print(f"❌ Erro ao participar do evento: {e}")

    def comprar_ingresso_evento(self):
        """Navega para compra de ingresso do evento"""
        try:
            print(f"💳 Comprando ingresso para: {self.evento_atual.get('nome')}")
            # Aqui você pode navegar para uma tela de pagamento específica
            from kivymd.toast import toast

            toast("Redirecionando para pagamento...")

        except Exception as e:
            print(f"❌ Erro ao comprar ingresso: {e}")

    def registrar_participacao(self):
        """Registra a participação do usuário no evento"""
        try:
            if not hasattr(MeuApp, "usuario_logado") or not MeuApp.usuario_logado:
                from kivymd.toast import toast

                toast("Faça login para participar do evento")
                return

            # Aqui você salvaria no banco de dados
            from kivymd.toast import toast

            toast(f"✅ Participação confirmada em '{self.evento_atual.get('nome')}'!")

            # Atualizar botão
            self.ids.botao_acao_principal.text = "✓ Participação Confirmada"
            self.ids.botao_acao_principal.md_bg_color = [0.2, 0.7, 0.3, 1]
            self.ids.botao_acao_principal.disabled = True

            print(f"✅ Participação registrada: {self.evento_atual.get('nome')}")

        except Exception as e:
            print(f"❌ Erro ao registrar participação: {e}")

    def toggle_favorito(self):
        """Adiciona/remove evento dos favoritos"""
        try:
            if not hasattr(MeuApp, "usuario_logado") or not MeuApp.usuario_logado:
                from kivymd.toast import toast

                toast("Faça login para favoritar eventos")
                return

            if self.is_favorito:
                self.remover_favorito()
            else:
                self.adicionar_favorito()

        except Exception as e:
            print(f"❌ Erro ao alternar favorito: {e}")

    def adicionar_favorito(self):
        """Adiciona evento aos favoritos"""
        try:
            # Aqui você salvaria no banco de dados
            self.is_favorito = True
            self.ids.botao_favoritar.icon = "heart"

            from kivymd.toast import toast

            toast("❤️ Evento adicionado aos favoritos!")

            print(f"❤️ Favorito adicionado: {self.evento_atual.get('nome')}")

        except Exception as e:
            print(f"❌ Erro ao adicionar favorito: {e}")

    def remover_favorito(self):
        """Remove evento dos favoritos"""
        try:
            # Aqui você removeria do banco de dados
            self.is_favorito = False
            self.ids.botao_favoritar.icon = "heart-outline"

            from kivymd.toast import toast

            toast("💔 Evento removido dos favoritos")

            print(f"💔 Favorito removido: {self.evento_atual.get('nome')}")

        except Exception as e:
            print(f"❌ Erro ao remover favorito: {e}")

    def verificar_favorito(self):
        """Verifica se o evento está nos favoritos do usuário"""
        try:
            # Aqui você verificaria no banco de dados
            # Por enquanto, definir como False
            self.is_favorito = False
            self.ids.botao_favoritar.icon = "heart-outline"

        except Exception as e:
            print(f"❌ Erro ao verificar favorito: {e}")

    def compartilhar_evento(self):
        """Compartilha informações do evento"""
        try:
            evento = self.evento_atual
            texto_compartilhar = f"""
🎭 {evento.get('nome')}

📅 {evento.get('horario')}
📍 {evento.get('local')}
💰 {evento.get('preco')}

{evento.get('descricao')}

Venha participar deste evento incrível no Infinity Park! 🎉
            """.strip()

            print(f"📤 Compartilhando evento: {evento.get('nome')}")
            print(texto_compartilhar)

            from kivymd.toast import toast

            toast("📤 Evento compartilhado!")

        except Exception as e:
            print(f"❌ Erro ao compartilhar evento: {e}")

    def abrir_mapa_localizacao(self):
        """Abre o mapa com a localização do evento"""
        try:
            print(f"🗺️ Abrindo mapa para: {self.evento_atual.get('local')}")

            # Definir local no mapa e navegar
            MeuApp.local_mapa_selecionado = {
                "nome": self.evento_atual.get("local"),
                "tipo": "evento",
                "evento": self.evento_atual,
            }

            self.manager.current = "mapa"

        except Exception as e:
            print(f"❌ Erro ao abrir mapa: {e}")

    def abrir_galeria_completa(self):
        """Abre galeria completa de imagens do evento"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.boxlayout import MDBoxLayout
            from kivymd.uix.button import MDFlatButton
            from kivymd.uix.card import MDCard
            from kivymd.uix.fitimage import FitImage

            content = MDBoxLayout(
                orientation="vertical", spacing="10dp", size_hint_y=None, height="400dp"
            )

            # Adicionar imagens da galeria
            imagens = [
                "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina de shows e eventos/circo magico infinity.png",
                "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina de shows e eventos/show das afuas dancantes.png",
                "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina de shows e eventos/concerto rock infinity.png",
            ]

            for imagem_path in imagens:
                img_card = MDCard(
                    size_hint_y=None,
                    height="120dp",
                    elevation=2,
                    radius=[10, 10, 10, 10],
                )

                img = FitImage(source=imagem_path, allow_stretch=True, keep_ratio=True)

                img_card.add_widget(img)
                content.add_widget(img_card)

            dialog = MDDialog(
                title="Galeria do Evento",
                type="custom",
                content_cls=content,
                buttons=[
                    MDFlatButton(
                        text="FECHAR",
                        theme_text_color="Custom",
                        text_color=[0.5, 0.5, 0.5, 1],
                        on_release=lambda x: dialog.dismiss(),
                    )
                ],
            )
            dialog.open()

        except Exception as e:
            print(f"❌ Erro ao abrir galeria: {e}")

    def voltar_shows(self):
        """Volta para a tela de shows"""
        self.manager.current = "shows_eventos"

    def reproduzir_preview(self):
        """Reproduz preview do show (se disponível)"""
        try:
            print("▶️ Reproduzindo preview do show...")
            from kivymd.toast import toast

            toast("Reproduzindo preview...")
        except Exception as e:
            print(f"❌ Erro ao reproduzir preview: {e}")

    def mostrar_aba(self, aba):
        """Mostra o conteúdo da aba selecionada com visual moderno"""
        try:
            self.aba_atual = aba

            # Atualizar visual das abas modernas
            abas_info = [
                ("btn_detalhes", "detalhes"),
                ("btn_galeria", "galeria"),
                ("btn_mapa", "mapa"),
                ("btn_informacoes", "informacoes"),
            ]

            for btn_id, aba_nome in abas_info:
                try:
                    btn_card = self.ids[btn_id]
                    btn_label = btn_card.children[0]  # O MDLabel dentro do MDCard

                    if aba == aba_nome:
                        # Aba ativa
                        btn_card.md_bg_color = [0.13, 0.45, 0.85, 1]
                        btn_card.elevation = 4
                        btn_label.text_color = [1, 1, 1, 1]
                        btn_label.bold = True
                    else:
                        # Aba inativa
                        btn_card.md_bg_color = [1, 1, 1, 1]
                        btn_card.elevation = 2
                        btn_label.text_color = [0.6, 0.6, 0.6, 1]
                        btn_label.bold = False
                except Exception as e:
                    print(f"Erro ao atualizar aba {btn_id}: {e}")

            # Limpar conteúdo atual
            container = self.ids.conteudo_abas
            container.clear_widgets()

            # Adicionar conteúdo da aba
            if aba == "detalhes":
                self.mostrar_detalhes()
            elif aba == "galeria":
                self.mostrar_galeria()
            elif aba == "mapa":
                self.mostrar_mapa()
            elif aba == "informacoes":
                self.mostrar_informacoes()

        except Exception as e:
            print(f"❌ Erro ao mostrar aba: {e}")
            import traceback

            traceback.print_exc()

    def mostrar_detalhes(self):
        """Mostra os detalhes do show com design moderno"""
        from kivymd.uix.label import MDLabel, MDIcon
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.card import MDCard
        from kivymd.uix.gridlayout import MDGridLayout
        from kivy.metrics import dp

        container = self.ids.conteudo_abas

        if hasattr(MeuApp, "show_selecionado") and MeuApp.show_selecionado:
            show = MeuApp.show_selecionado

            # Card de Descrição
            desc_card = MDCard(
                size_hint_y=None,
                height=dp(160),
                elevation=3,
                md_bg_color=[1, 1, 1, 1],
                radius=[15, 15, 15, 15],
                padding=[dp(20), dp(16), dp(20), dp(16)],
            )

            desc_layout = MDBoxLayout(orientation="vertical", spacing=dp(12))

            # Título com ícone
            title_layout = MDBoxLayout(
                orientation="horizontal", spacing=dp(8), size_hint_y=None, height=dp(24)
            )

            title_layout.add_widget(
                MDIcon(
                    icon="information",
                    theme_icon_color="Custom",
                    icon_color=[0.13, 0.45, 0.85, 1],
                    size_hint_x=None,
                    width=dp(24),
                )
            )

            title_layout.add_widget(
                MDLabel(
                    text="Sobre o Show",
                    font_size=dp(18),
                    bold=True,
                    theme_text_color="Primary",
                )
            )

            desc_layout.add_widget(title_layout)

            # Descrição
            desc_text = show.get("descricao", "")
            if not desc_text:
                # Descrições padrão baseadas no tipo de show
                nome_show = show.get("nome", "").lower()
                if "circo" in nome_show:
                    desc_text = "Uma experiência mágica com acrobacias aéreas, malabarismo e muita diversão para toda a família. Prepare-se para se encantar com números únicos e emocionantes."
                elif "águas" in nome_show:
                    desc_text = "Um espetáculo aquático deslumbrante com jatos d'água sincronizados, luzes coloridas e música envolvente. Uma experiência sensorial única."
                elif "rock" in nome_show:
                    desc_text = "Concerto de rock com as melhores bandas nacionais e internacionais. Uma noite de energia pura e música de qualidade."
                elif "aventura" in nome_show:
                    desc_text = "Show especialmente criado para as crianças, com personagens divertidos, música animada e muita interação."
                else:
                    desc_text = "Uma experiência única no Infinity Park com entretenimento de alta qualidade para toda a família."

            desc_label = MDLabel(
                text=desc_text,
                font_size=dp(14),
                theme_text_color="Secondary",
                text_size=(None, None),
                halign="left",
                valign="top",
            )
            desc_layout.add_widget(desc_label)

            desc_card.add_widget(desc_layout)
            container.add_widget(desc_card)

            # Card de Informações Técnicas
            info_card = MDCard(
                size_hint_y=None,
                height=dp(200),
                elevation=3,
                md_bg_color=[1, 1, 1, 1],
                radius=[15, 15, 15, 15],
                padding=[dp(20), dp(16), dp(20), dp(16)],
            )

            info_layout = MDBoxLayout(orientation="vertical", spacing=dp(16))

            # Título
            info_title_layout = MDBoxLayout(
                orientation="horizontal", spacing=dp(8), size_hint_y=None, height=dp(24)
            )

            info_title_layout.add_widget(
                MDIcon(
                    icon="clock-outline",
                    theme_icon_color="Custom",
                    icon_color=[0.13, 0.45, 0.85, 1],
                    size_hint_x=None,
                    width=dp(24),
                )
            )

            info_title_layout.add_widget(
                MDLabel(
                    text="Informações do Evento",
                    font_size=dp(18),
                    bold=True,
                    theme_text_color="Primary",
                )
            )

            info_layout.add_widget(info_title_layout)

            # Grid de informações
            info_grid = MDGridLayout(
                cols=2, spacing=dp(16), size_hint_y=None, height=dp(120)
            )

            # Duração
            duracao_box = MDBoxLayout(orientation="vertical", spacing=dp(4))
            duracao_box.add_widget(
                MDLabel(
                    text="Duração",
                    font_size=dp(12),
                    theme_text_color="Secondary",
                    size_hint_y=None,
                    height=dp(16),
                )
            )
            duracao_box.add_widget(
                MDLabel(
                    text=show.get("duracao", "60 min"),
                    font_size=dp(16),
                    bold=True,
                    theme_text_color="Primary",
                    size_hint_y=None,
                    height=dp(20),
                )
            )
            info_grid.add_widget(duracao_box)

            # Classificação
            class_box = MDBoxLayout(orientation="vertical", spacing=dp(4))
            class_box.add_widget(
                MDLabel(
                    text="Classificação",
                    font_size=dp(12),
                    theme_text_color="Secondary",
                    size_hint_y=None,
                    height=dp(16),
                )
            )
            class_box.add_widget(
                MDLabel(
                    text=show.get("classificacao", "Livre"),
                    font_size=dp(16),
                    bold=True,
                    theme_text_color="Primary",
                    size_hint_y=None,
                    height=dp(20),
                )
            )
            info_grid.add_widget(class_box)

            # Categoria
            cat_box = MDBoxLayout(orientation="vertical", spacing=dp(4))
            cat_box.add_widget(
                MDLabel(
                    text="Categoria",
                    font_size=dp(12),
                    theme_text_color="Secondary",
                    size_hint_y=None,
                    height=dp(16),
                )
            )
            cat_box.add_widget(
                MDLabel(
                    text=show.get("categoria", "Show"),
                    font_size=dp(16),
                    bold=True,
                    theme_text_color="Primary",
                    size_hint_y=None,
                    height=dp(20),
                )
            )
            info_grid.add_widget(cat_box)

            # Capacidade
            cap_box = MDBoxLayout(orientation="vertical", spacing=dp(4))
            cap_box.add_widget(
                MDLabel(
                    text="Capacidade",
                    font_size=dp(12),
                    theme_text_color="Secondary",
                    size_hint_y=None,
                    height=dp(16),
                )
            )
            cap_box.add_widget(
                MDLabel(
                    text="500 pessoas",
                    font_size=dp(16),
                    bold=True,
                    theme_text_color="Primary",
                    size_hint_y=None,
                    height=dp(20),
                )
            )
            info_grid.add_widget(cap_box)

            info_layout.add_widget(info_grid)
            info_card.add_widget(info_layout)
            container.add_widget(info_card)

    def mostrar_galeria(self):
        """Mostra a galeria de imagens do show"""
        from kivymd.uix.label import MDLabel, MDIcon
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.card import MDCard
        from kivymd.uix.gridlayout import MDGridLayout
        from kivymd.uix.fitimage import FitImage
        from kivy.metrics import dp

        container = self.ids.conteudo_abas

        # Card de galeria
        galeria_card = MDCard(
            size_hint_y=None,
            height=dp(300),
            elevation=3,
            md_bg_color=[1, 1, 1, 1],
            radius=[15, 15, 15, 15],
            padding=[dp(20), dp(16), dp(20), dp(16)],
        )

        galeria_layout = MDBoxLayout(orientation="vertical", spacing=dp(16))

        # Título
        title_layout = MDBoxLayout(
            orientation="horizontal", spacing=dp(8), size_hint_y=None, height=dp(24)
        )

        title_layout.add_widget(
            MDIcon(
                icon="image-multiple",
                theme_icon_color="Custom",
                icon_color=[0.13, 0.45, 0.85, 1],
                size_hint_x=None,
                width=dp(24),
            )
        )

        title_layout.add_widget(
            MDLabel(
                text="Galeria de Fotos",
                font_size=dp(18),
                bold=True,
                theme_text_color="Primary",
            )
        )

        galeria_layout.add_widget(title_layout)

        # Grid de imagens
        images_grid = MDGridLayout(
            cols=2, spacing=dp(12), size_hint_y=None, height=dp(200)
        )

        # Imagens de exemplo (você pode expandir isso)
        for i in range(4):
            img_card = MDCard(
                elevation=2, radius=[10, 10, 10, 10], ripple_behavior=True
            )

            # Placeholder para imagem
            placeholder = MDCard(
                md_bg_color=[0.95, 0.95, 0.95, 1], radius=[10, 10, 10, 10]
            )

            placeholder_icon = MDIcon(
                icon="image",
                theme_icon_color="Custom",
                icon_color=[0.6, 0.6, 0.6, 1],
                icon_size=dp(40),
                halign="center",
                valign="center",
            )
            placeholder.add_widget(placeholder_icon)
            img_card.add_widget(placeholder)
            images_grid.add_widget(img_card)

        galeria_layout.add_widget(images_grid)
        galeria_card.add_widget(galeria_layout)
        container.add_widget(galeria_card)

    def mostrar_mapa(self):
        """Mostra o mapa de localização do show"""
        from kivymd.uix.label import MDLabel, MDIcon
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.card import MDCard
        from kivymd.uix.button import MDRaisedButton
        from kivy.metrics import dp

        container = self.ids.conteudo_abas

        # Card do mapa
        mapa_card = MDCard(
            size_hint_y=None,
            height=dp(250),
            elevation=3,
            md_bg_color=[1, 1, 1, 1],
            radius=[15, 15, 15, 15],
            padding=[dp(20), dp(16), dp(20), dp(16)],
        )

        mapa_layout = MDBoxLayout(orientation="vertical", spacing=dp(16))

        # Título
        title_layout = MDBoxLayout(
            orientation="horizontal", spacing=dp(8), size_hint_y=None, height=dp(24)
        )

        title_layout.add_widget(
            MDIcon(
                icon="map-marker",
                theme_icon_color="Custom",
                icon_color=[0.13, 0.45, 0.85, 1],
                size_hint_x=None,
                width=dp(24),
            )
        )

        title_layout.add_widget(
            MDLabel(
                text="Localização",
                font_size=dp(18),
                bold=True,
                theme_text_color="Primary",
            )
        )

        mapa_layout.add_widget(title_layout)

        # Placeholder do mapa
        mapa_placeholder = MDCard(
            size_hint_y=None,
            height=dp(120),
            md_bg_color=[0.95, 0.95, 0.95, 1],
            radius=[10, 10, 10, 10],
        )

        mapa_icon = MDIcon(
            icon="map",
            theme_icon_color="Custom",
            icon_color=[0.6, 0.6, 0.6, 1],
            icon_size=dp(60),
            halign="center",
            valign="center",
        )
        mapa_placeholder.add_widget(mapa_icon)
        mapa_layout.add_widget(mapa_placeholder)

        # Informações de localização
        if hasattr(MeuApp, "show_selecionado") and MeuApp.show_selecionado:
            show = MeuApp.show_selecionado
            local_info = MDLabel(
                text=f"📍 {show.get('local', 'Local não informado')}",
                font_size=dp(14),
                theme_text_color="Secondary",
                size_hint_y=None,
                height=dp(20),
            )
            mapa_layout.add_widget(local_info)

        # Botão para abrir mapa
        btn_mapa = MDRaisedButton(
            text="Abrir no Mapa",
            md_bg_color=[0.13, 0.45, 0.85, 1],
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1],
            size_hint_y=None,
            height=dp(40),
            radius=[20, 20, 20, 20],
            on_release=lambda x: self.abrir_mapa_externo(),
        )
        mapa_layout.add_widget(btn_mapa)

        mapa_card.add_widget(mapa_layout)
        container.add_widget(mapa_card)

    def mostrar_informacoes(self):
        """Mostra informações adicionais do show"""
        from kivymd.uix.label import MDLabel, MDIcon
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.card import MDCard
        from kivy.metrics import dp

        container = self.ids.conteudo_abas

        # Card de informações importantes
        info_card = MDCard(
            size_hint_y=None,
            height=dp(280),
            elevation=3,
            md_bg_color=[1, 1, 1, 1],
            radius=[15, 15, 15, 15],
            padding=[dp(20), dp(16), dp(20), dp(16)],
        )

        info_layout = MDBoxLayout(orientation="vertical", spacing=dp(16))

        # Título
        title_layout = MDBoxLayout(
            orientation="horizontal", spacing=dp(8), size_hint_y=None, height=dp(24)
        )

        title_layout.add_widget(
            MDIcon(
                icon="information-outline",
                theme_icon_color="Custom",
                icon_color=[0.13, 0.45, 0.85, 1],
                size_hint_x=None,
                width=dp(24),
            )
        )

        title_layout.add_widget(
            MDLabel(
                text="Informações Importantes",
                font_size=dp(18),
                bold=True,
                theme_text_color="Primary",
            )
        )

        info_layout.add_widget(title_layout)

        # Lista de informações
        informacoes = [
            "• Chegue com 30 minutos de antecedência",
            "• Não é permitido entrar com alimentos e bebidas",
            "• Crianças menores de 12 anos pagam meia entrada",
            "• Estacionamento gratuito disponível",
            "• Show sujeito a alterações por condições climáticas",
            "• Recomendamos roupas confortáveis",
            "• Área coberta disponível em caso de chuva",
        ]

        for info in informacoes:
            info_label = MDLabel(
                text=info,
                font_size=dp(14),
                theme_text_color="Secondary",
                size_hint_y=None,
                height=dp(24),
                text_size=(None, None),
            )
            info_layout.add_widget(info_label)

        info_card.add_widget(info_layout)
        container.add_widget(info_card)

    def abrir_mapa_externo(self):
        """Abre o mapa em aplicativo externo"""
        try:
            print("🗺️ Abrindo mapa externo...")
            from kivymd.toast import toast

            toast("Abrindo mapa...")
        except Exception as e:
            print(f"❌ Erro ao abrir mapa: {e}")

    def adicionar_calendario(self):
        """Adiciona o show ao calendário do usuário"""
        try:
            if hasattr(MeuApp, "show_selecionado") and MeuApp.show_selecionado:
                show = MeuApp.show_selecionado

                # Implementar lógica de adicionar ao calendário
                print(f"📅 Adicionando '{show['nome']}' ao calendário...")

                # Mostrar confirmação
                from kivymd.uix.dialog import MDDialog
                from kivymd.uix.button import MDFlatButton

                dialog = MDDialog(
                    title="Evento Adicionado!",
                    text=f"O show '{show['nome']}' foi adicionado ao seu calendário.",
                    buttons=[
                        MDFlatButton(
                            text="OK",
                            theme_text_color="Custom",
                            text_color=[0.13, 0.45, 0.85, 1],
                            on_release=lambda x: dialog.dismiss(),
                        )
                    ],
                )
                dialog.open()

        except Exception as e:
            print(f"❌ Erro ao adicionar ao calendário: {e}")

    def comprar_ingresso(self):
        """Inicia o processo de compra de ingresso"""
        try:
            if hasattr(MeuApp, "show_selecionado") and MeuApp.show_selecionado:
                show = MeuApp.show_selecionado

                if show.get("preco", "Grátis") == "Grátis":
                    # Show gratuito - apenas confirmar presença
                    self.mostrar_confirmacao_gratuito(show)
                else:
                    # Show pago - ir para sistema de ingressos
                    self.iniciar_compra_paga(show)

        except Exception as e:
            print(f"❌ Erro ao comprar ingresso: {e}")

    def mostrar_confirmacao_gratuito(self, show):
        """Mostra confirmação para show gratuito"""
        from kivymd.uix.dialog import MDDialog
        from kivymd.uix.button import MDFlatButton, MDRaisedButton

        dialog = MDDialog(
            title="Show Gratuito",
            text=f"O show '{show['nome']}' é gratuito! Deseja confirmar sua presença?",
            buttons=[
                MDFlatButton(
                    text="Cancelar",
                    theme_text_color="Custom",
                    text_color=[0.6, 0.6, 0.6, 1],
                    on_release=lambda x: dialog.dismiss(),
                ),
                MDRaisedButton(
                    text="Confirmar Presença",
                    md_bg_color=[0.2, 0.7, 0.3, 1],
                    theme_text_color="Custom",
                    text_color=[1, 1, 1, 1],
                    on_release=lambda x: self.confirmar_presenca_gratuita(show, dialog),
                ),
            ],
        )
        dialog.open()

    def confirmar_presenca_gratuita(self, show, dialog):
        """Confirma presença em show gratuito"""
        try:
            dialog.dismiss()

            # Adicionar ao calendário automaticamente
            print(f"✅ Presença confirmada para '{show['nome']}'")

            # Mostrar confirmação final
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.button import MDFlatButton

            confirmacao = MDDialog(
                title="Presença Confirmada!",
                text=f"Sua presença no show '{show['nome']}' foi confirmada e o evento foi adicionado ao seu calendário.",
                buttons=[
                    MDFlatButton(
                        text="OK",
                        theme_text_color="Custom",
                        text_color=[0.13, 0.45, 0.85, 1],
                        on_release=lambda x: confirmacao.dismiss(),
                    )
                ],
            )
            confirmacao.open()

        except Exception as e:
            print(f"❌ Erro ao confirmar presença: {e}")

    def iniciar_compra_paga(self, show):
        """Inicia processo de compra para show pago"""
        try:
            # Criar um ingresso específico para o show
            app = MeuApp.get_running_app()

            # Converter show em formato de ingresso
            ingresso_show = {
                "id": f"show_{show.get('id', 1)}",
                "nome": f"Ingresso - {show['nome']}",
                "descricao": show.get("descricao", "Ingresso para o show"),
                "valor": self.extrair_valor_preco(show.get("preco", "R$ 0,00")),
                "tipo": "show",
                "beneficios": f"• Acesso ao show {show['nome']}\n• {show.get('local', 'Local do evento')}\n• {show.get('horario', 'Horário do evento')}",
                "validade_dias": 1,
                "imagem_path": show.get(
                    "imagem_path", "assets/images/ingresso_show.png"
                ),
            }

            # Armazenar ingresso selecionado
            app.ingresso_selecionado = ingresso_show

            # Navegar para sistema de ingressos
            self.manager.current = "detalhes_ingresso"

        except Exception as e:
            print(f"❌ Erro ao iniciar compra: {e}")

    def extrair_valor_preco(self, preco_texto):
        """Extrai o valor numérico do preço"""
        try:
            import re

            # Extrair números do texto (ex: "R$ 45,00" -> 45.00)
            valores = re.findall(r"[\d,]+", preco_texto)
            if valores:
                valor_str = valores[0].replace(",", ".")
                return float(valor_str)
            return 0.0
        except:
            return 0.0

    def mostrar_mapa(self):
        """Mostra o mapa do local do show"""
        from kivymd.uix.label import MDLabel
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.card import MDCard
        from kivymd.uix.button import MDRaisedButton, MDTextButton
        from kivy.metrics import dp
        from kivymd.uix.fitimage import FitImage

        container = self.ids.conteudo_abas

        # Título da seção
        title_label = MDLabel(
            text="Mapa do Local",
            font_size=dp(16),
            bold=True,
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(30),
        )
        container.add_widget(title_label)

        # Card do mapa
        mapa_card = MDCard(
            size_hint_y=None,
            height=dp(200),
            elevation=2,
            md_bg_color=[1, 1, 1, 1],
            radius=[8, 8, 8, 8],
        )

        # Placeholder do mapa
        mapa_placeholder = MDLabel(
            text="🗺️ MAPA DO PARQUE\n\nPalco Principal\n\nÁrea de Alimentação\n\nEstacionamento",
            font_size=dp(14),
            theme_text_color="Secondary",
            halign="center",
            valign="center",
        )
        mapa_card.add_widget(mapa_placeholder)
        container.add_widget(mapa_card)

        # Botões de ação do mapa
        botoes_layout = MDBoxLayout(
            orientation="horizontal",
            spacing=dp(8),
            size_hint_y=None,
            height=dp(40),
            padding=[0, dp(8), 0, 0],
        )

        btn_como_chegar = MDTextButton(
            text="Como chegar",
            theme_text_color="Custom",
            text_color=[0.13, 0.45, 0.85, 1],
            size_hint_x=0.5,
        )
        botoes_layout.add_widget(btn_como_chegar)

        btn_mapa_completo = MDTextButton(
            text="Ver mapa completo",
            theme_text_color="Custom",
            text_color=[0.13, 0.45, 0.85, 1],
            size_hint_x=0.5,
        )
        botoes_layout.add_widget(btn_mapa_completo)

        container.add_widget(botoes_layout)

    def mostrar_galeria(self):
        """Mostra a galeria de imagens do show"""
        from kivymd.uix.label import MDLabel
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.card import MDCard
        from kivymd.uix.gridlayout import MDGridLayout
        from kivymd.uix.button import MDTextButton
        from kivy.metrics import dp
        from kivymd.uix.fitimage import FitImage

        container = self.ids.conteudo_abas

        # Título da seção
        title_label = MDLabel(
            text="Galeria",
            font_size=dp(16),
            bold=True,
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(30),
        )
        container.add_widget(title_label)

        # Grid de imagens
        grid_layout = MDGridLayout(
            cols=2,
            spacing=dp(8),
            size_hint_y=None,
            height=dp(200),
            adaptive_height=True,
        )

        # Obter imagens baseadas no show atual
        imagens_galeria = self.obter_imagens_show()

        for i, imagem_path in enumerate(imagens_galeria[:4]):  # Máximo 4 imagens
            img_card = MDCard(
                size_hint_y=None,
                height=dp(90),
                elevation=2,
                radius=[8, 8, 8, 8],
                md_bg_color=[1, 1, 1, 1],
                ripple_behavior=True,
                on_release=lambda x, idx=i: self.abrir_imagem_galeria(idx),
            )

            if os.path.exists(imagem_path):
                fit_image = FitImage(
                    source=imagem_path,
                    radius=[8, 8, 8, 8],
                    allow_stretch=True,
                    keep_ratio=True,
                )
                img_card.add_widget(fit_image)
            else:
                # Fallback para placeholder
                placeholder_label = MDLabel(
                    text="🎭", font_size=dp(30), halign="center", valign="center"
                )
                img_card.add_widget(placeholder_label)

            grid_layout.add_widget(img_card)

        container.add_widget(grid_layout)

        # Botão ver tudo
        ver_tudo_btn = MDTextButton(
            text="Ver todas as fotos",
            theme_text_color="Custom",
            text_color=[0.13, 0.45, 0.85, 1],
            size_hint_y=None,
            height=dp(40),
            on_release=self.ver_galeria_completa,
        )
        container.add_widget(ver_tudo_btn)

    def obter_imagens_show(self):
        """Obtém as imagens da galeria baseadas no show atual"""
        try:
            if not hasattr(MeuApp, "show_selecionado") or not MeuApp.show_selecionado:
                return []

            show = MeuApp.show_selecionado
            nome_show = show.get("nome", "").lower()

            # Mapeamento de imagens por show
            imagens_por_show = {
                "circo mágico infinity": [
                    "assets/imagens/imagens_interfaces_park/Shows e Eventos/tela de detalhes de shows eventos/circor/imagem_1.943Z.png",
                    "assets/imagens/imagens_interfaces_park/Shows e Eventos/tela de detalhes de shows eventos/circor/imagem1.613Z.png",
                    "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina de shows e eventos/circo magico infinity.png",
                ],
                "concerto rock infinity": [
                    "assets/imagens/imagens_interfaces_park/Shows e Eventos/tela de detalhes de shows eventos/rok/Generated Image August 27, 2025 - 3_15PM.jpeg",
                    "assets/imagens/imagens_interfaces_park/Shows e Eventos/tela de detalhes de shows eventos/rok/Generated Image August 27, 2025 - 3_16PM.jpeg",
                    "assets/imagens/imagens_interfaces_park/Shows e Eventos/tela de detalhes de shows eventos/rok/Generated Image August 27, 2025 - 3_18PM.jpeg",
                ],
                "show das águas dançantes": [
                    "assets/imagens/imagens_interfaces_park/Shows e Eventos/tela de detalhes de shows eventos/shows_aguas/Generated Image August 27, 2025 - 3_21PM.jpeg",
                    "assets/imagens/imagens_interfaces_park/Shows e Eventos/tela de detalhes de shows eventos/shows_aguas/Generated Image August 27, 2025 - 3_22PM (1).jpeg",
                    "assets/imagens/imagens_interfaces_park/Shows e Eventos/tela de detalhes de shows eventos/shows_aguas/Generated Image August 27, 2025 - 3_22PM.jpeg",
                ],
                "aventura dos pequenos": [
                    "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina de shows e eventos/aventura dos peguenos.png"
                ],
            }

            # Buscar imagens para o show atual
            for nome_key, imagens in imagens_por_show.items():
                if nome_key in nome_show or any(
                    palavra in nome_show for palavra in nome_key.split()
                ):
                    return imagens

            # Fallback para imagens padrão
            return [
                "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina principal/Musical Magico.png",
                "assets/imagens/imagens_interfaces_park/Shows e Eventos/pagina principal/imagem tela principal - Parada Noturna.png",
            ]

        except Exception as e:
            print(f"❌ Erro ao obter imagens do show: {e}")
            return []

    def abrir_imagem_galeria(self, indice):
        """Abre uma imagem específica da galeria em tela cheia"""
        try:
            imagens = self.obter_imagens_show()
            if 0 <= indice < len(imagens):
                imagem_path = imagens[indice]
                if os.path.exists(imagem_path):
                    self.criar_popup_imagem(imagem_path)
                else:
                    print(f"❌ Imagem não encontrada: {imagem_path}")
        except Exception as e:
            print(f"❌ Erro ao abrir imagem da galeria: {e}")

    def ver_galeria_completa(self, *args):
        """Abre a galeria completa do show"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.button import MDFlatButton
            from kivymd.uix.gridlayout import MDGridLayout
            from kivymd.uix.scrollview import MDScrollView
            from kivymd.uix.fitimage import FitImage
            from kivymd.uix.card import MDCard
            from kivy.metrics import dp

            # Criar layout para a galeria completa
            scroll = MDScrollView(size_hint_y=None, height="400dp")

            grid = MDGridLayout(
                cols=2,
                spacing=dp(8),
                size_hint_y=None,
                adaptive_height=True,
                padding=[dp(8), dp(8), dp(8), dp(8)],
            )

            imagens = self.obter_imagens_show()
            for i, imagem_path in enumerate(imagens):
                if os.path.exists(imagem_path):
                    img_card = MDCard(
                        size_hint_y=None,
                        height=dp(120),
                        elevation=2,
                        radius=[8, 8, 8, 8],
                        ripple_behavior=True,
                        on_release=lambda x, idx=i: self.abrir_imagem_galeria(idx),
                    )

                    fit_image = FitImage(
                        source=imagem_path,
                        radius=[8, 8, 8, 8],
                        allow_stretch=True,
                        keep_ratio=True,
                    )
                    img_card.add_widget(fit_image)
                    grid.add_widget(img_card)

            scroll.add_widget(grid)

            # Criar dialog
            dialog = MDDialog(
                title="Galeria Completa",
                type="custom",
                content_cls=scroll,
                buttons=[
                    MDFlatButton(
                        text="FECHAR",
                        theme_text_color="Custom",
                        text_color=[0.13, 0.45, 0.85, 1],
                        on_release=lambda x: dialog.dismiss(),
                    )
                ],
            )
            dialog.open()

        except Exception as e:
            print(f"❌ Erro ao abrir galeria completa: {e}")

    def criar_popup_imagem(self, imagem_path):
        """Cria um popup para mostrar a imagem em tela cheia"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.button import MDFlatButton
            from kivymd.uix.fitimage import FitImage
            from kivymd.uix.boxlayout import MDBoxLayout

            # Criar layout para a imagem
            layout = MDBoxLayout(
                orientation="vertical", size_hint_y=None, height="400dp"
            )

            # Adicionar imagem
            imagem = FitImage(source=imagem_path, size_hint_y=None, height="400dp")
            layout.add_widget(imagem)

            # Criar dialog
            dialog = MDDialog(
                type="custom",
                content_cls=layout,
                buttons=[
                    MDFlatButton(
                        text="FECHAR",
                        theme_text_color="Custom",
                        text_color=[0.13, 0.45, 0.85, 1],
                        on_release=lambda x: dialog.dismiss(),
                    )
                ],
            )
            dialog.open()

        except Exception as e:
            print(f"❌ Erro ao criar popup de imagem: {e}")

    def mostrar_informacoes(self):
        """Mostra informações adicionais do show"""
        from kivymd.uix.label import MDLabel
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.card import MDCard
        from kivy.metrics import dp
        from kivymd.uix.button import MDIconButton

        container = self.ids.conteudo_abas

        # Título da seção
        title_label = MDLabel(
            text="Informações Adicionais",
            font_size=dp(16),
            bold=True,
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(30),
        )
        container.add_widget(title_label)

        # Informações
        infos = [
            {
                "icon": "account-group",
                "titulo": "Classificação Etária",
                "descricao": "16 anos. Menores somente acompanhados dos pais ou responsáveis.",
            },
            {
                "icon": "wheelchair-accessibility",
                "titulo": "Acessibilidade",
                "descricao": "Local com acesso para cadeirantes e pessoas com mobilidade reduzida. Banheiros adaptados disponíveis.",
            },
            {
                "icon": "ticket",
                "titulo": "Ingressos",
                "descricao": "Não é permitido entrar com alimentos e bebidas de fora. Lanchonetes e bares com objetos cortantes.",
            },
        ]

        for info in infos:
            info_card = MDCard(
                size_hint_y=None,
                height=dp(80),
                elevation=0,
                md_bg_color=[1, 1, 1, 1],
                padding=[dp(16), dp(12), dp(16), dp(12)],
            )

            info_layout = MDBoxLayout(orientation="horizontal", spacing=dp(12))

            # Ícone (usando emoji como placeholder)
            icon_text = MDLabel(
                text=(
                    "📋"
                    if info["icon"] == "account-group"
                    else "♿" if info["icon"] == "wheelchair-accessibility" else "🎫"
                ),
                size_hint_x=None,
                width=dp(30),
                font_size=dp(20),
                halign="center",
            )
            info_layout.add_widget(icon_text)

            # Texto
            text_layout = MDBoxLayout(orientation="vertical", spacing=dp(2))

            titulo = MDLabel(
                text=info["titulo"],
                font_size=dp(14),
                bold=True,
                theme_text_color="Primary",
                size_hint_y=None,
                height=dp(18),
            )
            text_layout.add_widget(titulo)

            descricao = MDLabel(
                text=info["descricao"],
                font_size=dp(12),
                theme_text_color="Secondary",
                text_size=(None, None),
                halign="left",
            )
            text_layout.add_widget(descricao)

            info_layout.add_widget(text_layout)
            info_card.add_widget(info_layout)
            container.add_widget(info_card)

    def adicionar_calendario(self):
        """Adiciona o show ao calendário do sistema"""
        try:
            if not hasattr(MeuApp, "show_selecionado") or not MeuApp.show_selecionado:
                print("❌ Nenhum show selecionado")
                return

            show = MeuApp.show_selecionado

            # Criar evento no banco de dados local
            self.salvar_evento_calendario(show)

            # Tentar adicionar ao calendário do sistema (Windows)
            self.adicionar_calendario_sistema(show)

            # Mostrar confirmação
            self.mostrar_confirmacao_calendario(show)

        except Exception as e:
            print(f"❌ Erro ao adicionar ao calendário: {e}")

    def salvar_evento_calendario(self, show):
        """Salva o evento no banco de dados local"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()

            # Criar tabela de eventos do calendário se não existir
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS eventos_calendario (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome_evento TEXT NOT NULL,
                    data_evento TEXT NOT NULL,
                    horario TEXT NOT NULL,
                    local TEXT NOT NULL,
                    descricao TEXT,
                    categoria TEXT,
                    preco TEXT,
                    data_criacao DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """
            )

            # Inserir evento
            cursor.execute(
                """
                INSERT INTO eventos_calendario 
                (nome_evento, data_evento, horario, local, descricao, categoria, preco)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    show.get("nome", ""),
                    (
                        show.get("horario", "").split(",")[0]
                        if "," in show.get("horario", "")
                        else show.get("horario", "")
                    ),
                    show.get("horario", ""),
                    show.get("local", ""),
                    show.get("descricao", ""),
                    show.get("categoria", ""),
                    show.get("preco", ""),
                ),
            )

            conn.commit()
            conn.close()
            print("✅ Evento salvo no banco de dados local")

        except Exception as e:
            print(f"❌ Erro ao salvar evento no banco: {e}")

    def adicionar_calendario_sistema(self, show):
        """Tenta adicionar o evento ao calendário do sistema Windows"""
        try:
            import subprocess
            import tempfile
            import os
            from datetime import datetime, timedelta

            # Criar arquivo .ics (formato padrão de calendário)
            evento_nome = show.get("nome", "Show no Infinity Park")
            evento_local = show.get("local", "Infinity Park")
            evento_descricao = show.get("descricao", "Show no Infinity Park")

            # Data atual + 1 dia (exemplo)
            data_evento = datetime.now() + timedelta(days=1)
            data_inicio = data_evento.strftime("%Y%m%dT%H%M%S")
            data_fim = (data_evento + timedelta(hours=2)).strftime("%Y%m%dT%H%M%S")

            # Conteúdo do arquivo .ics
            ics_content = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//Infinity Park//Show Event//EN
BEGIN:VEVENT
UID:{datetime.now().strftime('%Y%m%d%H%M%S')}@infinitypark.com
DTSTAMP:{datetime.now().strftime('%Y%m%dT%H%M%SZ')}
DTSTART:{data_inicio}
DTEND:{data_fim}
SUMMARY:{evento_nome}
DESCRIPTION:{evento_descricao}
LOCATION:{evento_local}
END:VEVENT
END:VCALENDAR"""

            # Salvar arquivo temporário
            with tempfile.NamedTemporaryFile(
                mode="w", suffix=".ics", delete=False
            ) as f:
                f.write(ics_content)
                temp_file = f.name

            # Tentar abrir com o aplicativo padrão de calendário
            if os.name == "nt":  # Windows
                os.startfile(temp_file)
            else:  # Linux/Mac
                subprocess.run(["xdg-open", temp_file])

            print("✅ Arquivo de calendário criado e aberto")

        except Exception as e:
            print(f"⚠️ Não foi possível abrir o calendário do sistema: {e}")

    def mostrar_confirmacao_calendario(self, show):
        """Mostra confirmação de que o evento foi adicionado"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.boxlayout import MDBoxLayout
            from kivymd.uix.label import MDLabel
            from kivymd.uix.button import MDRaisedButton, MDFlatButton
            from kivymd.uix.card import MDCard
            from kivy.metrics import dp

            # Layout do conteúdo
            content = MDBoxLayout(
                orientation="vertical", spacing=dp(15), size_hint_y=None, height=dp(200)
            )

            # Ícone de sucesso
            from kivymd.uix.label import MDIcon

            icone = MDIcon(
                icon="calendar-check",
                theme_icon_color="Custom",
                icon_color=[0.2, 0.7, 0.3, 1],
                icon_size=dp(48),
                halign="center",
                size_hint_y=None,
                height=dp(60),
            )
            content.add_widget(icone)

            # Mensagem
            mensagem = MDLabel(
                text=f"'{show.get('nome', 'Show')}' foi adicionado ao seu calendário!",
                font_size=dp(16),
                theme_text_color="Primary",
                halign="center",
                text_size=(dp(300), None),
                size_hint_y=None,
                height=dp(60),
            )
            content.add_widget(mensagem)

            # Detalhes
            detalhes = MDLabel(
                text=f"📅 {show.get('horario', '')}\n📍 {show.get('local', '')}",
                font_size=dp(14),
                theme_text_color="Secondary",
                halign="center",
                text_size=(dp(300), None),
                size_hint_y=None,
                height=dp(60),
            )
            content.add_widget(detalhes)

            # Criar dialog
            dialog = MDDialog(
                title="Evento Adicionado!",
                type="custom",
                content_cls=content,
                buttons=[
                    MDFlatButton(
                        text="OK",
                        theme_text_color="Custom",
                        text_color=[0.13, 0.45, 0.85, 1],
                        on_release=lambda x: dialog.dismiss(),
                    )
                ],
            )
            dialog.open()

        except Exception as e:
            # Fallback para toast simples
            try:
                from kivymd.toast import toast

                toast("Show adicionado ao calendário!")
            except:
                print("📅 Show adicionado ao calendário!")

    def comprar_ingresso(self):
        """Inicia o processo de compra de ingresso específico para o show"""
        try:
            if not hasattr(MeuApp, "show_selecionado") or not MeuApp.show_selecionado:
                print("❌ Nenhum show selecionado")
                return

            show = MeuApp.show_selecionado

            # Verificar se o show é pago
            preco = show.get("preco", "Grátis")
            if preco.lower() == "grátis" or preco.lower() == "gratuito":
                self.mostrar_ingresso_gratuito(show)
            else:
                self.mostrar_opcoes_compra(show)

        except Exception as e:
            print(f"❌ Erro ao comprar ingresso: {e}")

    def mostrar_ingresso_gratuito(self, show):
        """Mostra opções para show gratuito"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.boxlayout import MDBoxLayout
            from kivymd.uix.label import MDLabel
            from kivymd.uix.button import MDRaisedButton, MDFlatButton
            from kivy.metrics import dp

            # Layout do conteúdo
            content = MDBoxLayout(
                orientation="vertical", spacing=dp(15), size_hint_y=None, height=dp(180)
            )

            # Ícone
            from kivymd.uix.label import MDIcon

            icone = MDIcon(
                icon="ticket",
                theme_icon_color="Custom",
                icon_color=[0.2, 0.7, 0.3, 1],
                icon_size=dp(48),
                halign="center",
                size_hint_y=None,
                height=dp(60),
            )
            content.add_widget(icone)

            # Mensagem
            mensagem = MDLabel(
                text=f"'{show.get('nome', 'Show')}' é um evento gratuito!",
                font_size=dp(16),
                bold=True,
                theme_text_color="Primary",
                halign="center",
                text_size=(dp(300), None),
                size_hint_y=None,
                height=dp(40),
            )
            content.add_widget(mensagem)

            # Detalhes
            detalhes = MDLabel(
                text="Não é necessário comprar ingresso. Apenas compareça no local na data e horário do evento.",
                font_size=dp(14),
                theme_text_color="Secondary",
                halign="center",
                text_size=(dp(300), None),
                size_hint_y=None,
                height=dp(60),
            )
            content.add_widget(detalhes)

            # Criar dialog
            dialog = MDDialog(
                title="Evento Gratuito",
                type="custom",
                content_cls=content,
                buttons=[
                    MDFlatButton(
                        text="ADICIONAR AO CALENDÁRIO",
                        theme_text_color="Custom",
                        text_color=[0.13, 0.45, 0.85, 1],
                        on_release=lambda x: (
                            dialog.dismiss(),
                            self.adicionar_calendario(),
                        ),
                    ),
                    MDRaisedButton(
                        text="OK",
                        md_bg_color=[0.2, 0.7, 0.3, 1],
                        theme_text_color="Custom",
                        text_color=[1, 1, 1, 1],
                        on_release=lambda x: dialog.dismiss(),
                    ),
                ],
            )
            dialog.open()

        except Exception as e:
            print(f"❌ Erro ao mostrar ingresso gratuito: {e}")

    def mostrar_opcoes_compra(self, show):
        """Mostra opções de compra para show pago"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.boxlayout import MDBoxLayout
            from kivymd.uix.label import MDLabel
            from kivymd.uix.button import MDRaisedButton, MDFlatButton
            from kivymd.uix.card import MDCard
            from kivymd.uix.textfield import MDTextField
            from kivy.metrics import dp

            # Layout do conteúdo
            content = MDBoxLayout(
                orientation="vertical", spacing=dp(15), size_hint_y=None, height=dp(350)
            )

            # Informações do show
            info_card = MDCard(
                size_hint_y=None,
                height=dp(120),
                elevation=2,
                radius=[10, 10, 10, 10],
                md_bg_color=[0.95, 0.95, 0.95, 1],
            )

            info_layout = MDBoxLayout(
                orientation="vertical",
                padding=[dp(15), dp(10), dp(15), dp(10)],
                spacing=dp(5),
            )

            # Nome do show
            nome_label = MDLabel(
                text=show.get("nome", "Show"),
                font_size=dp(16),
                bold=True,
                theme_text_color="Primary",
                size_hint_y=None,
                height=dp(25),
            )
            info_layout.add_widget(nome_label)

            # Data e local
            data_label = MDLabel(
                text=f"📅 {show.get('horario', '')}",
                font_size=dp(14),
                theme_text_color="Secondary",
                size_hint_y=None,
                height=dp(20),
            )
            info_layout.add_widget(data_label)

            local_label = MDLabel(
                text=f"📍 {show.get('local', '')}",
                font_size=dp(14),
                theme_text_color="Secondary",
                size_hint_y=None,
                height=dp(20),
            )
            info_layout.add_widget(local_label)

            # Preço
            preco_label = MDLabel(
                text=f"💰 {show.get('preco', '')}",
                font_size=dp(16),
                bold=True,
                theme_text_color="Custom",
                text_color=[0.2, 0.7, 0.3, 1],
                size_hint_y=None,
                height=dp(25),
            )
            info_layout.add_widget(preco_label)

            info_card.add_widget(info_layout)
            content.add_widget(info_card)

            # Quantidade de ingressos
            quantidade_layout = MDBoxLayout(
                orientation="horizontal",
                spacing=dp(10),
                size_hint_y=None,
                height=dp(50),
            )

            quantidade_label = MDLabel(
                text="Quantidade:",
                font_size=dp(14),
                theme_text_color="Primary",
                size_hint_x=0.4,
            )
            quantidade_layout.add_widget(quantidade_label)

            quantidade_field = MDTextField(
                text="1",
                mode="rectangle",
                size_hint_x=0.6,
                input_filter="int",
                helper_text="Máximo 10 ingressos",
            )
            quantidade_layout.add_widget(quantidade_field)

            content.add_widget(quantidade_layout)

            # Total
            total_label = MDLabel(
                text=f"Total: {show.get('preco', '')}",
                font_size=dp(18),
                bold=True,
                theme_text_color="Custom",
                text_color=[0.2, 0.7, 0.3, 1],
                halign="center",
                size_hint_y=None,
                height=dp(30),
            )
            content.add_widget(total_label)

            # Função para atualizar total
            def atualizar_total(*args):
                try:
                    qtd = (
                        int(quantidade_field.text)
                        if quantidade_field.text.isdigit()
                        else 1
                    )
                    preco_texto = show.get("preco", "R$ 0,00")
                    # Extrair valor numérico do preço
                    import re

                    valores = re.findall(r"[\d,]+", preco_texto)
                    if valores:
                        valor = float(valores[0].replace(",", "."))
                        total = valor * qtd
                        total_label.text = f"Total: R$ {total:.2f}"
                except:
                    total_label.text = f"Total: {show.get('preco', '')}"

            quantidade_field.bind(text=atualizar_total)

            # Criar dialog
            def finalizar_compra(*args):
                dialog.dismiss()
                self.processar_compra_show(show, quantidade_field.text)

            dialog = MDDialog(
                title="Comprar Ingresso",
                type="custom",
                content_cls=content,
                buttons=[
                    MDFlatButton(
                        text="CANCELAR",
                        theme_text_color="Custom",
                        text_color=[0.5, 0.5, 0.5, 1],
                        on_release=lambda x: dialog.dismiss(),
                    ),
                    MDRaisedButton(
                        text="COMPRAR",
                        md_bg_color=[0.13, 0.45, 0.85, 1],
                        theme_text_color="Custom",
                        text_color=[1, 1, 1, 1],
                        on_release=finalizar_compra,
                    ),
                ],
            )
            dialog.open()

        except Exception as e:
            print(f"❌ Erro ao mostrar opções de compra: {e}")

    def processar_compra_show(self, show, quantidade_str):
        """Processa a compra do ingresso do show"""
        try:
            quantidade = int(quantidade_str) if quantidade_str.isdigit() else 1

            # Criar ingresso específico para o show
            ingresso_show = {
                "id": 999,  # ID especial para shows
                "nome": f"Ingresso - {show.get('nome', 'Show')}",
                "descricao": f"Ingresso para o show {show.get('nome', '')} no {show.get('local', '')}",
                "valor": self.extrair_valor_preco(show.get("preco", "R$ 0,00")),
                "tipo": "show",
                "beneficios": f"• Acesso ao show {show.get('nome', '')}\n• Local: {show.get('local', '')}\n• Data: {show.get('horario', '')}\n• Duração: {show.get('duracao', 'N/A')}",
                "validade_dias": 1,
                "imagem_path": show.get("imagem", "assets/images/ingresso_show.png"),
                "show_data": show,  # Dados completos do show
            }

            # Armazenar no app para o sistema de ingressos
            MeuApp.ingresso_selecionado = ingresso_show
            MeuApp.quantidade_selecionada = quantidade

            # Navegar para o sistema de compra de ingressos
            self.manager.current = "detalhes_ingresso"

            print(f"🎫 Processando compra: {quantidade}x {ingresso_show['nome']}")

        except Exception as e:
            print(f"❌ Erro ao processar compra: {e}")

    def extrair_valor_preco(self, preco_texto):
        """Extrai o valor numérico do texto do preço"""
        try:
            import re

            # Procurar por padrões como "R$ 45,00" ou "45,00"
            valores = re.findall(r"[\d,]+", preco_texto)
            if valores:
                return float(valores[0].replace(",", "."))
            return 0.0
        except:
            return 0.0

    def ir_para_principal(self):
        """Navega para a tela principal"""
        self.manager.current = "principal"

    def carregar_detalhes(self):
        """Carrega os detalhes do show selecionado"""
        try:
            if hasattr(MeuApp, "show_selecionado") and MeuApp.show_selecionado:
                show = MeuApp.show_selecionado

                # Atualizar informações na tela
                self.ids.nome_show_header.text = show["nome"]
                self.ids.nome_show.text = show["nome"]
                self.ids.data_show.text = (
                    show["horario"].split(",")[0]
                    if "," in show["horario"]
                    else show["horario"]
                )
                self.ids.horario_show.text = (
                    show["horario"].split(",")[1].strip()
                    if "," in show["horario"]
                    else show["horario"]
                )
                self.ids.local_show.text = show["local"]

                # Carregar imagem se existir
                if "imagem" in show:
                    self.ids.imagem_show.source = show["imagem"]

                # Mostrar aba de detalhes por padrão
                self.mostrar_aba("detalhes")

        except Exception as e:
            print(f"❌ Erro ao carregar detalhes do show: {e}")


class TelaIngressos(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.tipos_ingressos = []

    def on_enter(self, *args):
        """Carrega os ingressos quando entra na tela"""
        # Manter a tela atual para mostrar o resumo, mas permitir navegação para o sistema completo
        pass

    def comprar(self, tipo_ingresso):
        """Redireciona para o sistema completo de compra de ingressos"""
        print(f"Redirecionando para compra de: {tipo_ingresso}")
        self.manager.current = "selecao_ingressos"

    def voltar_principal(self):
        """Volta para a tela principal"""
        self.manager.current = "principal"

    def carregar_tipos_ingressos(self):
        """Carrega os tipos de ingressos do banco de dados"""
        try:
            query = """
                SELECT nome, descricao, valor, tipo, beneficios 
                FROM tipos_ingressos 
                WHERE ativo = 1
                ORDER BY valor ASC
            """
            result = DatabaseManager.execute_query(query, fetch=True)

            if result:
                self.tipos_ingressos = []
                for row in result:
                    self.tipos_ingressos.append(
                        {
                            "nome": row[0],
                            "descricao": row[1],
                            "valor": row[2],
                            "tipo": row[3],
                            "beneficios": row[4],
                        }
                    )

                self.exibir_ingressos()
            else:
                print("❌ Nenhum ingresso encontrado")

        except Exception as e:
            print(f"❌ Erro ao carregar ingressos: {e}")

    def exibir_ingressos(self):
        """Exibe os ingressos na interface"""
        try:
            container = self.ids.ingressos_container
            container.clear_widgets()

            for ingresso in self.tipos_ingressos:
                card = self.criar_card_ingresso(ingresso)
                container.add_widget(card)

            print(f"✅ Exibindo {len(self.tipos_ingressos)} tipos de ingressos")
        except Exception as e:
            print(f"❌ Erro ao exibir ingressos: {e}")

    def criar_card_ingresso(self, ingresso):
        """Cria um card para tipo de ingresso"""
        from kivymd.uix.card import MDCard
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.label import MDLabel
        from kivymd.uix.button import MDRaisedButton

        # Card principal
        card = MDCard(
            size_hint_y=None,
            height="200dp",
            elevation=3,
            radius=[15, 15, 15, 15],
            md_bg_color=[1, 1, 1, 1],
            padding=["15dp", "15dp", "15dp", "15dp"],
        )

        # Layout principal
        main_layout = MDBoxLayout(orientation="vertical", spacing="10dp")

        # Header com nome e preço
        header_layout = MDBoxLayout(
            orientation="horizontal", size_hint_y=None, height="30dp"
        )

        nome_label = MDLabel(
            text=ingresso["nome"],
            font_size="18sp",
            bold=True,
            theme_text_color="Primary",
            size_hint_x=0.7,
        )
        header_layout.add_widget(nome_label)

        preco_label = MDLabel(
            text=f"R$ {ingresso['valor']:.2f}",
            font_size="20sp",
            bold=True,
            theme_text_color="Custom",
            text_color=[0.13, 0.45, 0.85, 1],
            size_hint_x=0.3,
            halign="right",
        )
        header_layout.add_widget(preco_label)

        main_layout.add_widget(header_layout)

        # Descrição
        desc_label = MDLabel(
            text=ingresso["descricao"],
            font_size="14sp",
            theme_text_color="Secondary",
            size_hint_y=None,
            height="40dp",
            text_size=(None, None),
            valign="top",
        )
        main_layout.add_widget(desc_label)

        # Benefícios
        beneficios_label = MDLabel(
            text=f"✓ {ingresso['beneficios']}",
            font_size="13sp",
            theme_text_color="Custom",
            text_color=[0.2, 0.7, 0.2, 1],
            size_hint_y=None,
            height="25dp",
        )
        main_layout.add_widget(beneficios_label)

        # Botão de compra
        btn_comprar = MDRaisedButton(
            text="COMPRAR AGORA",
            md_bg_color=[1, 0.4, 0.2, 1],
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1],
            size_hint_y=None,
            height="40dp",
            font_size="14sp",
            radius=[20, 20, 20, 20],
            elevation=2,
            on_release=lambda x: self.comprar_ingresso(ingresso),
        )
        main_layout.add_widget(btn_comprar)

        card.add_widget(main_layout)
        return card

    def comprar_ingresso(self, ingresso):
        """Inicia o processo de compra do ingresso"""
        # Armazenar ingresso selecionado
        MeuApp.ingresso_selecionado = ingresso
        print(
            f"✅ Ingresso selecionado: {ingresso['nome']} - R$ {ingresso['valor']:.2f}"
        )
        # Aqui você pode navegar para uma tela de pagamento
        # self.manager.current = "pagamento"


class TelaMinhaConta(Screen):
    def ver_favoritos(self):
        """Navega para a tela de atrações favoritas"""
        self.manager.current = "atracoes_favoritas"

    def abrir_configuracoes(self):
        """Navega para a tela de configurações"""
        self.manager.current = "configuracoes"

    def abrir_ajuda_suporte(self):
        """Navega para a tela de ajuda e suporte"""
        self.manager.current = "ajuda_suporte"

    def abrir_ajuda(self):
        """Navega para a tela de ajuda e suporte"""
        self.manager.current = "ajuda_suporte"

    def abrir_politica_privacidade(self):
        """Navega para a tela de política de privacidade"""
        self.manager.current = "politica_privacidade"

    def abrir_termos_uso(self):
        """Navega para a tela de termos de uso"""
        self.manager.current = "termos_uso"

    def abrir_guia_aplicativo(self):
        """Navega para a tela do guia do aplicativo"""
        self.manager.current = "guia_aplicativo"

    def voltar_principal(self):
        """Volta para a tela principal"""
        self.manager.current = "principal"

    def editar_informacoes(self):
        """Navega para a tela de edição de perfil"""
        self.manager.current = "editar_perfil"

    def ver_reservas(self):
        """Mostra as reservas do usuário"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.button import MDFlatButton, MDRaisedButton
            from kivymd.uix.boxlayout import MDBoxLayout
            from kivymd.uix.label import MDLabel
            from kivymd.uix.scrollview import MDScrollView
            from kivymd.uix.card import MDCard
            from kivy.metrics import dp
            import sqlite3
            import datetime

            # Buscar reservas do usuário no banco
            reservas = self.obter_reservas_usuario()

            if not reservas:
                # Mostrar mensagem se não há reservas
                dialog = MDDialog(
                    title="📋 Minhas Reservas",
                    text="Você ainda não possui reservas.\n\n✨ Que tal fazer sua primeira reserva?\n• Hotéis incríveis\n• Restaurantes exclusivos\n• Shows imperdíveis",
                    buttons=[
                        MDFlatButton(
                            text="FECHAR", on_release=lambda x: dialog.dismiss()
                        ),
                        MDRaisedButton(
                            text="FAZER RESERVA",
                            md_bg_color=[0.1, 0.6, 0.2, 1],
                            on_release=lambda x: self.ir_para_hoteis_dialog(dialog),
                        ),
                    ],
                )
                dialog.open()
                return

            # Criar layout para mostrar reservas
            main_layout = MDBoxLayout(
                orientation="vertical", spacing=dp(10), size_hint_y=None, height=dp(400)
            )

            scroll = MDScrollView()
            content_layout = MDBoxLayout(
                orientation="vertical",
                spacing=dp(10),
                size_hint_y=None,
                height=self.minimum_height,
                adaptive_height=True,
                padding=[dp(10), dp(10), dp(10), dp(10)],
            )

            # Adicionar cada reserva
            for reserva in reservas:
                card = self.criar_card_reserva(reserva)
                content_layout.add_widget(card)

            scroll.add_widget(content_layout)
            main_layout.add_widget(scroll)

            dialog = MDDialog(
                title="📋 Minhas Reservas",
                type="custom",
                content_cls=main_layout,
                buttons=[
                    MDFlatButton(text="FECHAR", on_release=lambda x: dialog.dismiss())
                ],
            )
            dialog.open()

        except Exception as e:
            print(f"❌ Erro ao abrir reservas: {e}")

    def obter_reservas_usuario(self):
        """Obtém as reservas do usuário do banco de dados"""
        try:
            # Simular algumas reservas para demonstração
            reservas_exemplo = [
                {
                    "tipo": "Hotel",
                    "nome": "Grand Infinity Resort & Spa",
                    "data": "15/12/2024 - 17/12/2024",
                    "status": "Confirmada",
                    "valor": "R$ 850,00",
                    "codigo": "HTL001",
                },
                {
                    "tipo": "Restaurante",
                    "nome": "Restaurante Panorâmico",
                    "data": "20/12/2024 às 19:30",
                    "status": "Confirmada",
                    "valor": "R$ 120,00",
                    "codigo": "RST002",
                },
            ]
            return reservas_exemplo
        except Exception as e:
            print(f"❌ Erro ao obter reservas: {e}")
            return []

    def criar_card_reserva(self, reserva):
        """Cria um card para uma reserva"""
        from kivymd.uix.card import MDCard
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.label import MDLabel
        from kivy.metrics import dp

        # Cores por tipo
        cores_tipo = {
            "Hotel": [0.1, 0.6, 0.9, 1],
            "Restaurante": [0.8, 0.4, 0.2, 1],
            "Show": [0.6, 0.3, 0.8, 1],
        }

        card = MDCard(
            size_hint_y=None,
            height=dp(100),
            elevation=2,
            radius=[8, 8, 8, 8],
            md_bg_color=[1, 1, 1, 1],
            padding=dp(15),
        )

        layout = MDBoxLayout(orientation="horizontal", spacing=dp(15))

        # Indicador colorido
        indicador = MDCard(
            size_hint_x=None,
            width=dp(4),
            md_bg_color=cores_tipo.get(reserva["tipo"], [0.5, 0.5, 0.5, 1]),
            radius=[2, 2, 2, 2],
        )
        layout.add_widget(indicador)

        # Informações
        info_layout = MDBoxLayout(orientation="vertical", spacing=dp(4))

        # Tipo e nome
        nome_label = MDLabel(
            text=f"{reserva['tipo']}: {reserva['nome']}",
            font_size=dp(14),
            bold=True,
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(20),
        )
        info_layout.add_widget(nome_label)

        # Data
        data_label = MDLabel(
            text=f"📅 {reserva['data']}",
            font_size=dp(12),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(16),
        )
        info_layout.add_widget(data_label)

        # Status e valor
        status_layout = MDBoxLayout(
            orientation="horizontal", size_hint_y=None, height=dp(16)
        )

        status_label = MDLabel(
            text=f"✅ {reserva['status']}",
            font_size=dp(12),
            theme_text_color="Custom",
            text_color=[0.1, 0.7, 0.1, 1],
            size_hint_x=0.6,
        )
        status_layout.add_widget(status_label)

        valor_label = MDLabel(
            text=reserva["valor"],
            font_size=dp(12),
            bold=True,
            theme_text_color="Primary",
            halign="right",
            size_hint_x=0.4,
        )
        status_layout.add_widget(valor_label)

        info_layout.add_widget(status_layout)

        # Código
        codigo_label = MDLabel(
            text=f"Código: {reserva['codigo']}",
            font_size=dp(10),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(12),
        )
        info_layout.add_widget(codigo_label)

        layout.add_widget(info_layout)
        card.add_widget(layout)

        return card

    def ir_para_hoteis_dialog(self, dialog):
        """Fecha dialog e vai para hotéis"""
        dialog.dismiss()
        self.manager.current = "lista_hoteis"

    def ver_ingressos(self):
        """Navega para a tela de meus ingressos"""
        self.manager.current = "meus_ingressos"

    def sobre_app(self):
        """Mostra informações sobre o app"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.button import MDFlatButton

            sobre_texto = """
🎢 INFINITY PARK APP

Versão: 2.4.1
Desenvolvido para oferecer a melhor experiência no parque.

📱 Recursos:
• Mapa interativo
• Compra de ingressos
• Reserva de hotéis
• Informações em tempo real
• Filas virtuais

🏢 Infinity Park
O parque de diversões mais incrível do Brasil!

© 2024 Infinity Park. Todos os direitos reservados.
            """

            dialog = MDDialog(
                title="Sobre o Infinity Park",
                text=sobre_texto,
                buttons=[
                    MDFlatButton(text="FECHAR", on_release=lambda x: dialog.dismiss())
                ],
            )
            dialog.open()
        except Exception as e:
            print(f"❌ Erro ao mostrar sobre: {e}")

    def sair_conta(self):
        """Sair da conta do usuário"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.button import MDFlatButton, MDRaisedButton

            def confirmar_saida(*args):
                MeuApp.usuario_logado = None
                dialog.dismiss()
                self.manager.current = "login"

            dialog = MDDialog(
                title="Sair da Conta",
                text="Tem certeza que deseja sair da sua conta?",
                buttons=[
                    MDFlatButton(
                        text="CANCELAR", on_release=lambda x: dialog.dismiss()
                    ),
                    MDRaisedButton(
                        text="SAIR",
                        md_bg_color=[1, 0.4, 0.2, 1],
                        on_release=confirmar_saida,
                    ),
                ],
            )
            dialog.open()
        except Exception as e:
            print(f"❌ Erro ao sair da conta: {e}")

    def on_enter(self, *args):
        """Carrega informações do usuário quando entra na tela"""
        try:
            if hasattr(MeuApp, "usuario_logado") and MeuApp.usuario_logado:
                # Atualizar nome do usuário
                if hasattr(self.ids, "nome_usuario"):
                    self.ids.nome_usuario.text = MeuApp.usuario_logado.get(
                        "nome", "Usuário"
                    )
                if hasattr(self.ids, "nome_completo"):
                    self.ids.nome_completo.text = MeuApp.usuario_logado.get(
                        "nome", "Não informado"
                    )
                if hasattr(self.ids, "email_usuario"):
                    self.ids.email_usuario.text = MeuApp.usuario_logado.get(
                        "email", "Não informado"
                    )
                if hasattr(self.ids, "telefone_usuario"):
                    self.ids.telefone_usuario.text = MeuApp.usuario_logado.get(
                        "telefone", "Não informado"
                    )
                if hasattr(self.ids, "tempo_membro"):
                    self.ids.tempo_membro.text = "Membro desde 2024"
        except Exception as e:
            print(f"❌ Erro ao carregar informações: {e}")


class TelaConfiguracoes(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        try:
            from translations import translation_manager

            self.translation_manager = translation_manager
        except ImportError:
            print("⚠️ Módulo de traduções não encontrado")
            self.translation_manager = None

    def on_enter(self, *args):
        """Atualiza textos quando entra na tela"""
        if self.translation_manager:
            self.atualizar_textos()

    def atualizar_textos(self):
        """Atualiza todos os textos da interface com as traduções"""
        try:
            if not self.translation_manager:
                return

            # Atualizar idioma atual
            current_lang = self.translation_manager.get_language()
            if current_lang == "pt":
                self.ids.idioma_atual.text = "Português"
            elif current_lang == "en":
                self.ids.idioma_atual.text = "English"
        except Exception as e:
            print(f"⚠️ Erro ao atualizar textos: {e}")

    def voltar(self):
        """Volta para a tela anterior"""
        self.manager.current = "minha_conta"

    def ir_para_alterar_senha(self):
        """Navega para a tela de alteração de senha"""
        self.manager.current = "alterar_senha"

    def ir_para_idioma(self):
        """Navega para a tela de seleção de idioma"""
        self.manager.current = "idioma"

    def salvar_configuracao(self, chave, valor):
        """Salva uma configuração no banco de dados"""
        try:
            if not hasattr(MeuApp, "usuario_logado") or not MeuApp.usuario_logado:
                return
            print(f"✅ Configuração salva: {chave} = {valor}")
        except Exception as e:
            print(f"❌ Erro ao salvar configuração: {e}")

    def abrir_politica_privacidade(self):
        """Abre a política de privacidade"""
        self.manager.current = "politica_privacidade"

    def abrir_termos_uso(self):
        """Abre os termos de uso"""
        self.manager.current = "termos_uso"

    def ir_para_principal(self):
        """Navega para a tela principal"""
        self.manager.current = "principal"

    def ir_para_mapa(self):
        """Navega para o mapa"""
        self.manager.current = "mapa"

    def ir_para_ingressos(self):
        """Navega para ingressos"""
        self.manager.current = "selecao_ingressos"

    def ir_para_minha_conta(self):
        """Navega para minha conta"""
        self.manager.current = "minha_conta"

    def limpar_cache(self):
        """Limpa o cache do aplicativo"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.button import MDFlatButton, MDRaisedButton
            import shutil
            import os

            def confirmar_limpeza(*args):
                try:
                    # Limpar pasta cache se existir
                    if os.path.exists("cache"):
                        shutil.rmtree("cache")
                        os.makedirs("cache")

                    # Limpar pasta temp se existir
                    if os.path.exists("temp"):
                        shutil.rmtree("temp")
                        os.makedirs("temp")

                    dialog.dismiss()

                    # Mostrar confirmação
                    success_dialog = MDDialog(
                        title="Cache Limpo",
                        text="Cache limpo com sucesso! O app pode ficar mais rápido.",
                        buttons=[
                            MDFlatButton(
                                text="OK", on_release=lambda x: success_dialog.dismiss()
                            )
                        ],
                    )
                    success_dialog.open()

                    # Atualizar tamanho do cache na interface
                    if hasattr(self.ids, "tamanho_cache"):
                        self.ids.tamanho_cache.text = "Cache limpo"

                except Exception as e:
                    print(f"❌ Erro ao limpar cache: {e}")
                    dialog.dismiss()

            dialog = MDDialog(
                title="Limpar Cache",
                text="Isso irá remover arquivos temporários e pode liberar espaço. Continuar?",
                buttons=[
                    MDFlatButton(
                        text="CANCELAR", on_release=lambda x: dialog.dismiss()
                    ),
                    MDRaisedButton(
                        text="LIMPAR",
                        md_bg_color=[0.8, 0.4, 0.2, 1],
                        on_release=confirmar_limpeza,
                    ),
                ],
            )
            dialog.open()

        except Exception as e:
            print(f"❌ Erro ao limpar cache: {e}")

    def ver_armazenamento(self):
        """Mostra detalhes do armazenamento usado"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.button import MDFlatButton
            from kivymd.uix.boxlayout import MDBoxLayout
            from kivymd.uix.label import MDLabel
            from kivy.metrics import dp
            import os

            def get_folder_size(folder_path):
                """Calcula o tamanho de uma pasta"""
                total_size = 0
                if os.path.exists(folder_path):
                    for dirpath, dirnames, filenames in os.walk(folder_path):
                        for filename in filenames:
                            filepath = os.path.join(dirpath, filename)
                            try:
                                total_size += os.path.getsize(filepath)
                            except:
                                pass
                return total_size / (1024 * 1024)  # Converter para MB

            # Calcular tamanhos
            cache_size = get_folder_size("cache")
            temp_size = get_folder_size("temp")
            assets_size = get_folder_size("assets")
            db_size = (
                os.path.getsize("infinity.db") / (1024 * 1024)
                if os.path.exists("infinity.db")
                else 0
            )

            # Layout principal
            main_layout = MDBoxLayout(
                orientation="vertical",
                spacing=dp(15),
                size_hint_y=None,
                height=dp(250),
                padding=[dp(10), dp(10), dp(10), dp(10)],
            )

            # Informações de armazenamento
            storage_info = [
                ("📁 Cache", f"{cache_size:.1f} MB"),
                ("📁 Arquivos temporários", f"{temp_size:.1f} MB"),
                ("🖼️ Imagens e recursos", f"{assets_size:.1f} MB"),
                ("🗄️ Banco de dados", f"{db_size:.1f} MB"),
                (
                    "📊 Total aproximado",
                    f"{cache_size + temp_size + assets_size + db_size:.1f} MB",
                ),
            ]

            for item, size in storage_info:
                item_layout = MDBoxLayout(
                    orientation="horizontal", size_hint_y=None, height=dp(30)
                )

                item_label = MDLabel(
                    text=item,
                    font_size=dp(14),
                    theme_text_color="Primary",
                    size_hint_x=0.7,
                )
                item_layout.add_widget(item_label)

                size_label = MDLabel(
                    text=size,
                    font_size=dp(14),
                    theme_text_color="Secondary",
                    halign="right",
                    size_hint_x=0.3,
                )
                item_layout.add_widget(size_label)

                main_layout.add_widget(item_layout)

            dialog = MDDialog(
                title="Armazenamento Usado",
                type="custom",
                content_cls=main_layout,
                buttons=[
                    MDFlatButton(text="FECHAR", on_release=lambda x: dialog.dismiss())
                ],
            )
            dialog.open()

        except Exception as e:
            print(f"❌ Erro ao ver armazenamento: {e}")


class TelaAlterarSenha(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        try:
            from translations import translation_manager

            self.translation_manager = translation_manager
        except ImportError:
            print("⚠️ Módulo de traduções não encontrado")
            self.translation_manager = None
        self.senha_valida = False
        self.confirmacao_valida = False

    def on_enter(self, *args):
        """Atualiza textos e limpa campos quando entra na tela"""
        if self.translation_manager:
            self.atualizar_textos()
        self.limpar_campos()

    def atualizar_textos(self):
        """Atualiza todos os textos da interface com as traduções"""
        try:
            if not self.translation_manager:
                return

            # Header
            self.ids.header_alterar_senha.title = self.translation_manager.get_text(
                "change_password_title"
            )

            # Descrição
            self.ids.desc_alterar_senha.text = self.translation_manager.get_text(
                "change_password_desc"
            )

            # Labels dos campos
            self.ids.label_senha_atual.text = self.translation_manager.get_text(
                "current_password"
            )
            self.ids.campo_senha_atual.hint_text = self.translation_manager.get_text(
                "current_password_hint"
            )

            self.ids.label_nova_senha.text = self.translation_manager.get_text(
                "new_password"
            )
            self.ids.campo_nova_senha.hint_text = self.translation_manager.get_text(
                "new_password_hint"
            )

            self.ids.label_confirmar_senha.text = self.translation_manager.get_text(
                "confirm_password"
            )
            self.ids.campo_confirmar_senha.hint_text = (
                self.translation_manager.get_text("confirm_password_hint")
            )

            # Requisitos
            self.ids.label_requisitos.text = self.translation_manager.get_text(
                "password_requirements"
            )
            self.ids.text_min_chars.text = self.translation_manager.get_text(
                "min_8_chars"
            )
            self.ids.text_uppercase.text = self.translation_manager.get_text(
                "min_1_uppercase"
            )
            self.ids.text_number.text = self.translation_manager.get_text(
                "min_1_number"
            )
            self.ids.text_special.text = self.translation_manager.get_text(
                "min_1_special"
            )

            # Botões
            self.ids.btn_salvar_senha.text = self.translation_manager.get_text(
                "save_new_password"
            )
            self.ids.btn_cancelar_senha.text = self.translation_manager.get_text(
                "cancel"
            )
        except Exception as e:
            print(f"⚠️ Erro ao atualizar textos: {e}")

    def limpar_campos(self):
        """Limpa todos os campos de entrada"""
        self.ids.campo_senha_atual.text = ""
        self.ids.campo_nova_senha.text = ""
        self.ids.campo_confirmar_senha.text = ""
        self.ids.mensagem_senha.text = ""
        self.ids.mensagem_senha.opacity = 0
        self.ids.mensagem_senha.height = 0
        self.ids.btn_salvar_senha.disabled = True
        self.senha_valida = False
        self.confirmacao_valida = False
        self.resetar_requisitos()

    def resetar_requisitos(self):
        """Reseta os ícones dos requisitos"""
        requisitos = ["min_chars", "uppercase", "number", "special"]
        for req in requisitos:
            icon_id = f"icon_{req}"
            try:
                if hasattr(self.ids, icon_id):
                    self.ids[icon_id].icon = "circle-outline"
                    self.ids[icon_id].icon_color = [0.5, 0.5, 0.5, 1]
            except:
                pass

    def toggle_password_visibility(self, field):
        """Alterna visibilidade da senha"""
        if field.password:
            field.password = False
            field.icon_right = "eye"
        else:
            field.password = True
            field.icon_right = "eye-off"

    def validar_senha_atual(self):
        """Valida se a senha atual está correta"""
        senha_atual = self.ids.campo_senha_atual.text

        if not senha_atual:
            return False

        if not hasattr(MeuApp, "usuario_logado") or not MeuApp.usuario_logado:
            self.mostrar_mensagem("Faça login primeiro", "error")
            return False

        # Verificar senha no banco
        senha_hash = hash_senha(senha_atual)
        query = "SELECT id FROM usuarios WHERE id = ? AND senha = ?"
        result = DatabaseManager.execute_query(
            query, (MeuApp.usuario_logado["id"], senha_hash), fetch=True
        )

        if not result:
            self.mostrar_mensagem("Senha atual incorreta", "error")
            return False

        return True

    def validar_nova_senha(self):
        """Valida a nova senha em tempo real"""
        nova_senha = self.ids.campo_nova_senha.text

        # Requisitos
        tem_8_chars = len(nova_senha) >= 8
        tem_maiuscula = any(c.isupper() for c in nova_senha)
        tem_numero = any(c.isdigit() for c in nova_senha)
        tem_especial = any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in nova_senha)

        # Atualizar ícones dos requisitos
        self.atualizar_requisito("min_chars", tem_8_chars)
        self.atualizar_requisito("uppercase", tem_maiuscula)
        self.atualizar_requisito("number", tem_numero)
        self.atualizar_requisito("special", tem_especial)

        # Senha é válida se atende todos os requisitos
        self.senha_valida = (
            tem_8_chars and tem_maiuscula and tem_numero and tem_especial
        )

        # Revalidar confirmação se já foi preenchida
        if self.ids.campo_confirmar_senha.text:
            self.validar_confirmacao_senha()

        self.atualizar_botao_salvar()

    def validar_confirmacao_senha(self):
        """Valida se a confirmação de senha confere"""
        nova_senha = self.ids.campo_nova_senha.text
        confirmacao = self.ids.campo_confirmar_senha.text

        self.confirmacao_valida = nova_senha == confirmacao and len(confirmacao) > 0

        if confirmacao and not self.confirmacao_valida:
            self.mostrar_mensagem("As senhas não coincidem", "error")
        elif self.confirmacao_valida:
            self.ocultar_mensagem()

        self.atualizar_botao_salvar()

    def atualizar_requisito(self, requisito, atendido):
        """Atualiza o ícone de um requisito específico"""
        icon_id = f"icon_{requisito}"
        try:
            if hasattr(self.ids, icon_id):
                if atendido:
                    self.ids[icon_id].icon = "check-circle"
                    self.ids[icon_id].icon_color = [0.2, 0.7, 0.2, 1]  # Verde
                else:
                    self.ids[icon_id].icon = "circle-outline"
                    self.ids[icon_id].icon_color = [0.5, 0.5, 0.5, 1]  # Cinza
        except:
            pass

    def atualizar_botao_salvar(self):
        """Atualiza o estado do botão salvar"""
        self.ids.btn_salvar_senha.disabled = not (
            self.senha_valida and self.confirmacao_valida
        )

    def mostrar_mensagem(self, texto, tipo="error"):
        """Mostra uma mensagem na tela"""
        self.ids.mensagem_senha.text = texto
        self.ids.mensagem_senha.height = "40dp"
        self.ids.mensagem_senha.opacity = 1

        if tipo == "error":
            self.ids.mensagem_senha.theme_text_color = "Error"
        elif tipo == "success":
            self.ids.mensagem_senha.theme_text_color = "Custom"
            self.ids.mensagem_senha.text_color = [0.2, 0.7, 0.2, 1]

    def ocultar_mensagem(self):
        """Oculta a mensagem"""
        self.ids.mensagem_senha.opacity = 0
        self.ids.mensagem_senha.height = 0

    def salvar_nova_senha(self):
        """Salva a nova senha no banco de dados"""
        try:
            # Validar senha atual
            if not self.validar_senha_atual():
                return

            # Validar nova senha
            if not self.senha_valida or not self.confirmacao_valida:
                self.mostrar_mensagem("Preencha todos os campos corretamente", "error")
                return

            nova_senha = self.ids.campo_nova_senha.text
            senha_hash = hash_senha(nova_senha)

            # Atualizar no banco
            update_query = "UPDATE usuarios SET senha = ? WHERE id = ?"
            success = DatabaseManager.execute_query(
                update_query, (senha_hash, MeuApp.usuario_logado["id"])
            )

            if success is not None:
                self.mostrar_mensagem("Senha alterada com sucesso!", "success")
                # Aguardar um pouco e voltar
                from kivy.clock import Clock

                Clock.schedule_once(lambda dt: self.voltar_configuracoes(), 2)
            else:
                self.mostrar_mensagem("Erro ao alterar senha", "error")

        except Exception as e:
            print(f"❌ Erro ao alterar senha: {e}")
            self.mostrar_mensagem("Erro ao alterar senha", "error")

    def voltar_configuracoes(self):
        """Volta para a tela de configurações"""
        self.manager.current = "configuracoes"


class TelaIdioma(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        try:
            from translations import translation_manager

            self.translation_manager = translation_manager
        except ImportError:
            print("⚠️ Módulo de traduções não encontrado")
            self.translation_manager = None
        self.idioma_selecionado = "pt"

    def on_enter(self, *args):
        """Atualiza textos e estado quando entra na tela"""
        if self.translation_manager:
            self.atualizar_textos()
            self.atualizar_selecao_atual()

    def atualizar_textos(self):
        """Atualiza todos os textos da interface com as traduções"""
        try:
            if not self.translation_manager:
                return

            # Header
            self.ids.header_idioma.title = self.translation_manager.get_text(
                "language_title"
            )

            # Descrição
            self.ids.desc_idioma.text = self.translation_manager.get_text(
                "language_desc"
            )

            # Nomes dos idiomas
            self.ids.text_portugues.text = self.translation_manager.get_text(
                "portuguese"
            )
            self.ids.text_english.text = self.translation_manager.get_text("english")

            # Nota
            self.ids.nota_idioma.text = self.translation_manager.get_text(
                "language_note"
            )

            # Botão
            self.ids.btn_salvar_idioma.text = self.translation_manager.get_text("save")
        except Exception as e:
            print(f"⚠️ Erro ao atualizar textos: {e}")

    def atualizar_selecao_atual(self):
        """Atualiza a seleção baseada no idioma atual"""
        if not self.translation_manager:
            return

        current_lang = self.translation_manager.get_language()
        self.idioma_selecionado = current_lang

        # Atualizar radio buttons
        self.ids.radio_pt.active = current_lang == "pt"
        self.ids.radio_en.active = current_lang == "en"

    def selecionar_idioma(self, codigo_idioma):
        """Seleciona um idioma"""
        self.idioma_selecionado = codigo_idioma

        # Atualizar radio buttons
        self.ids.radio_pt.active = codigo_idioma == "pt"
        self.ids.radio_en.active = codigo_idioma == "en"

    def salvar_idioma(self):
        """Salva o idioma selecionado"""
        try:
            if not self.translation_manager:
                return

            # Alterar idioma
            success = self.translation_manager.set_language(self.idioma_selecionado)

            if success:
                # Mostrar mensagem de sucesso
                self.mostrar_mensagem("Idioma alterado com sucesso!")

                # Atualizar textos da tela atual
                self.atualizar_textos()

                # Aguardar um pouco e voltar
                from kivy.clock import Clock

                Clock.schedule_once(lambda dt: self.voltar_configuracoes(), 1.5)
            else:
                self.mostrar_mensagem("Erro ao alterar idioma")

        except Exception as e:
            print(f"❌ Erro ao salvar idioma: {e}")
            self.mostrar_mensagem("Erro ao alterar idioma")

    def mostrar_mensagem(self, texto):
        """Mostra uma mensagem de confirmação"""
        self.ids.mensagem_idioma.text = texto
        self.ids.mensagem_idioma.height = "30dp"
        self.ids.mensagem_idioma.opacity = 1

    def voltar_configuracoes(self):
        """Volta para a tela de configurações"""
        self.manager.current = "configuracoes"


class TelaAjudaSuporte(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def voltar(self):
        """Volta para a tela anterior"""
        self.manager.current = "minha_conta"

    def iniciar_chat_suporte(self):
        """Inicia o chat ao vivo com suporte"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.button import MDFlatButton, MDRaisedButton

            dialog = MDDialog(
                title="💬 Chat ao Vivo",
                text="Conectando você com nosso suporte...\n\n🟢 Agentes disponíveis agora\n⏱️ Tempo médio de resposta: 2 minutos",
                buttons=[
                    MDFlatButton(
                        text="CANCELAR", on_release=lambda x: dialog.dismiss()
                    ),
                    MDRaisedButton(
                        text="INICIAR CHAT",
                        md_bg_color=[0.13, 0.45, 0.85, 1],
                        on_release=lambda x: self.conectar_chat(dialog),
                    ),
                ],
            )
            dialog.open()
        except Exception as e:
            print(f"❌ Erro ao iniciar chat: {e}")

    def conectar_chat(self, dialog):
        """Simula conexão com chat"""
        dialog.dismiss()

        from kivymd.uix.dialog import MDDialog
        from kivymd.uix.button import MDFlatButton

        success_dialog = MDDialog(
            title="✅ Chat Iniciado",
            text="Você foi conectado com nosso agente de suporte!\n\nPor favor, aguarde enquanto preparamos o ambiente de chat...",
            buttons=[
                MDFlatButton(text="OK", on_release=lambda x: success_dialog.dismiss())
            ],
        )
        success_dialog.open()

    def ligar_suporte(self):
        """Abre o discador com o número do suporte"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.button import MDFlatButton, MDRaisedButton

            dialog = MDDialog(
                title="📞 Ligar para Suporte",
                text="Deseja ligar para nosso suporte?\n\n📱 (11) 4000-1234\n🕒 Seg-Dom: 8h às 22h\n\n💰 Tarifas da operadora podem ser aplicadas",
                buttons=[
                    MDFlatButton(
                        text="CANCELAR", on_release=lambda x: dialog.dismiss()
                    ),
                    MDRaisedButton(
                        text="LIGAR AGORA",
                        md_bg_color=[0.2, 0.7, 0.3, 1],
                        on_release=lambda x: self.fazer_ligacao(dialog),
                    ),
                ],
            )
            dialog.open()
        except Exception as e:
            print(f"❌ Erro ao abrir discador: {e}")

    def fazer_ligacao(self, dialog):
        """Faz a ligação"""
        dialog.dismiss()
        try:
            import webbrowser

            webbrowser.open("tel:+551140001234")
        except Exception as e:
            print(f"❌ Erro ao fazer ligação: {e}")

    def enviar_email(self):
        """Abre o cliente de email"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.button import MDFlatButton, MDRaisedButton

            dialog = MDDialog(
                title="📧 Enviar E-mail",
                text="Deseja enviar um e-mail para nosso suporte?\n\n📮 suporte@infinitypark.com\n⏱️ Resposta em até 24h\n\n✅ Inclua detalhes do seu problema para um atendimento mais rápido",
                buttons=[
                    MDFlatButton(
                        text="CANCELAR", on_release=lambda x: dialog.dismiss()
                    ),
                    MDRaisedButton(
                        text="ABRIR EMAIL",
                        md_bg_color=[0.8, 0.4, 0.2, 1],
                        on_release=lambda x: self.abrir_email(dialog),
                    ),
                ],
            )
            dialog.open()
        except Exception as e:
            print(f"❌ Erro ao abrir email: {e}")

    def abrir_email(self, dialog):
        """Abre o cliente de email"""
        dialog.dismiss()
        try:
            import webbrowser

            webbrowser.open(
                "mailto:suporte@infinitypark.com?subject=Suporte Infinity Park&body=Olá,%0D%0A%0D%0ADescreva aqui seu problema ou dúvida:%0D%0A%0D%0A"
            )
        except Exception as e:
            print(f"❌ Erro ao abrir email: {e}")

    def abrir_faq(self, categoria):
        """Abre as perguntas frequentes por categoria"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.button import MDFlatButton
            from kivymd.uix.boxlayout import MDBoxLayout
            from kivymd.uix.label import MDLabel
            from kivymd.uix.scrollview import MDScrollView
            from kivy.metrics import dp

            # Conteúdo das FAQs por categoria
            faq_content = {
                "ingressos": [
                    (
                        "Como comprar ingressos?",
                        "Acesse a seção 'Ingressos' no app. Aceitamos cartão de crédito, débito e PIX.",
                    ),
                    (
                        "Posso cancelar meu ingresso?",
                        "Sim, cancelamentos até 24h antes da visita com reembolso integral.",
                    ),
                    (
                        "O ingresso é válido por quanto tempo?",
                        "Ingressos diários são válidos apenas na data selecionada.",
                    ),
                    (
                        "Crianças pagam ingresso?",
                        "Até 2 anos grátis. De 3 a 12 anos pagam meia entrada.",
                    ),
                ],
                "atracoes": [
                    (
                        "Horário de funcionamento?",
                        "Terça a domingo, 9h às 22h. Segundas fechado para manutenção.",
                    ),
                    (
                        "Há restrições de altura?",
                        "Sim, algumas atrações têm altura mínima por segurança.",
                    ),
                    (
                        "Como funciona o sistema de filas?",
                        "Temos filas virtuais. Use o app para reservar horário.",
                    ),
                    (
                        "Posso sair e voltar?",
                        "Sim, mantenha seu ingresso para reentrada.",
                    ),
                ],
                "hoteis": [
                    (
                        "Como fazer check-in?",
                        "Check-in a partir das 15h pelo app ou na recepção.",
                    ),
                    (
                        "Posso alterar reserva?",
                        "Sim, até 48h antes, sujeito à disponibilidade.",
                    ),
                    ("Tem estacionamento?", "Sim, gratuito para hóspedes."),
                    (
                        "Aceita animais?",
                        "Sim, em quartos específicos com taxa adicional.",
                    ),
                ],
                "acessibilidade": [
                    (
                        "O parque é acessível?",
                        "Sim, todas as áreas principais têm acesso adaptado.",
                    ),
                    ("Há cadeiras de rodas?", "Sim, empréstimo gratuito na entrada."),
                    (
                        "Atrações adaptadas?",
                        "Várias atrações são adaptadas. Consulte o mapa.",
                    ),
                    ("Há intérpretes de libras?", "Sim, com agendamento de 48h."),
                ],
            }

            categoria_nomes = {
                "ingressos": "Ingressos e Pagamentos",
                "atracoes": "Atrações e Horários",
                "hoteis": "Reservas de Hotel",
                "acessibilidade": "Acessibilidade",
            }

            # Layout principal
            main_layout = MDBoxLayout(
                orientation="vertical", spacing=dp(10), size_hint_y=None, height=dp(400)
            )

            # ScrollView para as perguntas
            scroll = MDScrollView()
            content_layout = MDBoxLayout(
                orientation="vertical",
                spacing=dp(15),
                size_hint_y=None,
                adaptive_height=True,
                padding=[dp(10), dp(10), dp(10), dp(10)],
            )

            # Adicionar perguntas e respostas
            if categoria in faq_content:
                for pergunta, resposta in faq_content[categoria]:
                    # Pergunta
                    pergunta_label = MDLabel(
                        text=f"❓ {pergunta}",
                        font_size=dp(14),
                        bold=True,
                        theme_text_color="Primary",
                        size_hint_y=None,
                        height=dp(25),
                        text_size=(dp(300), None),
                    )
                    content_layout.add_widget(pergunta_label)

                    # Resposta
                    resposta_label = MDLabel(
                        text=resposta,
                        font_size=dp(12),
                        theme_text_color="Secondary",
                        size_hint_y=None,
                        height=dp(40),
                        text_size=(dp(300), None),
                    )
                    content_layout.add_widget(resposta_label)

            scroll.add_widget(content_layout)
            main_layout.add_widget(scroll)

            dialog = MDDialog(
                title=categoria_nomes.get(categoria, "FAQ"),
                type="custom",
                content_cls=main_layout,
                buttons=[
                    MDFlatButton(text="FECHAR", on_release=lambda x: dialog.dismiss())
                ],
            )
            dialog.open()

        except Exception as e:
            print(f"❌ Erro ao abrir FAQ: {e}")

    def abrir_mapa_parque(self):
        """Abre o mapa do parque"""
        self.manager.current = "mapa"

    def abrir_guia_visitacao(self):
        """Abre o guia de visitação"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.button import MDFlatButton

            guia_texto = """
🎢 DICAS PARA SUA VISITA

⏰ Melhor horário: Chegue cedo (9h) para evitar filas

🎫 Ingressos: Compre online com desconto

📱 App: Use o mapa interativo e filas virtuais

🍽️ Alimentação: Reserve mesa nos restaurantes

🚗 Estacionamento: Gratuito para visitantes

👨‍👩‍👧‍👦 Família: Área kids com monitores

🌧️ Chuva: Algumas atrações funcionam normalmente

📸 Fotos: Pontos instagramáveis marcados no mapa
            """

            dialog = MDDialog(
                title="Guia de Visitação",
                text=guia_texto,
                buttons=[
                    MDFlatButton(text="ENTENDI", on_release=lambda x: dialog.dismiss())
                ],
            )
            dialog.open()
        except Exception as e:
            print(f"❌ Erro ao abrir guia: {e}")

    def contato_emergencia(self):
        """Contato para emergências"""
        try:
            from kivymd.uix.dialog import MDDialog
            from kivymd.uix.button import MDRaisedButton, MDFlatButton

            def ligar_emergencia(*args):
                dialog.dismiss()
                import webbrowser

                webbrowser.open("tel:190")

            dialog = MDDialog(
                title="🚨 Emergência",
                text="Para emergências médicas ou de segurança:\n\n• Ligue 190 (Polícia)\n• Ligue 192 (SAMU)\n• Procure o posto médico mais próximo\n\nEm caso de emergência no parque, nossa equipe está disponível 24h.",
                buttons=[
                    MDFlatButton(
                        text="CANCELAR", on_release=lambda x: dialog.dismiss()
                    ),
                    MDRaisedButton(
                        text="LIGAR 190",
                        md_bg_color=[1, 0.4, 0.2, 1],
                        on_release=ligar_emergencia,
                    ),
                ],
            )
            dialog.open()
        except Exception as e:
            print(f"❌ Erro ao abrir emergência: {e}")

    # Métodos de navegação do bottom menu
    def ir_para_principal(self):
        self.manager.current = "principal"

    def ir_para_mapa(self):
        self.manager.current = "mapa"

    def ir_para_ingressos(self):
        self.manager.current = "ingressos"

    def ir_para_minha_conta(self):
        self.manager.current = "minha_conta"


class TelaPoliticaPrivacidade(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def voltar(self):
        """Volta para a tela anterior"""
        self.manager.current = "minha_conta"

    # Métodos de navegação do bottom menu
    def ir_para_principal(self):
        self.manager.current = "principal"

    def ir_para_mapa(self):
        self.manager.current = "mapa"

    def ir_para_ingressos(self):
        self.manager.current = "ingressos"

    def ir_para_minha_conta(self):
        self.manager.current = "minha_conta"


class TelaTermosUso(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def voltar(self):
        """Volta para a tela anterior"""
        self.manager.current = "minha_conta"

    # Métodos de navegação do bottom menu
    def ir_para_principal(self):
        self.manager.current = "principal"

    def ir_para_mapa(self):
        self.manager.current = "mapa"

    def ir_para_ingressos(self):
        self.manager.current = "ingressos"

    def ir_para_minha_conta(self):
        self.manager.current = "minha_conta"


class TelaGuiaAplicativo(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def voltar(self):
        """Volta para a tela anterior"""
        self.manager.current = "minha_conta"

    def ir_para_ajuda(self):
        """Navega para a tela de ajuda e suporte"""
        self.manager.current = "ajuda_suporte"

    # Métodos de navegação do bottom menu
    def ir_para_principal(self):
        self.manager.current = "principal"

    def ir_para_mapa(self):
        self.manager.current = "mapa"

    def ir_para_ingressos(self):
        self.manager.current = "ingressos"

    def ir_para_minha_conta(self):
        self.manager.current = "minha_conta"


# ==================== PAINEL ADMINISTRATIVO ====================

class TelaAdminLogin(Screen):
    """Tela de login administrativo"""
    pass

class TelaAdminDashboard(Screen):
    """Dashboard administrativo"""
    
    def on_enter(self):
        """Atualiza métricas ao entrar na tela"""
        app = MDApp.get_running_app()
        app.update_admin_metrics()

class TelaAdminGerenciar(Screen):
    """Tela de gerenciamento de dados"""
    
    def on_enter(self):
        """Carrega dados ao entrar na tela"""
        app = MDApp.get_running_app()
        app.load_admin_data()

class TelaAdminFormulario(Screen):
    """Tela de formulário para adicionar/editar"""
    pass

# Classe principal do app
class MeuApp(MDApp):
    usuario_logado = None

    def build(self):
        # Carrega os arquivos KV se existirem
        kv_files = [
            "kv/login.kv",
            "kv/cadastro.kv",
            "kv/esqueceu_senha.kv",
            "kv/principal.kv",
            "kv/submenu.kv",
            "kv/atracoes_nova.kv",  # Nova interface de atrações
            "kv/detalhes_atracao.kv",
            "kv/atracoes_favoritas.kv",
            "kv/minha_conta.kv",
            "kv/configuracoes.kv",
            "kv/alterar_senha.kv",
            "kv/idioma.kv",
            "kv/ajuda_suporte.kv",  # Nova tela de ajuda e suporte
            "kv/politica_privacidade.kv",  # Tela de política de privacidade
            "kv/termos_uso.kv",  # Tela de termos de uso
            "kv/guia_aplicativo.kv",  # Tela de guia do aplicativo
            "kv/mapa.kv",
            "kv/popup_atracao.kv",
            "kv/restaurantes.kv",
            "kv/detalhes_restaurante.kv",
            "kv/cardapio_restaurante.kv",
            "kv/shows_eventos.kv",
            "kv/detalhes_show.kv",
            "kv/reserva_hotel.kv",  # Nova tela de reserva de hotel
            # Arquivos KV do sistema de ingressos
            "kv/selecao_ingressos.kv",
            "kv/detalhes_ingresso.kv",
            "kv/pagamento_ingresso.kv",
            "kv/confirmacao_compra.kv",
            "kv/meus_ingressos.kv",
            # Arquivos KV do sistema de hotéis
            "kv/lista_hoteis.kv",
            "kv/detalhes_hotel.kv",
            "kv/pagamento_hotel.kv",
            "kv/confirmacao_reserva.kv",
            # Sistema administrativo redesenhado
            "sistema_admin_redesign.kv",
            # Tela de atrações redesenhada
            "kv/atracoes_redesign.kv",
            # Painel administrativo
            "kv/admin_panel.kv",
        ]

        for kv_file in kv_files:
            if os.path.exists(kv_file):
                try:
                    Builder.load_file(kv_file)
                except Exception as e:
                    print(f"Erro ao carregar {kv_file}: {e}")
            else:
                print(f"Arquivo {kv_file} não encontrado")

        inicializar_banco()

        sm = ScreenManager()
        sm.add_widget(TelaLogin(name="login"))
        sm.add_widget(TelaCadastro(name="cadastro"))
        sm.add_widget(TelaEsqueceuSenha(name="esqueceu_senha"))
        sm.add_widget(TelaPrincipal(name="principal"))
        sm.add_widget(TelaSubmenu(name="submenu"))
        sm.add_widget(TelaReservaHotel(name="reserva_hotel_nova"))
        sm.add_widget(TelaAtracoes(name="atracoes"))
        sm.add_widget(TelaDetalhesAtracao(name="detalhes_atracao"))
        sm.add_widget(TelaAtracoesFavoritas(name="atracoes_favoritas"))
        sm.add_widget(TelaMinhaConta(name="minha_conta"))
        sm.add_widget(TelaConfiguracoes(name="configuracoes"))
        sm.add_widget(TelaAlterarSenha(name="alterar_senha"))
        sm.add_widget(TelaIdioma(name="idioma"))
        sm.add_widget(TelaAjudaSuporte(name="ajuda_suporte"))
        sm.add_widget(TelaPoliticaPrivacidade(name="politica_privacidade"))
        sm.add_widget(TelaTermosUso(name="termos_uso"))
        sm.add_widget(TelaGuiaAplicativo(name="guia_aplicativo"))
        sm.add_widget(TelaMapa(name="mapa"))
        sm.add_widget(TelaRestaurantes(name="restaurantes"))
        sm.add_widget(TelaDetalhesRestaurante(name="detalhes_restaurante"))
        sm.add_widget(TelaCardapioRestaurante(name="cardapio_restaurante"))
        sm.add_widget(TelaShowsEventos(name="shows_eventos"))
        sm.add_widget(TelaDetalhesShow(name="detalhes_show"))
        sm.add_widget(TelaIngressos(name="ingressos"))

        # Adicionar telas do sistema de compra de ingressos
        sm.add_widget(SelecaoIngressosScreen(name="selecao_ingressos"))
        sm.add_widget(DetalhesIngressoScreen(name="detalhes_ingresso"))
        sm.add_widget(PagamentoIngressoScreen(name="pagamento_ingresso"))
        sm.add_widget(ConfirmacaoCompraScreen(name="confirmacao_compra"))
        sm.add_widget(MeusIngressosScreen(name="meus_ingressos"))

        # Adicionar telas do sistema de hotéis
        sm.add_widget(ListaHoteisScreen(name="lista_hoteis"))
        sm.add_widget(DetalhesHotelScreen(name="detalhes_hotel"))
        sm.add_widget(ReservaHotelScreen(name="reserva_hotel"))
        sm.add_widget(PagamentoHotelScreen(name="pagamento_hotel"))
        sm.add_widget(ConfirmacaoReservaScreen(name="confirmacao_reserva"))
        
        # Adicionar telas administrativas
        sm.add_widget(TelaAdminLogin(name="admin_login"))
        sm.add_widget(TelaAdminDashboard(name="admin_dashboard"))
        sm.add_widget(TelaAdminGerenciar(name="admin_gerenciar"))
        sm.add_widget(TelaAdminFormulario(name="admin_formulario"))
        
        return sm
    
    # ==================== MÉTODOS ADMINISTRATIVOS ====================
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.admin_module = ""
        self.admin_items = []
        self.admin_item_id = 0
    
    def admin_login(self, username, password):
        """Login administrativo"""
        if not username or not password:
            Snackbar(text="Preencha todos os campos").open()
            return
        
        # Verificar credenciais no banco
        conn = sqlite3.connect("infinity.db")
        cursor = conn.cursor()
        
        # Tentar admin_users primeiro
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        cursor.execute("SELECT * FROM admin_users WHERE username=? AND password_hash=?", (username, password_hash))
        result = cursor.fetchone()
        
        # Se não encontrou, tentar administradores
        if not result:
            cursor.execute("SELECT * FROM administradores WHERE usuario=? AND senha=?", (username, password))
            result = cursor.fetchone()
        
        conn.close()
        
        if result:
            self.root.current = "admin_dashboard"
            self.update_admin_metrics()
            Snackbar(text="Login administrativo realizado!").open()
        else:
            Snackbar(text="Usuário ou senha inválidos").open()
    
    def admin_logout(self):
        """Logout administrativo"""
        self.root.current = "principal"
        Snackbar(text="Logout realizado").open()
    
    def update_admin_metrics(self):
        """Atualiza métricas do dashboard com dados reais do infinity.db"""
        try:
            conn = sqlite3.connect("infinity.db")
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            dashboard = self.root.get_screen("admin_dashboard")
            
            # Verificar se as tabelas existem e contar registros
            try:
                cursor.execute("SELECT COUNT(*) FROM usuarios")
                users_count = cursor.fetchone()[0]
            except:
                users_count = 0
            
            try:
                cursor.execute("SELECT COUNT(*) FROM atracoes")
                atracoes_count = cursor.fetchone()[0]
            except:
                atracoes_count = 0
            
            try:
                cursor.execute("SELECT COUNT(*) FROM shows_eventos")
                eventos_count = cursor.fetchone()[0]
            except:
                eventos_count = 0
            
            try:
                cursor.execute("SELECT COUNT(*) FROM hoteis")
                hoteis_count = cursor.fetchone()[0]
            except:
                hoteis_count = 0
            
            try:
                cursor.execute("SELECT COUNT(*) FROM tipos_ingressos")
                ingressos_count = cursor.fetchone()[0]
            except:
                # Tentar tabela alternativa
                try:
                    cursor.execute("SELECT COUNT(*) FROM ingressos")
                    ingressos_count = cursor.fetchone()[0]
                except:
                    ingressos_count = 0
            
            try:
                cursor.execute("SELECT COUNT(*) FROM locais_parque WHERE tipo='restaurante'")
                restaurantes_count = cursor.fetchone()[0]
            except:
                restaurantes_count = 0
            
            conn.close()
            
            # Atualizar labels no dashboard
            try:
                dashboard.ids.users_count.text = str(users_count)
                dashboard.ids.atracoes_count.text = str(atracoes_count)
                dashboard.ids.eventos_count.text = str(eventos_count)
                dashboard.ids.hoteis_count.text = str(hoteis_count)
                dashboard.ids.ingressos_count.text = str(ingressos_count)
                dashboard.ids.restaurantes_count.text = str(restaurantes_count)
                
                # Timestamp
                now = datetime.now().strftime("%H:%M")
                dashboard.ids.last_sync.text = f"Conectado - Atualizado às {now}"
                
                print(f"✅ Métricas atualizadas: Usuários={users_count}, Atrações={atracoes_count}, Eventos={eventos_count}, Hotéis={hoteis_count}, Ingressos={ingressos_count}, Restaurantes={restaurantes_count}")
                
            except Exception as ui_error:
                print(f"❌ Erro ao atualizar interface: {ui_error}")
            
        except Exception as e:
            print(f"❌ Erro ao conectar com infinity.db: {e}")
            # Tentar mostrar erro na interface
            try:
                dashboard = self.root.get_screen("admin_dashboard")
                dashboard.ids.last_sync.text = "❌ Erro na conexão"
            except:
                pass
    
    def open_admin_module(self, module):
        """Abre módulo administrativo"""
        self.admin_module = module
        gerenciar_screen = self.root.get_screen("admin_gerenciar")
        gerenciar_screen.ids.title_label.text = f"Gerenciar {module.title()}"
        self.root.current = "admin_gerenciar"
        self.load_admin_data()
    
    def load_admin_data(self):
        """Carrega dados do módulo atual"""
        if not self.admin_module:
            return
        
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            gerenciar_screen = self.root.get_screen("admin_gerenciar")
            items_list = gerenciar_screen.ids.items_list
            items_list.clear_widgets()
            
            # Carregar dados baseado no módulo
            if self.admin_module == "usuarios":
                cursor.execute("SELECT id, nome, email, telefone FROM usuarios ORDER BY nome")
            elif self.admin_module == "atracoes":
                cursor.execute("SELECT id, nome, categoria, status, altura_minima FROM atracoes ORDER BY nome")
            elif self.admin_module == "eventos":
                cursor.execute("SELECT id, nome, categoria, horario, local FROM shows_eventos ORDER BY nome")
            elif self.admin_module == "hoteis":
                cursor.execute("SELECT id, nome, categoria, preco_medio, avaliacao FROM hoteis ORDER BY nome")
            elif self.admin_module == "ingressos":
                cursor.execute("SELECT id, nome, tipo, valor, descricao FROM tipos_ingressos ORDER BY nome")
            elif self.admin_module == "restaurantes":
                cursor.execute("SELECT id, nome, tipo, categoria, horario_funcionamento FROM locais_parque WHERE tipo='restaurante' ORDER BY nome")
            else:
                cursor.execute("SELECT 1 WHERE 0")  # Query vazia
            
            items = cursor.fetchall()
            self.admin_items = items
            conn.close()
            
            # Criar lista de itens
            for item in items:
                if self.admin_module == "usuarios":
                    list_item = ThreeLineListItem(
                        text=item[1],  # nome
                        secondary_text=item[2],  # email
                        tertiary_text=f"Tel: {item[3] or 'N/A'}"
                    )
                elif self.admin_module == "atracoes":
                    list_item = ThreeLineListItem(
                        text=item[1],  # nome
                        secondary_text=f"Categoria: {item[2]}",
                        tertiary_text=f"Status: {item[3]} | Alt. mín: {item[4]}m"
                    )
                elif self.admin_module == "eventos":
                    list_item = ThreeLineListItem(
                        text=item[1],  # nome
                        secondary_text=f"{item[2]} - {item[3]}",
                        tertiary_text=f"Local: {item[4]}"
                    )
                elif self.admin_module == "hoteis":
                    list_item = ThreeLineListItem(
                        text=item[1],  # nome
                        secondary_text=f"Categoria: {item[2]}",
                        tertiary_text=f"R$ {item[3]}/dia | ⭐ {item[4]}"
                    )
                elif self.admin_module == "ingressos":
                    list_item = ThreeLineListItem(
                        text=item[1],  # nome
                        secondary_text=f"Tipo: {item[2]} | R$ {item[3]}",
                        tertiary_text=item[4] or "Sem descrição"
                    )
                elif self.admin_module == "restaurantes":
                    list_item = ThreeLineListItem(
                        text=item[1],  # nome
                        secondary_text=f"{item[2]} - {item[3]}",
                        tertiary_text=f"Horário: {item[4] or 'N/A'}"
                    )
                
                # Botões de ação
                list_item.add_widget(
                    MDIconButton(
                        icon="pencil",
                        theme_icon_color="Custom",
                        icon_color=[0.2, 0.6, 1, 1],
                        pos_hint={"center_y": .5},
                        on_release=lambda x, item_id=item[0]: self.admin_edit_item(item_id)
                    )
                )
                
                list_item.add_widget(
                    MDIconButton(
                        icon="delete",
                        theme_icon_color="Custom", 
                        icon_color=[1, 0.2, 0.2, 1],
                        pos_hint={"center_y": .5},
                        on_release=lambda x, item_id=item[0]: self.admin_confirm_delete(item_id)
                    )
                )
                
                items_list.add_widget(list_item)
                
        except Exception as e:
            print(f"❌ Erro ao carregar dados administrativos: {e}")
            Snackbar(text="Erro ao carregar dados").open()
    
    def admin_add_item(self):
        """Adicionar novo item"""
        self.admin_item_id = 0
        self.setup_admin_form()
        self.root.current = "admin_formulario"
    
    def admin_edit_item(self, item_id):
        """Editar item existente"""
        self.admin_item_id = item_id
        self.setup_admin_form()
        self.load_admin_item_data(item_id)
        self.root.current = "admin_formulario"
    
    def setup_admin_form(self):
        """Configura formulário baseado no módulo"""
        formulario_screen = self.root.get_screen("admin_formulario")
        container = formulario_screen.ids.form_container
        container.clear_widgets()
        
        # Título
        title = "Adicionar" if self.admin_item_id == 0 else "Editar"
        formulario_screen.ids.title_label.text = f"{title} {self.admin_module.title()}"
        
        # Campos baseados no módulo
        if self.admin_module == "usuarios":
            container.add_widget(MDTextField(id="nome", hint_text="Nome completo", mode="rectangle"))
            container.add_widget(MDTextField(id="email", hint_text="Email", mode="rectangle"))
            container.add_widget(MDTextField(id="telefone", hint_text="Telefone", mode="rectangle"))
        
        elif self.admin_module == "atracoes":
            container.add_widget(MDTextField(id="nome", hint_text="Nome da atração", mode="rectangle"))
            container.add_widget(MDTextField(id="descricao", hint_text="Descrição", mode="rectangle", multiline=True))
            container.add_widget(MDTextField(id="categoria", hint_text="Categoria", mode="rectangle"))
            container.add_widget(MDTextField(id="altura_minima", hint_text="Altura mínima (m)", mode="rectangle"))
            container.add_widget(MDTextField(id="tempo_espera", hint_text="Tempo de espera (min)", mode="rectangle"))
        
        elif self.admin_module == "eventos":
            container.add_widget(MDTextField(id="nome", hint_text="Nome do evento", mode="rectangle"))
            container.add_widget(MDTextField(id="categoria", hint_text="Categoria", mode="rectangle"))
            container.add_widget(MDTextField(id="horario", hint_text="Horário", mode="rectangle"))
            container.add_widget(MDTextField(id="local", hint_text="Local", mode="rectangle"))
            container.add_widget(MDTextField(id="descricao", hint_text="Descrição", mode="rectangle", multiline=True))
        
        elif self.admin_module == "hoteis":
            container.add_widget(MDTextField(id="nome", hint_text="Nome do hotel", mode="rectangle"))
            container.add_widget(MDTextField(id="categoria", hint_text="Categoria", mode="rectangle"))
            container.add_widget(MDTextField(id="preco_medio", hint_text="Preço médio (R$)", mode="rectangle"))
            container.add_widget(MDTextField(id="descricao", hint_text="Descrição", mode="rectangle", multiline=True))
            container.add_widget(MDTextField(id="avaliacao", hint_text="Avaliação (1-5)", mode="rectangle"))
        
        elif self.admin_module == "ingressos":
            container.add_widget(MDTextField(id="nome", hint_text="Nome do ingresso", mode="rectangle"))
            container.add_widget(MDTextField(id="tipo", hint_text="Tipo", mode="rectangle"))
            container.add_widget(MDTextField(id="valor", hint_text="Valor (R$)", mode="rectangle"))
            container.add_widget(MDTextField(id="descricao", hint_text="Descrição", mode="rectangle", multiline=True))
            container.add_widget(MDTextField(id="beneficios", hint_text="Benefícios", mode="rectangle", multiline=True))
        
        elif self.admin_module == "restaurantes":
            container.add_widget(MDTextField(id="nome", hint_text="Nome do restaurante", mode="rectangle"))
            container.add_widget(MDTextField(id="tipo", hint_text="Tipo", mode="rectangle"))
            container.add_widget(MDTextField(id="categoria", hint_text="Categoria", mode="rectangle"))
            container.add_widget(MDTextField(id="horario_funcionamento", hint_text="Horário", mode="rectangle"))
            container.add_widget(MDTextField(id="telefone", hint_text="Telefone", mode="rectangle"))
            container.add_widget(MDTextField(id="email", hint_text="Email", mode="rectangle"))
            container.add_widget(MDTextField(id="capacidade", hint_text="Capacidade", mode="rectangle"))
            container.add_widget(MDTextField(id="descricao", hint_text="Descrição", mode="rectangle", multiline=True))
    
    def load_admin_item_data(self, item_id):
        """Carrega dados do item para edição"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            table_map = {
                "usuarios": "usuarios",
                "atracoes": "atracoes",
                "eventos": "shows_eventos",
                "hoteis": "hoteis",
                "ingressos": "tipos_ingressos",
                "restaurantes": "locais_parque"
            }
            
            table = table_map.get(self.admin_module)
            if not table:
                return
            
            cursor.execute(f"SELECT * FROM {table} WHERE id=?", (item_id,))
            result = cursor.fetchone()
            conn.close()
            
            if not result:
                return
            
            # Preencher campos (implementação básica)
            formulario_screen = self.root.get_screen("admin_formulario")
            # Aqui você pode implementar o preenchimento dos campos
            
        except Exception as e:
            print(f"❌ Erro ao carregar dados do item: {e}")
    
    def admin_save_item(self):
        """Salva item no banco"""
        try:
            # Coletar dados do formulário
            formulario_screen = self.root.get_screen("admin_formulario")
            form_data = {}
            
            for widget in formulario_screen.ids.form_container.children:
                if hasattr(widget, 'id') and hasattr(widget, 'text'):
                    form_data[widget.id] = widget.text
            
            # Salvar no banco
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            if self.admin_item_id == 0:  # Novo item
                if self.admin_module == "usuarios":
                    cursor.execute(
                        "INSERT INTO usuarios (nome, email, telefone) VALUES (?, ?, ?)",
                        (form_data.get('nome'), form_data.get('email'), form_data.get('telefone'))
                    )
                elif self.admin_module == "atracoes":
                    cursor.execute(
                        "INSERT INTO atracoes (nome, descricao, categoria, altura_minima, tempo_espera, status) VALUES (?, ?, ?, ?, ?, 'ativo')",
                        (form_data.get('nome'), form_data.get('descricao'), form_data.get('categoria'), 
                         form_data.get('altura_minima'), form_data.get('tempo_espera'))
                    )
                # Adicionar outros módulos conforme necessário
            else:  # Editar item
                if self.admin_module == "usuarios":
                    cursor.execute(
                        "UPDATE usuarios SET nome=?, email=?, telefone=? WHERE id=?",
                        (form_data.get('nome'), form_data.get('email'), form_data.get('telefone'), self.admin_item_id)
                    )
                # Adicionar outros módulos conforme necessário
            
            conn.commit()
            conn.close()
            
            Snackbar(text="Item salvo com sucesso!").open()
            self.root.current = "admin_gerenciar"
            self.load_admin_data()
            
        except Exception as e:
            print(f"❌ Erro ao salvar item: {e}")
            Snackbar(text="Erro ao salvar item").open()
    
    def admin_confirm_delete(self, item_id):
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
                    on_release=lambda x: self.admin_delete_item(item_id, dialog)
                )
            ]
        )
        dialog.open()
    
    def admin_delete_item(self, item_id, dialog):
        """Exclui item do banco"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            table_map = {
                "usuarios": "usuarios",
                "atracoes": "atracoes",
                "eventos": "shows_eventos",
                "hoteis": "hoteis",
                "ingressos": "tipos_ingressos",
                "restaurantes": "locais_parque"
            }
            
            table = table_map.get(self.admin_module)
            if table:
                cursor.execute(f"DELETE FROM {table} WHERE id=?", (item_id,))
                conn.commit()
                Snackbar(text="Item excluído com sucesso!").open()
                self.load_admin_data()
            
            conn.close()
            dialog.dismiss()
            
        except Exception as e:
            print(f"❌ Erro ao excluir item: {e}")
            Snackbar(text="Erro ao excluir item").open()
            dialog.dismiss()
    
    def admin_go_back(self):
        """Navegar para trás no painel admin"""
        if self.root.current == "admin_formulario":
            self.root.current = "admin_gerenciar"
        elif self.root.current == "admin_gerenciar":
            self.root.current = "admin_dashboard"
        elif self.root.current == "admin_dashboard":
            self.root.current = "principal"


if __name__ == "__main__":
    MeuApp().run()
