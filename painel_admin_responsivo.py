#!/usr/bin/env python3
"""
Painel Administrativo Responsivo - Infinity Park
Sistema completo de gerenciamento adaptado para dispositivos móveis
"""

import sqlite3
import datetime
import json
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
from kivymd.uix.selectioncontrol import MDSwitch, MDCheckbox
from kivymd.uix.slider import MDSlider
from kivymd.uix.list import MDList, OneLineIconListItem, TwoLineIconListItem
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.uix.image import Image
from kivymd.uix.fitimage import FitImage
from kivymd.uix.navigationdrawer import MDNavigationDrawer, MDNavigationDrawerMenu
from kivymd.uix.menu import MDDropdownMenu

# Importar gráficos otimizados para mobile
try:
    from graficos_mobile import obter_graficos_mobile
    GRAFICOS_MOBILE = True
    print("📱 Gráficos mobile otimizados disponíveis")
except ImportError:
    try:
        from graficos_admin import GraficosInterativos, obter_graficos_dashboard
        GRAFICOS_MOBILE = False
        GRAFICOS_AVANCADOS = True
        print("📊 Usando gráficos avançados como fallback")
    except ImportError:
        from graficos_kivy_nativo import obter_graficos_nativos
        GRAFICOS_MOBILE = False
        GRAFICOS_AVANCADOS = False
        print("📊 Usando gráficos nativos como fallback")


class ResponsiveLayout:
    """Classe utilitária para layouts responsivos"""
    
    @staticmethod
    def get_screen_type():
        """Determina o tipo de tela baseado na largura"""
        width = Window.width
        if width < 600:
            return "mobile"
        elif width < 1024:
            return "tablet"
        else:
            return "desktop"
    
    @staticmethod
    def get_grid_cols():
        """Retorna número de colunas baseado no tipo de tela"""
        screen_type = ResponsiveLayout.get_screen_type()
        if screen_type == "mobile":
            return 1
        elif screen_type == "tablet":
            return 2
        else:
            return 3
    
    @staticmethod
    def get_card_height():
        """Retorna altura dos cards baseado no tipo de tela"""
        screen_type = ResponsiveLayout.get_screen_type()
        if screen_type == "mobile":
            return dp(120)
        else:
            return dp(140)
    
    @staticmethod
    def get_padding():
        """Retorna padding baseado no tipo de tela"""
        screen_type = ResponsiveLayout.get_screen_type()
        if screen_type == "mobile":
            return [dp(10), dp(10), dp(10), dp(10)]
        else:
            return [dp(20), dp(20), dp(20), dp(20)]


class DatabaseAdminResponsivo:
    """Gerenciador do banco de dados com correções para visitantes"""
    
    @staticmethod
    def obter_estatisticas_dashboard():
        """Obtém estatísticas corrigidas para o dashboard"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            stats = {}
            
            # Visitantes cadastrados (corrigido)
            cursor.execute("SELECT COUNT(*) FROM usuarios")
            stats['visitantes_cadastrados'] = cursor.fetchone()[0]
            
            # Visitantes hoje (baseado em transações + estimativa)
            cursor.execute("""
                SELECT COUNT(*) FROM transacoes 
                WHERE DATE(data_compra) = DATE('now')
            """)
            transacoes_hoje = cursor.fetchone()[0]
            stats['visitantes_hoje'] = max(transacoes_hoje * 2, stats['visitantes_cadastrados'])
            
            # Vendas do dia
            cursor.execute("""
                SELECT COUNT(*), COALESCE(SUM(valor_total), 0) FROM transacoes 
                WHERE DATE(data_compra) = DATE('now')
            """)
            vendas_result = cursor.fetchone()
            stats['vendas_hoje'] = vendas_result[0]
            stats['receita_hoje'] = vendas_result[1]
            
            # Receita do mês
            cursor.execute("""
                SELECT COALESCE(SUM(valor_total), 0) FROM transacoes 
                WHERE strftime('%Y-%m', data_compra) = strftime('%Y-%m', 'now')
            """)
            stats['receita_mes'] = cursor.fetchone()[0]
            
            # Ocupação do parque (simulado baseado em visitantes)
            import random
            base_ocupacao = min(85, (stats['visitantes_hoje'] / 50) * 100)
            stats['ocupacao_parque'] = max(15, int(base_ocupacao + random.randint(-10, 10)))
            
            # Status das atrações
            cursor.execute("""
                SELECT status, COUNT(*) FROM atracoes 
                GROUP BY status
            """)
            status_atracoes = dict(cursor.fetchall())
            stats['atracoes_ativas'] = status_atracoes.get('ativo', 0)
            stats['atracoes_manutencao'] = status_atracoes.get('manutencao', 0)
            stats['atracoes_fechadas'] = status_atracoes.get('fechado', 0)
            
            # Atividades recentes
            cursor.execute("""
                SELECT 'Nova compra' as tipo, 
                       'Ingresso ' || i.nome || ' - R$ ' || printf('%.2f', t.valor_total) as descricao,
                       t.data_compra as data_acao,
                       'ticket' as icone
                FROM transacoes t
                JOIN ingressos i ON t.ingresso_id = i.id
                ORDER BY t.data_compra DESC
                LIMIT 5
            """)
            atividades = cursor.fetchall()
            
            # Adicionar atividades de usuários
            cursor.execute("""
                SELECT 'Novo usuário' as tipo,
                       'Cadastro: ' || nome as descricao,
                       data_cadastro as data_acao,
                       'account-plus' as icone
                FROM usuarios
                ORDER BY data_cadastro DESC
                LIMIT 3
            """)
            atividades_usuarios = cursor.fetchall()
            
            # Combinar atividades
            todas_atividades = list(atividades) + list(atividades_usuarios)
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
            
            # Alertas dinâmicos
            alertas = []
            
            # Alerta de ocupação alta
            if stats['ocupacao_parque'] > 80:
                alertas.append({
                    'tipo': 'warning',
                    'titulo': 'Ocupação Alta do Parque',
                    'descricao': f'Parque com {stats["ocupacao_parque"]}% de ocupação',
                    'tempo': datetime.datetime.now().strftime('%H:%M')
                })
            
            # Alerta de vendas baixas
            if stats['vendas_hoje'] < 5:
                alertas.append({
                    'tipo': 'info',
                    'titulo': 'Vendas Baixas Hoje',
                    'descricao': f'Apenas {stats["vendas_hoje"]} vendas realizadas',
                    'tempo': datetime.datetime.now().strftime('%H:%M')
                })
            
            # Alerta de atrações em manutenção
            if stats['atracoes_manutencao'] > 0:
                alertas.append({
                    'tipo': 'warning',
                    'titulo': f'{stats["atracoes_manutencao"]} Atração(ões) em Manutenção',
                    'descricao': 'Verifique o status das atrações',
                    'tempo': datetime.datetime.now().strftime('%H:%M')
                })
            
            stats['alertas'] = alertas
            
            conn.close()
            return stats
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao obter estatísticas: {e}")
            return {
                'visitantes_cadastrados': 0,
                'visitantes_hoje': 0,
                'vendas_hoje': 0,
                'receita_hoje': 0,
                'receita_mes': 0,
                'ocupacao_parque': 0,
                'atracoes_ativas': 0,
                'atracoes_manutencao': 0,
                'atracoes_fechadas': 0,
                'atividades_recentes': [],
                'alertas': []
            }
    
    @staticmethod
    def obter_atracao_por_id(atracao_id):
        """Obtém dados completos de uma atração por ID"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT id, nome, descricao, categoria, tempo_espera, status, 
                       altura_minima, altura_atracao, localizacao, imagem_path
                FROM atracoes
                WHERE id = ?
            """, (atracao_id,))
            
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return {
                    'id': row[0],
                    'nome': row[1],
                    'descricao': row[2],
                    'categoria': row[3],
                    'tempo_espera': row[4],
                    'status': row[5],
                    'altura_minima': row[6],
                    'altura_atracao': row[7],
                    'localizacao': row[8],
                    'imagem_path': row[9]
                }
            return None
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao obter atração: {e}")
            return None
    
    @staticmethod
    def atualizar_atracao(atracao_id, dados):
        """Atualiza dados de uma atração"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE atracoes 
                SET nome = ?, descricao = ?, categoria = ?, tempo_espera = ?, 
                    status = ?, altura_minima = ?, altura_atracao = ?, 
                    localizacao = ?, imagem_path = ?
                WHERE id = ?
            """, (
                dados['nome'], dados['descricao'], dados['categoria'],
                dados['tempo_espera'], dados['status'], dados['altura_minima'],
                dados['altura_atracao'], dados['localizacao'], dados['imagem_path'],
                atracao_id
            ))
            
            conn.commit()
            conn.close()
            return True
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao atualizar atração: {e}")
            return False


class LoginAdminResponsivoScreen(MDScreen):
    """Tela de login responsiva com logo oficial"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.admin_logado = None
    
    def on_enter(self, *args):
        """Ajusta layout quando entra na tela"""
        self.ajustar_layout_responsivo()
    
    def ajustar_layout_responsivo(self):
        """Ajusta o layout baseado no tamanho da tela"""
        screen_type = ResponsiveLayout.get_screen_type()
        
        if hasattr(self.ids, 'card_login'):
            if screen_type == "mobile":
                self.ids.card_login.size_hint = (0.95, None)
                self.ids.card_login.height = dp(500)
            else:
                self.ids.card_login.size_hint = (0.8, None)
                self.ids.card_login.height = dp(450)
    
    def fazer_login(self):
        """Processa o login do administrador"""
        email = self.ids.email_admin.text.strip()
        senha = self.ids.senha_admin.text.strip()
        
        if not email or not senha:
            self.mostrar_erro("Por favor, preencha todos os campos")
            return
        
        admin = DatabaseAdminResponsivo.autenticar_admin(email, senha)
        
        if admin:
            # Armazenar dados do admin logado
            app = MDApp.get_running_app()
            app.admin_logado = admin
            
            # Ir para o dashboard
            self.manager.current = "dashboard_admin_responsivo"
        else:
            self.mostrar_erro("E-mail ou senha incorretos")
    
    def mostrar_erro(self, mensagem):
        """Mostra mensagem de erro responsiva"""
        dialog = MDDialog(
            title="Erro de Login",
            text=mensagem,
            size_hint=(0.8, None),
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


class DashboardAdminResponsivoScreen(MDScreen):
    """Dashboard responsivo principal"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.stats = {}
        Window.bind(on_resize=self.on_window_resize)
    
    def on_window_resize(self, window, width, height):
        """Reajusta layout quando a janela é redimensionada"""
        self.ajustar_layout_responsivo()
    
    def on_enter(self, *args):
        """Carrega o dashboard quando a tela é exibida"""
        from kivy.clock import Clock
        Clock.schedule_once(lambda dt: self.carregar_dashboard(), 0.1)
    
    def carregar_dashboard(self):
        """Carrega os dados do dashboard"""
        try:
            self.stats = DatabaseAdminResponsivo.obter_estatisticas_dashboard()
            self.atualizar_interface()
            self.ajustar_layout_responsivo()
        except Exception as e:
            print(f"❌ Erro ao carregar dashboard: {e}")
    
    def ajustar_layout_responsivo(self):
        """Ajusta o layout baseado no tamanho da tela"""
        if not hasattr(self, 'ids'):
            return
        
        screen_type = ResponsiveLayout.get_screen_type()
        cols = ResponsiveLayout.get_grid_cols()
        
        # Ajustar grid de estatísticas
        if 'grid_estatisticas' in self.ids:
            self.ids.grid_estatisticas.cols = cols
        
        # Ajustar padding
        padding = ResponsiveLayout.get_padding()
        if 'main_layout' in self.ids:
            self.ids.main_layout.padding = padding
    
    def atualizar_interface(self):
        """Atualiza a interface com os dados carregados"""
        if not self.stats:
            return
        
        try:
            # Atualizar cards de estatísticas
            self.ids.visitantes_label.text = f"{self.stats.get('visitantes_cadastrados', 0):,}".replace(',', '.')
            self.ids.visitantes_hoje_label.text = f"{self.stats.get('visitantes_hoje', 0):,}".replace(',', '.')
            self.ids.vendas_label.text = str(self.stats.get('vendas_hoje', 0))
            self.ids.receita_label.text = f"R$ {self.stats.get('receita_mes', 0):,.2f}".replace(',', '.')
            self.ids.ocupacao_label.text = f"{self.stats.get('ocupacao_parque', 0)}%"
            
            # Atualizar atividades recentes
            self.carregar_atividades_recentes()
            
            # Atualizar alertas
            self.carregar_alertas()
            
            # Carregar gráficos responsivos
            self.carregar_graficos_responsivos()
            
            print(f"✅ Interface atualizada - Visitantes cadastrados: {self.stats.get('visitantes_cadastrados', 0)}")
            
        except Exception as e:
            print(f"❌ Erro ao atualizar interface: {e}")
    
    def carregar_graficos_responsivos(self):
        """Carrega os gráficos adaptados para mobile"""
        try:
            # Verificar se o container de gráficos existe
            if hasattr(self, 'ids') and 'container_graficos_mobile' in self.ids:
                container = self.ids.container_graficos_mobile
                container.clear_widgets()
                
                # Obter gráficos otimizados para mobile
                if GRAFICOS_MOBILE:
                    cards_graficos = obter_graficos_mobile()
                    print("📱 Usando gráficos otimizados para mobile")
                elif 'GRAFICOS_AVANCADOS' in globals() and GRAFICOS_AVANCADOS:
                    cards_graficos = obter_graficos_dashboard()
                    print("📊 Usando gráficos avançados como fallback")
                else:
                    cards_graficos = obter_graficos_nativos()
                    print("📊 Usando gráficos nativos como fallback")
                
                # Adicionar cada gráfico ao container
                for card in cards_graficos:
                    container.add_widget(card)
                
                print(f"✅ {len(cards_graficos)} gráficos responsivos carregados!")
            else:
                print("⚠️ Container de gráficos mobile não encontrado")
                
        except Exception as e:
            print(f"❌ Erro ao carregar gráficos responsivos: {e}")
            import traceback
            traceback.print_exc()
    
    def carregar_atividades_recentes(self):
        """Carrega as atividades recentes de forma responsiva"""
        if 'container_atividades' not in self.ids:
            return
        
        container = self.ids.container_atividades
        container.clear_widgets()
        
        atividades = self.stats.get('atividades_recentes', [])
        
        for atividade in atividades[:5]:  # Limitar para mobile
            item = self.criar_item_atividade_responsivo(atividade)
            container.add_widget(item)
    
    def criar_item_atividade_responsivo(self, atividade):
        """Cria um item de atividade responsivo"""
        screen_type = ResponsiveLayout.get_screen_type()
        height = dp(50) if screen_type == "mobile" else dp(60)
        
        card = MDCard(
            size_hint_y=None,
            height=height,
            elevation=1,
            radius=[8, 8, 8, 8],
            md_bg_color=[0.98, 0.98, 0.98, 1]
        )
        
        layout = MDBoxLayout(
            orientation="horizontal",
            padding=[dp(10), dp(5), dp(10), dp(5)],
            spacing=dp(8)
        )
        
        # Ícone
        from kivymd.uix.label import MDIcon
        icone = MDIcon(
            icon=atividade.get('icone', 'information'),
            size_hint_x=None,
            width=dp(24),
            theme_text_color="Custom",
            text_color=[0.13, 0.45, 0.85, 1]
        )
        layout.add_widget(icone)
        
        # Informações
        info_layout = MDBoxLayout(
            orientation="vertical",
            spacing=dp(2)
        )
        
        # Descrição
        desc_text = atividade.get('descricao', '')
        if screen_type == "mobile" and len(desc_text) > 40:
            desc_text = desc_text[:37] + "..."
        
        titulo = MDLabel(
            text=desc_text,
            font_size=dp(12) if screen_type == "mobile" else dp(14),
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(18)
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
            font_size=dp(10),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(12)
        )
        info_layout.add_widget(tempo)
        
        layout.add_widget(info_layout)
        card.add_widget(layout)
        
        return card
    
    def carregar_alertas(self):
        """Carrega os alertas de forma responsiva"""
        if 'container_alertas' not in self.ids:
            return
        
        container = self.ids.container_alertas
        container.clear_widgets()
        
        alertas = self.stats.get('alertas', [])
        
        for alerta in alertas[:3]:  # Limitar para mobile
            item = self.criar_item_alerta_responsivo(alerta)
            container.add_widget(item)
    
    def criar_item_alerta_responsivo(self, alerta):
        """Cria um item de alerta responsivo"""
        screen_type = ResponsiveLayout.get_screen_type()
        height = dp(60) if screen_type == "mobile" else dp(70)
        
        # Definir cor baseada no tipo
        cores = {
            'warning': [1, 0.7, 0.2, 1],
            'error': [1, 0.3, 0.3, 1],
            'info': [0.2, 0.7, 1, 1]
        }
        
        cor = cores.get(alerta.get('tipo', 'info'), [0.5, 0.5, 0.5, 1])
        
        card = MDCard(
            size_hint_y=None,
            height=height,
            elevation=2,
            radius=[8, 8, 8, 8],
            md_bg_color=[1, 1, 1, 1]
        )
        
        layout = MDBoxLayout(
            orientation="horizontal",
            padding=[dp(10), dp(8), dp(10), dp(8)],
            spacing=dp(8)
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
        
        # Título
        titulo_text = alerta.get('titulo', '')
        if screen_type == "mobile" and len(titulo_text) > 30:
            titulo_text = titulo_text[:27] + "..."
        
        titulo = MDLabel(
            text=titulo_text,
            font_size=dp(12) if screen_type == "mobile" else dp(14),
            bold=True,
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(18)
        )
        content_layout.add_widget(titulo)
        
        # Descrição
        desc_text = alerta.get('descricao', '')
        if screen_type == "mobile" and len(desc_text) > 35:
            desc_text = desc_text[:32] + "..."
        
        descricao = MDLabel(
            text=desc_text,
            font_size=dp(10) if screen_type == "mobile" else dp(12),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(15)
        )
        content_layout.add_widget(descricao)
        
        layout.add_widget(content_layout)
        
        # Tempo
        tempo = MDLabel(
            text=alerta.get('tempo', ''),
            font_size=dp(10),
            theme_text_color="Secondary",
            size_hint_x=None,
            width=dp(40),
            halign="right"
        )
        layout.add_widget(tempo)
        
        card.add_widget(layout)
        return card
    
    def navegar_para(self, tela):
        """Navega para uma tela específica"""
        self.manager.current = tela
    
    def fazer_logout(self):
        """Faz logout do administrador"""
        app = MDApp.get_running_app()
        app.admin_logado = None
        self.manager.current = "login_admin_responsivo"


class EditarAtracaoScreen(MDScreen):
    """Tela de edição de atração seguindo o layout da referência"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.atracao_atual = None
        self.imagens_selecionadas = []
    
    def carregar_atracao(self, atracao_id):
        """Carrega dados da atração para edição"""
        self.atracao_atual = DatabaseAdminResponsivo.obter_atracao_por_id(atracao_id)
        
        if self.atracao_atual:
            self.preencher_formulario()
        else:
            self.mostrar_erro("Atração não encontrada")
    
    def preencher_formulario(self):
        """Preenche o formulário com os dados da atração"""
        if not self.atracao_atual:
            return
        
        try:
            # Informações básicas
            self.ids.campo_nome.text = self.atracao_atual.get('nome', '')
            self.ids.campo_descricao.text = self.atracao_atual.get('descricao', '')
            
            # Tipo de atração
            categoria = self.atracao_atual.get('categoria', 'Família')
            self.ids.dropdown_tipo.text = categoria
            
            # Restrições
            altura_min = self.atracao_atual.get('altura_minima', 1.0)
            self.ids.campo_altura_min.text = str(int(altura_min * 100))  # Converter para cm
            
            # Status
            status = self.atracao_atual.get('status', 'ativo')
            self.ids.switch_status.active = (status == 'ativo')
            
            # Horários (valores padrão se não existirem)
            self.ids.campo_horario_abertura.text = "09:00"
            self.ids.campo_horario_fechamento.text = "18:00"
            
            print(f"✅ Formulário preenchido para: {self.atracao_atual['nome']}")
            
        except Exception as e:
            print(f"❌ Erro ao preencher formulário: {e}")
    
    def selecionar_tipo_atracao(self):
        """Abre menu para selecionar tipo de atração"""
        tipos = ["Família", "Radical", "Aquático", "Infantil", "Aventura"]
        
        menu_items = []
        for tipo in tipos:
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
    
    def definir_tipo_atracao(self, tipo):
        """Define o tipo de atração selecionado"""
        self.ids.dropdown_tipo.text = tipo
        self.ids.dropdown_tipo.md_bg_color = [0.13, 0.45, 0.85, 1]
        self.ids.dropdown_tipo.text_color = [1, 1, 1, 1]
        self.menu_tipos.dismiss()
    
    def adicionar_imagem(self):
        """Simula adição de imagem"""
        self.mostrar_info("Funcionalidade de upload de imagem será implementada")
    
    def adicionar_video(self):
        """Simula adição de vídeo"""
        self.mostrar_info("Funcionalidade de upload de vídeo será implementada")
    
    def selecionar_localizacao_mapa(self):
        """Abre seletor de localização no mapa"""
        self.mostrar_info("Seletor de localização no mapa será implementado")
    
    def salvar_atracao(self):
        """Salva as alterações da atração"""
        if not self.atracao_atual:
            return
        
        try:
            # Validar campos obrigatórios
            nome = self.ids.campo_nome.text.strip()
            descricao = self.ids.campo_descricao.text.strip()
            
            if not nome:
                self.mostrar_erro("Nome da atração é obrigatório")
                return
            
            # Preparar dados para salvar
            dados_atualizados = {
                'nome': nome,
                'descricao': descricao,
                'categoria': self.ids.dropdown_tipo.text,
                'tempo_espera': self.atracao_atual.get('tempo_espera', 15),
                'status': 'ativo' if self.ids.switch_status.active else 'fechado',
                'altura_minima': float(self.ids.campo_altura_min.text or 100) / 100,  # Converter cm para m
                'altura_atracao': self.atracao_atual.get('altura_atracao', 10.0),
                'localizacao': self.atracao_atual.get('localizacao', 'Zona Central'),
                'imagem_path': self.atracao_atual.get('imagem_path', '')
            }
            
            # Salvar no banco
            sucesso = DatabaseAdminResponsivo.atualizar_atracao(
                self.atracao_atual['id'], 
                dados_atualizados
            )
            
            if sucesso:
                self.mostrar_sucesso("Atração atualizada com sucesso!")
                # Voltar para a tela anterior após 1 segundo
                from kivy.clock import Clock
                Clock.schedule_once(lambda dt: self.voltar_tela(), 1.0)
            else:
                self.mostrar_erro("Erro ao salvar alterações")
                
        except Exception as e:
            print(f"❌ Erro ao salvar atração: {e}")
            self.mostrar_erro(f"Erro ao salvar: {str(e)}")
    
    def cancelar_criacao(self):
        """Cancela a edição e volta para a tela anterior"""
        self.voltar_tela()
    
    def voltar_tela(self):
        """Volta para a tela de gerenciar atrações"""
        self.manager.current = "gerenciar_atracoes_responsivo"
    
    def mostrar_erro(self, mensagem):
        """Mostra mensagem de erro"""
        dialog = MDDialog(
            title="Erro",
            text=mensagem,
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
    
    def mostrar_info(self, mensagem):
        """Mostra mensagem informativa"""
        dialog = MDDialog(
            title="Informação",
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
    
    def mostrar_sucesso(self, mensagem):
        """Mostra mensagem de sucesso"""
        dialog = MDDialog(
            title="Sucesso",
            text=mensagem,
            buttons=[
                MDFlatButton(
                    text="OK",
                    theme_text_color="Custom",
                    text_color=[0.2, 0.7, 0.3, 1],
                    on_release=lambda x: dialog.dismiss()
                )
            ]
        )
        dialog.open()


class GerenciarAtracoesResponsivoScreen(MDScreen):
    """Tela de gerenciar atrações responsiva com botão de editar funcional"""
    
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
        if 'container_atracoes' not in self.ids:
            return
        
        container = self.ids.container_atracoes
        container.clear_widgets()
        
        for atracao in self.atracoes:
            card = self.criar_card_atracao_responsivo(atracao)
            container.add_widget(card)
    
    def criar_card_atracao_responsivo(self, atracao):
        """Cria um card responsivo para uma atração"""
        screen_type = ResponsiveLayout.get_screen_type()
        height = ResponsiveLayout.get_card_height()
        
        # Definir cor do status
        cores_status = {
            'ativo': [0.2, 0.7, 0.3, 1],
            'manutencao': [1, 0.7, 0.2, 1],
            'fechado': [1, 0.3, 0.3, 1]
        }
        
        cor_status = cores_status.get(atracao['status'], [0.5, 0.5, 0.5, 1])
        
        card = MDCard(
            size_hint_y=None,
            height=height,
            elevation=2,
            radius=[10, 10, 10, 10],
            md_bg_color=[1, 1, 1, 1]
        )
        
        layout = MDBoxLayout(
            orientation="horizontal" if screen_type != "mobile" else "vertical",
            padding=[dp(10), dp(8), dp(10), dp(8)],
            spacing=dp(10)
        )
        
        # Informações principais
        info_layout = MDBoxLayout(
            orientation="vertical",
            spacing=dp(3)
        )
        
        # Nome
        nome_text = atracao['nome']
        if screen_type == "mobile" and len(nome_text) > 25:
            nome_text = nome_text[:22] + "..."
        
        nome = MDLabel(
            text=nome_text,
            font_size=dp(14) if screen_type == "mobile" else dp(16),
            bold=True,
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(20)
        )
        info_layout.add_widget(nome)
        
        # Categoria e tempo de espera
        detalhes_layout = MDBoxLayout(
            orientation="horizontal" if screen_type != "mobile" else "vertical",
            spacing=dp(5),
            size_hint_y=None,
            height=dp(30) if screen_type != "mobile" else dp(40)
        )
        
        categoria = MDLabel(
            text=f"📍 {atracao['categoria']}",
            font_size=dp(11),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(15)
        )
        detalhes_layout.add_widget(categoria)
        
        tempo = MDLabel(
            text=f"⏱️ {atracao['tempo_espera']} min",
            font_size=dp(11),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(15)
        )
        detalhes_layout.add_widget(tempo)
        
        info_layout.add_widget(detalhes_layout)
        
        # Status
        status_layout = MDBoxLayout(
            orientation="horizontal",
            spacing=dp(5),
            size_hint_y=None,
            height=dp(20)
        )
        
        status_indicator = MDCard(
            size_hint_x=None,
            width=dp(8),
            md_bg_color=cor_status,
            radius=[4, 4, 4, 4]
        )
        status_layout.add_widget(status_indicator)
        
        status_label = MDLabel(
            text=atracao['status'].title(),
            font_size=dp(11),
            theme_text_color="Primary",
            bold=True
        )
        status_layout.add_widget(status_label)
        
        info_layout.add_widget(status_layout)
        layout.add_widget(info_layout)
        
        # Botões de ação
        acoes_layout = MDBoxLayout(
            orientation="horizontal" if screen_type != "mobile" else "horizontal",
            spacing=dp(5),
            size_hint_x=None if screen_type != "mobile" else 1,
            width=dp(120) if screen_type != "mobile" else None,
            size_hint_y=None,
            height=dp(35)
        )
        
        btn_editar = MDRaisedButton(
            text="✏️" if screen_type == "mobile" else "Editar",
            md_bg_color=[0.13, 0.45, 0.85, 1],
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1],
            size_hint_x=0.5 if screen_type == "mobile" else None,
            width=dp(60) if screen_type != "mobile" else None,
            size_hint_y=None,
            height=dp(32),
            on_release=lambda x, a=atracao: self.editar_atracao(a)
        )
        acoes_layout.add_widget(btn_editar)
        
        btn_status = MDRaisedButton(
            text="🔄" if screen_type == "mobile" else "Status",
            md_bg_color=[0.7, 0.7, 0.7, 1],
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1],
            size_hint_x=0.5 if screen_type == "mobile" else None,
            width=dp(60) if screen_type != "mobile" else None,
            size_hint_y=None,
            height=dp(32),
            on_release=lambda x, a=atracao: self.alterar_status(a)
        )
        acoes_layout.add_widget(btn_status)
        
        layout.add_widget(acoes_layout)
        card.add_widget(layout)
        
        return card
    
    def editar_atracao(self, atracao):
        """Abre a tela de edição da atração (CORRIGIDO)"""
        try:
            # Navegar para a tela de edição
            tela_edicao = self.manager.get_screen("editar_atracao")
            tela_edicao.carregar_atracao(atracao['id'])
            self.manager.current = "editar_atracao"
            print(f"✅ Abrindo edição da atração: {atracao['nome']}")
        except Exception as e:
            print(f"❌ Erro ao abrir edição da atração: {e}")
    
    def alterar_status(self, atracao):
        """Altera o status da atração"""
        # Ciclar entre os status
        status_cycle = {'ativo': 'manutencao', 'manutencao': 'fechado', 'fechado': 'ativo'}
        novo_status = status_cycle.get(atracao['status'], 'ativo')
        
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE atracoes 
                SET status = ? 
                WHERE id = ?
            """, (novo_status, atracao['id']))
            
            conn.commit()
            conn.close()
            
            # Recarregar lista
            self.carregar_atracoes()
            print(f"✅ Status da atração '{atracao['nome']}' alterado para: {novo_status}")
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao alterar status da atração: {e}")
    
    def voltar_dashboard(self):
        """Volta para o dashboard"""
        self.manager.current = "dashboard_admin_responsivo"


# Adicionar método de autenticação à classe DatabaseAdminResponsivo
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
            
            conn.close()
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

# Adicionar método à classe
DatabaseAdminResponsivo.autenticar_admin = staticmethod(autenticar_admin)