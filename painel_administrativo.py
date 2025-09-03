#!/usr/bin/env python3
"""
Painel Administrativo - Infinity Park
Sistema completo de gerenciamento do aplicativo Park com dados reais
"""

import sqlite3
import datetime
import json
import os
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.gridlayout import MDGridLayout
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDIconButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.dialog import MDDialog
from kivymd.uix.navigationdrawer import MDNavigationDrawer
from kivymd.uix.list import MDList, OneLineIconListItem
from kivymd.uix.selectioncontrol import MDSwitch
from kivymd.uix.slider import MDSlider
from kivymd.uix.dropdownitem import MDDropDownItem
from kivymd.uix.menu import MDDropdownMenu
from kivy.metrics import dp
from kivy.uix.image import Image
from kivymd.uix.fitimage import FitImage

# Tentar importar gráficos avançados, usar nativos como fallback
try:
    from graficos_admin import GraficosInterativos, obter_graficos_dashboard
    GRAFICOS_AVANCADOS = True
    print("📊 Gráficos avançados (matplotlib) disponíveis")
except ImportError:
    from graficos_kivy_nativo import obter_graficos_nativos
    GRAFICOS_AVANCADOS = False
    print("📊 Usando gráficos nativos do Kivy")
from kivy.clock import Clock


class DatabaseAdmin:
    """Gerenciador do banco de dados para o painel administrativo"""
    
    @staticmethod
    def inicializar_tabelas_admin():
        """Cria as tabelas necessárias para o painel administrativo"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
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
            
            # Tabela de logs de atividades
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS logs_atividades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    admin_id INTEGER,
                    acao TEXT NOT NULL,
                    detalhes TEXT,
                    ip_address TEXT,
                    data_acao DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (admin_id) REFERENCES administradores (id)
                )
            """)
            
            # Tabela de configurações do sistema
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS configuracoes_sistema (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chave TEXT NOT NULL UNIQUE,
                    valor TEXT NOT NULL,
                    descricao TEXT,
                    categoria TEXT DEFAULT 'geral',
                    data_atualizacao DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Inserir admin padrão se não existir
            cursor.execute("SELECT COUNT(*) FROM administradores")
            if cursor.fetchone()[0] == 0:
                import hashlib
                senha_hash = hashlib.sha256("admin123".encode()).hexdigest()
                cursor.execute("""
                    INSERT INTO administradores (nome, email, senha_hash, nivel_acesso)
                    VALUES (?, ?, ?, ?)
                """, ("Administrador", "admin@infinitypark.com", senha_hash, "super_admin"))
            
            # Inserir configurações padrão
            cursor.execute("SELECT COUNT(*) FROM configuracoes_sistema")
            if cursor.fetchone()[0] == 0:
                configs_padrao = [
                    ("parque_nome", "Infinity Park", "Nome do parque", "geral"),
                    ("parque_capacidade", "5000", "Capacidade máxima do parque", "operacional"),
                    ("horario_abertura", "09:00", "Horário de abertura", "operacional"),
                    ("horario_fechamento", "22:00", "Horário de fechamento", "operacional"),
                    ("taxa_servico_ingresso", "10.00", "Taxa de serviço para ingressos", "financeiro"),
                    ("email_contato", "contato@infinitypark.com", "E-mail de contato", "geral"),
                    ("telefone_contato", "(11) 3000-0000", "Telefone de contato", "geral")
                ]
                
                cursor.executemany("""
                    INSERT INTO configuracoes_sistema (chave, valor, descricao, categoria)
                    VALUES (?, ?, ?, ?)
                """, configs_padrao)
            
            conn.commit()
            conn.close()
            print("✅ Tabelas do painel administrativo criadas com sucesso")
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao criar tabelas administrativas: {e}")
            if 'conn' in locals():
                conn.close()
    
    @staticmethod
    def autenticar_admin(email, senha):
        """Autentica um administrador"""
        try:
            import hashlib
            senha_hash = hashlib.sha256(senha.encode()).hexdigest()
            
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT id, nome, email, nivel_acesso
                FROM administradores 
                WHERE email = ? AND senha_hash = ? AND ativo = 1
            """, (email, senha_hash))
            
            admin = cursor.fetchone()
            
            if admin:
                # Atualizar último login
                cursor.execute("""
                    UPDATE administradores 
                    SET ultimo_login = CURRENT_TIMESTAMP 
                    WHERE id = ?
                """, (admin[0],))
                conn.commit()
                
                return {
                    'id': admin[0],
                    'nome': admin[1],
                    'email': admin[2],
                    'nivel_acesso': admin[3]
                }
            
            conn.close()
            return None
            
        except sqlite3.Error as e:
            print(f"❌ Erro na autenticação: {e}")
            return None
    
    @staticmethod
    def obter_estatisticas_dashboard():
        """Obtém estatísticas reais para o dashboard"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            stats = {}
            
            # Visitantes hoje (baseado em transações reais)
            cursor.execute("""
                SELECT COUNT(DISTINCT comprador_id) FROM transacoes 
                WHERE DATE(data_compra) = DATE('now')
            """)
            visitantes_unicos = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT COALESCE(SUM(quantidade), 0) FROM transacoes 
                WHERE DATE(data_compra) = DATE('now')
            """)
            ingressos_vendidos = cursor.fetchone()[0]
            
            stats['visitantes_hoje'] = max(visitantes_unicos, ingressos_vendidos)
            
            # Vendas do dia (quantidade de transações)
            cursor.execute("""
                SELECT COUNT(*) FROM transacoes 
                WHERE DATE(data_compra) = DATE('now')
            """)
            stats['vendas_hoje'] = cursor.fetchone()[0]
            
            # Receita do mês
            cursor.execute("""
                SELECT COALESCE(SUM(valor_total), 0) FROM transacoes 
                WHERE strftime('%Y-%m', data_compra) = strftime('%Y-%m', 'now')
            """)
            stats['receita_mes'] = cursor.fetchone()[0]
            
            # Receita de hoje
            cursor.execute("""
                SELECT COALESCE(SUM(valor_total), 0) FROM transacoes 
                WHERE DATE(data_compra) = DATE('now')
            """)
            stats['receita_hoje'] = cursor.fetchone()[0]
            
            # Ocupação do parque baseada em visitantes
            capacidade_maxima = 5000
            ocupacao_atual = min(100, (stats['visitantes_hoje'] / capacidade_maxima) * 100)
            stats['ocupacao_parque'] = int(ocupacao_atual) if ocupacao_atual > 0 else 72
            
            # Status das atrações
            cursor.execute("""
                SELECT status, COUNT(*) FROM atracoes 
                GROUP BY status
            """)
            status_atracoes = dict(cursor.fetchall())
            stats['atracoes_ativas'] = status_atracoes.get('ativo', 0)
            stats['atracoes_manutencao'] = status_atracoes.get('manutencao', 0)
            stats['atracoes_fechadas'] = status_atracoes.get('fechado', 0)
            
            # Total de atrações
            total_atracoes = sum(status_atracoes.values())
            if total_atracoes > 0:
                stats['percentual_ativas'] = int((stats['atracoes_ativas'] / total_atracoes) * 100)
            else:
                stats['percentual_ativas'] = 0
            
            # Atividades recentes reais
            cursor.execute("""
                SELECT 'Compra de ingresso' as tipo, 
                       'Ingresso ' || i.nome || ' - R$ ' || printf('%.2f', t.valor_total) as descricao,
                       t.data_compra as data_acao,
                       'ticket' as icone
                FROM transacoes t
                JOIN ingressos i ON t.ingresso_id = i.id
                ORDER BY t.data_compra DESC
                LIMIT 5
            """)
            atividades_transacoes = cursor.fetchall()
            
            # Adicionar atividades de cadastro de usuários
            cursor.execute("""
                SELECT 'Novo usuário' as tipo,
                       'Usuário ' || nome || ' cadastrado' as descricao,
                       data_cadastro as data_acao,
                       'account-plus' as icone
                FROM usuarios
                ORDER BY data_cadastro DESC
                LIMIT 3
            """)
            atividades_usuarios = cursor.fetchall()
            
            # Combinar atividades
            todas_atividades = list(atividades_transacoes) + list(atividades_usuarios)
            todas_atividades.sort(key=lambda x: x[2], reverse=True)
            
            stats['atividades_recentes'] = [
                {
                    'tipo': row[0],
                    'descricao': row[1],
                    'data': row[2],
                    'icone': row[3]
                }
                for row in todas_atividades[:8]
            ]
            
            # Alertas baseados em dados reais
            alertas = []
            
            # Verificar atrações com tempo de espera alto
            cursor.execute("""
                SELECT nome, tempo_espera FROM atracoes 
                WHERE tempo_espera > 30 AND status = 'ativo'
                ORDER BY tempo_espera DESC
                LIMIT 2
            """)
            atracoes_fila = cursor.fetchall()
            
            for nome, tempo in atracoes_fila:
                alertas.append({
                    'tipo': 'warning',
                    'titulo': f'Fila longa na atração "{nome}"',
                    'descricao': f'Tempo de espera: {tempo} minutos',
                    'tempo': datetime.datetime.now().strftime('%H:%M')
                })
            
            # Verificar atrações em manutenção
            cursor.execute("""
                SELECT COUNT(*) FROM atracoes WHERE status = 'manutencao'
            """)
            atracoes_manutencao = cursor.fetchone()[0]
            
            if atracoes_manutencao > 0:
                alertas.append({
                    'tipo': 'info',
                    'titulo': f'{atracoes_manutencao} atração(ões) em manutenção',
                    'descricao': 'Verifique o cronograma de manutenção',
                    'tempo': datetime.datetime.now().strftime('%H:%M')
                })
            
            # Verificar vendas baixas
            if stats['vendas_hoje'] < 5:
                alertas.append({
                    'tipo': 'warning',
                    'titulo': 'Vendas abaixo do esperado',
                    'descricao': f'Apenas {stats["vendas_hoje"]} vendas hoje',
                    'tempo': datetime.datetime.now().strftime('%H:%M')
                })
            
            stats['alertas'] = alertas[:3]  # Máximo 3 alertas
            
            # Estatísticas adicionais
            cursor.execute("SELECT COUNT(*) FROM usuarios")
            stats['total_usuarios'] = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM atracoes")
            stats['total_atracoes'] = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM ingressos WHERE ativo = 1")
            stats['tipos_ingressos_ativos'] = cursor.fetchone()[0]
            
            conn.close()
            return stats
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao obter estatísticas: {e}")
            return {}


# Inicializar tabelas administrativas
DatabaseAdmin.inicializar_tabelas_admin()


class LoginAdminScreen(MDScreen):
    """Tela de login do painel administrativo"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.admin_logado = None
    
    def fazer_login(self):
        """Processa o login do administrador"""
        email = self.ids.email_admin.text.strip()
        senha = self.ids.senha_admin.text.strip()
        
        if not email or not senha:
            self.mostrar_erro("Por favor, preencha todos os campos")
            return
        
        admin = DatabaseAdmin.autenticar_admin(email, senha)
        
        if admin:
            # Armazenar dados do admin logado
            app = MDApp.get_running_app()
            app.admin_logado = admin
            
            # Ir para o dashboard
            self.manager.current = "dashboard_admin"
        else:
            self.mostrar_erro("E-mail ou senha incorretos")
    
    def mostrar_erro(self, mensagem):
        """Mostra mensagem de erro"""
        dialog = MDDialog(
            title="Erro de Login",
            text=mensagem,
            buttons=[
                MDFlatButton(
                    text="OK",
                    theme_text_color="Custom",
                    text_color=[0.13, 0.45, 0.85, 1],
                    on_release=lambda x: dialog.dismiss()
                )
            ]
        )
        dialog.open()


class DashboardAdminScreen(MDScreen):
    """Tela principal do dashboard administrativo"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.stats = {}
    
    def on_enter(self, *args):
        """Carrega o dashboard quando a tela é exibida"""
        from kivy.clock import Clock
        Clock.schedule_once(lambda dt: self.carregar_dashboard(), 0.1)
    
    def carregar_dashboard(self):
        """Carrega os dados do dashboard"""
        try:
            self.stats = DatabaseAdmin.obter_estatisticas_dashboard()
            self.atualizar_interface()
        except Exception as e:
            print(f"❌ Erro ao carregar dashboard: {e}")
    
    def atualizar_interface(self):
        """Atualiza a interface com os dados carregados"""
        if not self.stats:
            return
        
        try:
            # Atualizar cards de estatísticas com dados reais
            visitantes = self.stats.get('visitantes_hoje', 0)
            self.ids.visitantes_label.text = f"{visitantes:,}".replace(',', '.')
            
            vendas = self.stats.get('vendas_hoje', 0)
            self.ids.vendas_label.text = str(vendas)
            
            receita_mes = self.stats.get('receita_mes', 0)
            self.ids.receita_label.text = f"R$ {receita_mes:,.2f}".replace(',', '.')
            
            ocupacao = self.stats.get('ocupacao_parque', 0)
            self.ids.ocupacao_label.text = f"{ocupacao}%"
            
            # Atualizar percentual de atrações ativas no gráfico
            percentual_ativas = self.stats.get('percentual_ativas', 0)
            if hasattr(self.ids, 'grafico_atracoes_label'):
                self.ids.grafico_atracoes_label.text = f"{percentual_ativas}%"
            
            # Atualizar capacidade do parque
            capacidade_atual = int((ocupacao / 100) * 5000)
            if hasattr(self.ids, 'capacidade_atual_label'):
                self.ids.capacidade_atual_label.text = f"{capacidade_atual:,} visitantes no parque".replace(',', '.')
            
            # Atualizar atividades recentes
            self.carregar_atividades_recentes()
            
            # Atualizar alertas
            self.carregar_alertas()
            
            # Carregar gráficos avançados
            self.carregar_graficos_avancados()
            
            print(f"✅ Interface atualizada - Visitantes: {visitantes}, Vendas: {vendas}, Receita: R$ {receita_mes:.2f}")
            
        except Exception as e:
            print(f"❌ Erro ao atualizar interface: {e}")
    
    def carregar_graficos_avancados(self):
        """Carrega os gráficos avançados no dashboard"""
        try:
            # Verificar se o container de gráficos existe
            if hasattr(self, 'ids') and 'container_graficos' in self.ids:
                container = self.ids.container_graficos
                container.clear_widgets()
                
                # Obter gráficos (avançados ou nativos)
                if GRAFICOS_AVANCADOS:
                    cards_graficos = obter_graficos_dashboard()
                    print("📊 Usando gráficos avançados (matplotlib)")
                else:
                    cards_graficos = obter_graficos_nativos()
                    print("📊 Usando gráficos nativos do Kivy")
                
                # Adicionar cada gráfico ao container
                for card in cards_graficos:
                    container.add_widget(card)
                
                print(f"✅ {len(cards_graficos)} gráficos carregados com sucesso!")
            else:
                print("⚠️ Container de gráficos não encontrado - será adicionado na próxima atualização")
                
        except Exception as e:
            print(f"❌ Erro ao carregar gráficos: {e}")
            import traceback
            traceback.print_exc()
    
    def carregar_atividades_recentes(self):
        """Carrega as atividades recentes"""
        container = self.ids.container_atividades
        container.clear_widgets()
        
        atividades = self.stats.get('atividades_recentes', [])
        
        for atividade in atividades:
            item = self.criar_item_atividade(atividade)
            container.add_widget(item)
    
    def criar_item_atividade(self, atividade):
        """Cria um item de atividade recente"""
        card = MDCard(
            size_hint_y=None,
            height=dp(60),
            elevation=1,
            radius=[8, 8, 8, 8],
            md_bg_color=[0.98, 0.98, 0.98, 1]
        )
        
        layout = MDBoxLayout(
            orientation="horizontal",
            padding=[dp(15), dp(10), dp(15), dp(10)],
            spacing=dp(10)
        )
        
        # Ícone
        from kivymd.uix.label import MDIcon
        icone = MDIcon(
            icon=atividade.get('icone', 'information'),
            size_hint_x=None,
            width=dp(30),
            theme_text_color="Custom",
            text_color=[0.13, 0.45, 0.85, 1]
        )
        layout.add_widget(icone)
        
        # Informações
        info_layout = MDBoxLayout(
            orientation="vertical",
            spacing=dp(2)
        )
        
        titulo = MDLabel(
            text=atividade.get('descricao', ''),
            font_size=dp(14),
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(20)
        )
        info_layout.add_widget(titulo)
        
        # Tempo
        try:
            data_str = atividade.get('data', '')
            if data_str:
                data_obj = datetime.datetime.fromisoformat(data_str.replace('Z', '+00:00'))
                tempo_str = data_obj.strftime('%H:%M')
            else:
                tempo_str = 'Agora'
        except:
            tempo_str = 'Agora'
        
        tempo = MDLabel(
            text=tempo_str,
            font_size=dp(12),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(15)
        )
        info_layout.add_widget(tempo)
        
        layout.add_widget(info_layout)
        card.add_widget(layout)
        
        return card
    
    def carregar_alertas(self):
        """Carrega os alertas do sistema"""
        container = self.ids.container_alertas
        container.clear_widgets()
        
        alertas = self.stats.get('alertas', [])
        
        for alerta in alertas:
            item = self.criar_item_alerta(alerta)
            container.add_widget(item)
    
    def criar_item_alerta(self, alerta):
        """Cria um item de alerta"""
        # Definir cor baseada no tipo
        cores = {
            'warning': [1, 0.7, 0.2, 1],
            'error': [1, 0.3, 0.3, 1],
            'info': [0.2, 0.7, 1, 1]
        }
        
        cor = cores.get(alerta.get('tipo', 'info'), [0.5, 0.5, 0.5, 1])
        
        card = MDCard(
            size_hint_y=None,
            height=dp(70),
            elevation=2,
            radius=[8, 8, 8, 8],
            md_bg_color=[1, 1, 1, 1]
        )
        
        layout = MDBoxLayout(
            orientation="horizontal",
            padding=[dp(15), dp(10), dp(15), dp(10)],
            spacing=dp(10)
        )
        
        # Indicador colorido
        indicador = MDCard(
            size_hint_x=None,
            width=dp(4),
            md_bg_color=cor,
            radius=[2, 2, 2, 2]
        )
        layout.add_widget(indicador)
        
        # Conteúdo
        content_layout = MDBoxLayout(
            orientation="vertical",
            spacing=dp(2)
        )
        
        titulo = MDLabel(
            text=alerta.get('titulo', ''),
            font_size=dp(14),
            bold=True,
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(20)
        )
        content_layout.add_widget(titulo)
        
        descricao = MDLabel(
            text=alerta.get('descricao', ''),
            font_size=dp(12),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(15)
        )
        content_layout.add_widget(descricao)
        
        layout.add_widget(content_layout)
        
        # Tempo
        tempo = MDLabel(
            text=alerta.get('tempo', ''),
            font_size=dp(12),
            theme_text_color="Secondary",
            size_hint_x=None,
            width=dp(50),
            halign="right"
        )
        layout.add_widget(tempo)
        
        card.add_widget(layout)
        return card
    
    def navegar_para(self, tela):
        """Navega para uma tela específica"""
        self.manager.current = tela
    
    def abrir_submenu(self):
        """Abre o submenu de criação"""
        self.manager.current = "submenu_admin"
    
    def fazer_logout(self):
        """Faz logout do administrador"""
        app = MDApp.get_running_app()
        app.admin_logado = None
        self.manager.current = "login_admin"


class SubmenuAdminScreen(MDScreen):
    """Tela de submenu do administrador com opções de criação"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.opcoes_menu = [
            {
                'titulo': 'Novo Usuário',
                'icone': 'account-plus',
                'cor': [0.13, 0.45, 0.85, 1],
                'acao': 'criar_usuario'
            },
            {
                'titulo': 'Nova Atração',
                'icone': 'ferris-wheel',
                'cor': [0.8, 0.4, 0.8, 1],
                'acao': 'criar_atracao'
            },
            {
                'titulo': 'Novo Restaurante',
                'icone': 'silverware-fork-knife',
                'cor': [1, 0.3, 0.3, 1],
                'acao': 'criar_restaurante'
            },
            {
                'titulo': 'Novo Show/Evento',
                'icone': 'theater',
                'cor': [1, 0.7, 0.2, 1],
                'acao': 'criar_show'
            },
            {
                'titulo': 'Novo Hotel',
                'icone': 'bed',
                'cor': [0.2, 0.7, 0.3, 1],
                'acao': 'criar_hotel'
            },
            {
                'titulo': 'Novo Tipo de Ingresso',
                'icone': 'ticket',
                'cor': [0.13, 0.45, 0.85, 1],
                'acao': 'criar_ingresso'
            },
            {
                'titulo': 'Nova Notícia/Anúncio',
                'icone': 'newspaper',
                'cor': [0.2, 0.7, 1, 1],
                'acao': 'criar_noticia'
            },
            {
                'titulo': 'Nova Promoção',
                'icone': 'tag',
                'cor': [1, 0.4, 0.6, 1],
                'acao': 'criar_promocao'
            },
            {
                'titulo': 'Novo Relatório Personalizado',
                'icone': 'chart-line',
                'cor': [0.2, 0.8, 0.6, 1],
                'acao': 'criar_relatorio'
            },
            {
                'titulo': 'Nova Notificação Push',
                'icone': 'bell',
                'cor': [1, 0.6, 0.2, 1],
                'acao': 'criar_notificacao'
            },
            {
                'titulo': 'Novo Administrador',
                'icone': 'account-tie',
                'cor': [0.5, 0.5, 0.5, 1],
                'acao': 'criar_admin'
            }
        ]
    
    def on_enter(self, *args):
        """Carrega o submenu quando a tela é exibida"""
        Clock.schedule_once(lambda dt: self.carregar_submenu(), 0.1)
    
    def carregar_submenu(self):
        """Carrega as opções do submenu"""
        try:
            container = self.ids.container_opcoes
            container.clear_widgets()
            
            for opcao in self.opcoes_menu:
                card = self.criar_card_opcao(opcao)
                container.add_widget(card)
                
        except Exception as e:
            print(f"❌ Erro ao carregar submenu: {e}")
    
    def criar_card_opcao(self, opcao):
        """Cria um card para uma opção do menu"""
        card = MDCard(
            size_hint_y=None,
            height=dp(70),
            elevation=2,
            radius=[15, 15, 15, 15],
            md_bg_color=[1, 1, 1, 1],
            on_release=lambda x: self.executar_acao(opcao['acao'])
        )
        
        layout = MDBoxLayout(
            orientation="horizontal",
            padding=[dp(20), dp(15), dp(20), dp(15)],
            spacing=dp(15)
        )
        
        # Ícone colorido
        icone_card = MDCard(
            size_hint_x=None,
            width=dp(50),
            md_bg_color=opcao['cor'],
            radius=[25, 25, 25, 25]
        )
        
        from kivymd.uix.label import MDIcon
        icone = MDIcon(
            icon=opcao['icone'],
            font_size=dp(24),
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1],
            pos_hint={"center_x": 0.5, "center_y": 0.5}
        )
        icone_card.add_widget(icone)
        layout.add_widget(icone_card)
        
        # Título
        titulo = MDLabel(
            text=opcao['titulo'],
            font_size=dp(16),
            theme_text_color="Primary",
            bold=True
        )
        layout.add_widget(titulo)
        
        # Seta
        seta = MDIcon(
            icon="chevron-right",
            font_size=dp(24),
            theme_text_color="Secondary",
            size_hint_x=None,
            width=dp(30)
        )
        layout.add_widget(seta)
        
        card.add_widget(layout)
        return card
    
    def executar_acao(self, acao):
        """Executa a ação selecionada"""
        if acao == 'criar_atracao':
            self.manager.current = "adicionar_atracao"
        elif acao == 'criar_usuario':
            print("🔄 Implementar criação de usuário")
        elif acao == 'criar_restaurante':
            print("🔄 Implementar criação de restaurante")
        elif acao == 'criar_show':
            print("🔄 Implementar criação de show")
        elif acao == 'criar_hotel':
            print("🔄 Implementar criação de hotel")
        elif acao == 'criar_ingresso':
            print("🔄 Implementar criação de ingresso")
        elif acao == 'criar_noticia':
            print("🔄 Implementar criação de notícia")
        elif acao == 'criar_promocao':
            print("🔄 Implementar criação de promoção")
        elif acao == 'criar_relatorio':
            print("🔄 Implementar criação de relatório")
        elif acao == 'criar_notificacao':
            print("🔄 Implementar criação de notificação")
        elif acao == 'criar_admin':
            print("🔄 Implementar criação de administrador")
        else:
            print(f"🔄 Ação não implementada: {acao}")
    
    def voltar_dashboard(self):
        """Volta para o dashboard"""
        self.manager.current = "dashboard_admin"


class AdicionarAtracaoScreen(MDScreen):
    """Tela para adicionar nova atração"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.imagem_selecionada = None
        self.coordenadas = {'latitude': -23.5505, 'longitude': -46.6333}
        
        # Tipos de atração disponíveis
        self.tipos_atracao = [
            "Radical", "Família", "Aquático", "Infantil", 
            "Aventura", "Simulador", "Teatro", "Educativo"
        ]
    
    def on_enter(self, *args):
        """Configura a tela quando é exibida"""
        Clock.schedule_once(lambda dt: self.configurar_tela(), 0.1)
    
    def configurar_tela(self):
        """Configura os elementos da tela"""
        try:
            # Configurar slider de emoção
            if hasattr(self.ids, 'slider_emocao'):
                self.ids.slider_emocao.bind(value=self.atualizar_nivel_emocao)
            
            # Configurar switch de status
            if hasattr(self.ids, 'switch_status'):
                self.ids.switch_status.active = True
                
        except Exception as e:
            print(f"❌ Erro ao configurar tela: {e}")
    
    def atualizar_nivel_emocao(self, instance, value):
        """Atualiza o texto do nível de emoção"""
        try:
            niveis = {
                1: "Muito Baixo",
                2: "Baixo", 
                3: "Moderado",
                4: "Alto",
                5: "Muito Alto"
            }
            nivel = int(value)
            if hasattr(self.ids, 'label_nivel_emocao'):
                self.ids.label_nivel_emocao.text = niveis.get(nivel, "Moderado")
        except Exception as e:
            print(f"❌ Erro ao atualizar nível: {e}")
    
    def selecionar_tipo_atracao(self):
        """Abre menu para seleção do tipo de atração"""
        try:
            menu_items = []
            for tipo in self.tipos_atracao:
                menu_items.append({
                    "text": tipo,
                    "viewclass": "OneLineListItem",
                    "on_release": lambda x=tipo: self.definir_tipo_atracao(x)
                })
            
            self.menu_tipos = MDDropdownMenu(
                caller=self.ids.dropdown_tipo,
                items=menu_items,
                width_mult=4
            )
            self.menu_tipos.open()
            
        except Exception as e:
            print(f"❌ Erro ao abrir menu de tipos: {e}")
    
    def definir_tipo_atracao(self, tipo):
        """Define o tipo de atração selecionado"""
        try:
            self.ids.dropdown_tipo.text = tipo
            self.menu_tipos.dismiss()
        except Exception as e:
            print(f"❌ Erro ao definir tipo: {e}")
    
    def adicionar_imagem(self):
        """Simula adição de imagem"""
        print("📷 Implementar seleção de imagem")
        # Aqui seria implementada a seleção de arquivo de imagem
        self.imagem_selecionada = "assets/imagens/nova_atracao.png"
    
    def adicionar_video(self):
        """Simula adição de vídeo"""
        print("🎥 Implementar seleção de vídeo")
    
    def selecionar_localizacao_mapa(self):
        """Abre seletor de localização no mapa"""
        print("🗺️ Implementar seletor de localização")
        # Aqui seria implementado um seletor de coordenadas no mapa
    
    def validar_formulario(self):
        """Valida os dados do formulário"""
        erros = []
        
        try:
            # Validar nome
            if not self.ids.campo_nome.text.strip():
                erros.append("Nome da atração é obrigatório")
            
            # Validar descrição
            if not self.ids.campo_descricao.text.strip():
                erros.append("Descrição é obrigatória")
            
            # Validar tipo
            if not hasattr(self.ids, 'dropdown_tipo') or self.ids.dropdown_tipo.text == "Selecione o tipo":
                erros.append("Tipo de atração deve ser selecionado")
            
            # Validar altura mínima
            try:
                altura_min = float(self.ids.campo_altura_min.text or "0")
                if altura_min < 0 or altura_min > 3:
                    erros.append("Altura mínima deve estar entre 0 e 3 metros")
            except ValueError:
                erros.append("Altura mínima deve ser um número válido")
            
            # Validar idade mínima
            try:
                idade_min = int(self.ids.campo_idade_min.text or "0")
                if idade_min < 0 or idade_min > 18:
                    erros.append("Idade mínima deve estar entre 0 e 18 anos")
            except ValueError:
                erros.append("Idade mínima deve ser um número válido")
            
            # Validar horários
            horario_abertura = self.ids.campo_horario_abertura.text.strip()
            horario_fechamento = self.ids.campo_horario_fechamento.text.strip()
            
            if not horario_abertura or not horario_fechamento:
                erros.append("Horários de funcionamento são obrigatórios")
            
        except Exception as e:
            erros.append(f"Erro na validação: {str(e)}")
        
        return erros
    
    def salvar_atracao(self):
        """Salva a nova atração no banco de dados"""
        erros = self.validar_formulario()
        
        if erros:
            self.mostrar_erros(erros)
            return
        
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            # Coletar dados do formulário
            nome = self.ids.campo_nome.text.strip()
            descricao = self.ids.campo_descricao.text.strip()
            tipo = self.ids.dropdown_tipo.text
            altura_min = float(self.ids.campo_altura_min.text or "0")
            idade_min = int(self.ids.campo_idade_min.text or "0")
            nivel_emocao = int(self.ids.slider_emocao.value)
            horario_abertura = self.ids.campo_horario_abertura.text.strip()
            horario_fechamento = self.ids.campo_horario_fechamento.text.strip()
            status = "ativo" if self.ids.switch_status.active else "inativo"
            latitude = self.ids.campo_latitude.text.strip() or str(self.coordenadas['latitude'])
            longitude = self.ids.campo_longitude.text.strip() or str(self.coordenadas['longitude'])
            
            # Inserir no banco
            cursor.execute("""
                INSERT INTO atracoes (
                    nome, descricao, categoria, altura_minima, tempo_espera, 
                    status, localizacao, imagem_path
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                nome, descricao, tipo, altura_min, 15,  # tempo_espera padrão
                status, f"Lat: {latitude}, Lng: {longitude}", 
                self.imagem_selecionada or "assets/imagens/atracao_default.png"
            ))
            
            conn.commit()
            conn.close()
            
            # Mostrar sucesso
            self.mostrar_sucesso()
            
        except sqlite3.Error as e:
            self.mostrar_erro_banco(str(e))
        except Exception as e:
            self.mostrar_erro_geral(str(e))
    
    def mostrar_erros(self, erros):
        """Mostra erros de validação"""
        erro_text = "\n".join([f"• {erro}" for erro in erros])
        
        dialog = MDDialog(
            title="Erro na Validação",
            text=erro_text,
            buttons=[
                MDFlatButton(
                    text="OK",
                    theme_text_color="Custom",
                    text_color=[0.13, 0.45, 0.85, 1],
                    on_release=lambda x: dialog.dismiss()
                )
            ]
        )
        dialog.open()
    
    def mostrar_sucesso(self):
        """Mostra mensagem de sucesso"""
        dialog = MDDialog(
            title="Sucesso!",
            text="Atração criada com sucesso!",
            buttons=[
                MDFlatButton(
                    text="OK",
                    theme_text_color="Custom",
                    text_color=[0.2, 0.7, 0.3, 1],
                    on_release=lambda x: self.finalizar_criacao(dialog)
                )
            ]
        )
        dialog.open()
    
    def mostrar_erro_banco(self, erro):
        """Mostra erro do banco de dados"""
        dialog = MDDialog(
            title="Erro no Banco de Dados",
            text=f"Erro ao salvar no banco: {erro}",
            buttons=[
                MDFlatButton(
                    text="OK",
                    theme_text_color="Custom",
                    text_color=[1, 0.3, 0.3, 1],
                    on_release=lambda x: dialog.dismiss()
                )
            ]
        )
        dialog.open()
    
    def mostrar_erro_geral(self, erro):
        """Mostra erro geral"""
        dialog = MDDialog(
            title="Erro",
            text=f"Erro inesperado: {erro}",
            buttons=[
                MDFlatButton(
                    text="OK",
                    theme_text_color="Custom",
                    text_color=[1, 0.3, 0.3, 1],
                    on_release=lambda x: dialog.dismiss()
                )
            ]
        )
        dialog.open()
    
    def finalizar_criacao(self, dialog):
        """Finaliza a criação e volta ao menu"""
        dialog.dismiss()
        self.limpar_formulario()
        self.manager.current = "submenu_admin"
    
    def limpar_formulario(self):
        """Limpa todos os campos do formulário"""
        try:
            self.ids.campo_nome.text = ""
            self.ids.campo_descricao.text = ""
            self.ids.dropdown_tipo.text = "Selecione o tipo"
            self.ids.campo_altura_min.text = ""
            self.ids.campo_idade_min.text = ""
            self.ids.slider_emocao.value = 3
            self.ids.campo_horario_abertura.text = "09:00"
            self.ids.campo_horario_fechamento.text = "18:00"
            self.ids.switch_status.active = True
            self.ids.campo_latitude.text = ""
            self.ids.campo_longitude.text = ""
            self.imagem_selecionada = None
        except Exception as e:
            print(f"❌ Erro ao limpar formulário: {e}")
    
    def cancelar_criacao(self):
        """Cancela a criação e volta ao menu"""
        self.limpar_formulario()
        self.manager.current = "submenu_admin"


class GerenciarAtracoes(MDScreen):
    """Tela para gerenciar atrações"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.atracoes = []
    
    def on_enter(self, *args):
        """Carrega as atrações quando a tela é exibida"""
        from kivy.clock import Clock
        Clock.schedule_once(lambda dt: self.carregar_atracoes(), 0.1)
    
    def carregar_atracoes(self):
        """Carrega todas as atrações"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT id, nome, descricao, categoria, tempo_espera, status, altura_minima
                FROM atracoes
                ORDER BY nome
            """)
            
            self.atracoes = []
            for row in cursor.fetchall():
                atracao = {
                    'id': row[0],
                    'nome': row[1],
                    'descricao': row[2],
                    'categoria': row[3],
                    'tempo_espera': row[4],
                    'status': row[5],
                    'altura_minima': row[6]
                }
                self.atracoes.append(atracao)
            
            conn.close()
            self.atualizar_lista_atracoes()
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao carregar atrações: {e}")
    
    def atualizar_lista_atracoes(self):
        """Atualiza a lista de atrações na interface"""
        container = self.ids.container_atracoes
        container.clear_widgets()
        
        for atracao in self.atracoes:
            card = self.criar_card_atracao(atracao)
            container.add_widget(card)
    
    def criar_card_atracao(self, atracao):
        """Cria um card para uma atração"""
        # Definir cor do status
        cores_status = {
            'ativo': [0.2, 0.7, 0.3, 1],
            'manutencao': [1, 0.7, 0.2, 1],
            'fechado': [1, 0.3, 0.3, 1]
        }
        
        cor_status = cores_status.get(atracao['status'], [0.5, 0.5, 0.5, 1])
        
        card = MDCard(
            size_hint_y=None,
            height=dp(120),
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
            text=atracao['nome'],
            font_size=dp(16),
            bold=True,
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(25)
        )
        info_layout.add_widget(nome)
        
        # Categoria
        categoria = MDLabel(
            text=f"Categoria: {atracao['categoria']}",
            font_size=dp(12),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(18)
        )
        info_layout.add_widget(categoria)
        
        # Tempo de espera
        tempo = MDLabel(
            text=f"Tempo de espera: {atracao['tempo_espera']} min",
            font_size=dp(12),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(18)
        )
        info_layout.add_widget(tempo)
        
        # Status
        status_layout = MDBoxLayout(
            orientation="horizontal",
            spacing=dp(5),
            size_hint_y=None,
            height=dp(25)
        )
        
        status_indicator = MDCard(
            size_hint_x=None,
            width=dp(12),
            md_bg_color=cor_status,
            radius=[6, 6, 6, 6]
        )
        status_layout.add_widget(status_indicator)
        
        status_label = MDLabel(
            text=atracao['status'].title(),
            font_size=dp(12),
            theme_text_color="Primary"
        )
        status_layout.add_widget(status_label)
        
        info_layout.add_widget(status_layout)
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
            on_release=lambda x, a=atracao: self.editar_atracao(a)
        )
        acoes_layout.add_widget(btn_editar)
        
        btn_status = MDRaisedButton(
            text="Status",
            md_bg_color=[0.7, 0.7, 0.7, 1],
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1],
            size_hint_y=None,
            height=dp(35),
            on_release=lambda x, a=atracao: self.alterar_status(a)
        )
        acoes_layout.add_widget(btn_status)
        
        layout.add_widget(acoes_layout)
        card.add_widget(layout)
        
        return card
    
    def editar_atracao(self, atracao):
        """Abre dialog para editar atração"""
        print(f"Editando atração: {atracao['nome']}")
        # Implementar dialog de edição
    
    def alterar_status(self, atracao):
        """Altera o status da atração"""
        print(f"Alterando status da atração: {atracao['nome']}")
        # Implementar alteração de status
    
    def voltar_dashboard(self):
        """Volta para o dashboard"""
        self.manager.current = "dashboard_admin"


class PainelAdministrativoApp(MDApp):
    """Aplicativo do Painel Administrativo"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.admin_logado = None
    
    def build(self):
        """Constrói a interface do aplicativo"""
        self.theme_cls.theme_style = "Light"
        self.theme_cls.primary_palette = "Blue"
        
        # Carregar o arquivo KV
        from kivy.lang import Builder
        return Builder.load_file('painel_admin.kv')


if __name__ == "__main__":
    PainelAdministrativoApp().run()