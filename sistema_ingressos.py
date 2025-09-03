#!/usr/bin/env python3
"""
Sistema de Compra de Ingressos - Infinity Park
Implementa as telas de seleção, detalhes, pagamento e confirmação de ingressos
"""

import sqlite3
import datetime
import random
import string
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.gridlayout import MDGridLayout
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDIconButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.selectioncontrol import MDCheckbox
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.dialog import MDDialog
from kivy.metrics import dp
from kivy.uix.image import Image
from kivymd.uix.fitimage import FitImage


class DatabaseIngressos:
    """Gerenciador do banco de dados para o sistema de ingressos"""
    
    @staticmethod
    def inicializar_tabelas():
        """Cria as tabelas necessárias para o sistema de ingressos"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            # Verificar se a tabela ingressos já existe e tem a estrutura correta
            cursor.execute("PRAGMA table_info(ingressos)")
            colunas_existentes = [row[1] for row in cursor.fetchall()]
            
            if 'nome' not in colunas_existentes:
                # Dropar e recriar a tabela se não tiver a estrutura correta
                cursor.execute("DROP TABLE IF EXISTS ingressos")
            
            # Tabela de ingressos disponíveis
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS ingressos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL,
                    descricao TEXT,
                    valor REAL NOT NULL,
                    tipo TEXT NOT NULL,
                    beneficios TEXT,
                    validade_dias INTEGER DEFAULT 1,
                    ativo BOOLEAN DEFAULT 1,
                    imagem_path TEXT,
                    data_criacao DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Tabela de compradores
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS compradores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL,
                    email TEXT NOT NULL,
                    telefone TEXT,
                    cpf TEXT,
                    data_nascimento DATE,
                    endereco TEXT,
                    cidade TEXT,
                    estado TEXT,
                    cep TEXT,
                    data_cadastro DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Tabela de transações/compras
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS transacoes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    codigo_compra TEXT UNIQUE NOT NULL,
                    comprador_id INTEGER,
                    ingresso_id INTEGER,
                    quantidade INTEGER DEFAULT 1,
                    valor_unitario REAL NOT NULL,
                    valor_total REAL NOT NULL,
                    taxa_servico REAL DEFAULT 0,
                    metodo_pagamento TEXT NOT NULL,
                    status_pagamento TEXT DEFAULT 'pendente',
                    data_compra DATETIME DEFAULT CURRENT_TIMESTAMP,
                    data_validade DATE,
                    observacoes TEXT,
                    FOREIGN KEY (comprador_id) REFERENCES compradores (id),
                    FOREIGN KEY (ingresso_id) REFERENCES ingressos (id)
                )
            """)
            
            # Tabela de detalhes do pagamento
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS pagamentos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    transacao_id INTEGER,
                    numero_cartao_hash TEXT,
                    nome_cartao TEXT,
                    bandeira_cartao TEXT,
                    parcelas INTEGER DEFAULT 1,
                    codigo_autorizacao TEXT,
                    nsu TEXT,
                    data_processamento DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (transacao_id) REFERENCES transacoes (id)
                )
            """)
            
            # Inserir ingressos padrão se não existirem
            cursor.execute("SELECT COUNT(*) FROM ingressos")
            if cursor.fetchone()[0] == 0:
                ingressos_padrao = [
                    ("Ingresso Diário", "Acesso completo ao parque por 1 dia", 120.00, "diario", 
                     "• Acesso a todas as atrações\n• Válido por 1 dia\n• Entrada e saída livre", 1, 1, 
                     "assets/images/ingresso_diario.png"),
                    ("Ingresso VIP", "Acesso prioritário e benefícios exclusivos", 180.00, "vip",
                     "• Acesso prioritário em todas as atrações\n• Entrada VIP\n• Desconto em restaurantes\n• Válido por 1 dia", 1, 1,
                     "assets/images/ingresso_vip.png"),
                    ("Passe Semanal", "Acesso ilimitado por 7 dias", 350.00, "semanal",
                     "• Acesso ilimitado por 7 dias\n• Entrada e saída livre\n• Desconto em lojas", 7, 1,
                     "assets/images/passe_semanal.png"),
                    ("Passe Anual", "Acesso ilimitado por 365 dias", 899.00, "anual",
                     "• Acesso ilimitado por 1 ano\n• Benefícios VIP\n• Descontos exclusivos\n• Convidados especiais", 365, 1,
                     "assets/images/passe_anual.png")
                ]
                
                cursor.executemany("""
                    INSERT INTO ingressos (nome, descricao, valor, tipo, beneficios, validade_dias, ativo, imagem_path)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, ingressos_padrao)
            
            conn.commit()
            conn.close()
            print("✅ Tabelas do sistema de ingressos criadas com sucesso")
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao criar tabelas de ingressos: {e}")
            if 'conn' in locals():
                conn.close()
    
    @staticmethod
    def obter_ingressos():
        """Retorna todos os ingressos ativos"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, nome, descricao, valor, tipo, beneficios, validade_dias, imagem_path
                FROM ingressos 
                WHERE ativo = 1
                ORDER BY valor ASC
            """)
            
            ingressos = []
            for row in cursor.fetchall():
                ingresso = {
                    'id': row[0],
                    'nome': row[1],
                    'descricao': row[2],
                    'valor': row[3],
                    'tipo': row[4],
                    'beneficios': row[5],
                    'validade_dias': row[6],
                    'imagem_path': row[7]
                }
                ingressos.append(ingresso)
            
            conn.close()
            return ingressos
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao obter ingressos: {e}")
            return []
    
    @staticmethod
    def gerar_codigo_compra():
        """Gera um código único para a compra"""
        prefixo = "INF"
        numeros = ''.join(random.choices(string.digits, k=7))
        return f"{prefixo}{numeros}"
    
    @staticmethod
    def salvar_comprador(dados_comprador):
        """Salva os dados do comprador e retorna o ID"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO compradores (nome, email, telefone, cpf, data_nascimento, endereco, cidade, estado, cep)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                dados_comprador.get('nome'),
                dados_comprador.get('email'),
                dados_comprador.get('telefone'),
                dados_comprador.get('cpf'),
                dados_comprador.get('data_nascimento'),
                dados_comprador.get('endereco'),
                dados_comprador.get('cidade'),
                dados_comprador.get('estado'),
                dados_comprador.get('cep')
            ))
            
            comprador_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return comprador_id
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao salvar comprador: {e}")
            return None
    
    @staticmethod
    def salvar_transacao(dados_transacao):
        """Salva a transação e retorna o ID"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            # Calcular data de validade
            data_compra = datetime.datetime.now()
            validade_dias = dados_transacao.get('validade_dias', 1)
            data_validade = data_compra + datetime.timedelta(days=validade_dias)
            
            cursor.execute("""
                INSERT INTO transacoes (
                    codigo_compra, comprador_id, ingresso_id, quantidade, 
                    valor_unitario, valor_total, taxa_servico, metodo_pagamento,
                    status_pagamento, data_validade, observacoes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                dados_transacao.get('codigo_compra'),
                dados_transacao.get('comprador_id'),
                dados_transacao.get('ingresso_id'),
                dados_transacao.get('quantidade', 1),
                dados_transacao.get('valor_unitario'),
                dados_transacao.get('valor_total'),
                dados_transacao.get('taxa_servico', 10.00),
                dados_transacao.get('metodo_pagamento'),
                'aprovado',  # Simulando aprovação automática
                data_validade.date(),
                dados_transacao.get('observacoes')
            ))
            
            transacao_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return transacao_id
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao salvar transação: {e}")
            return None
    
    @staticmethod
    def salvar_pagamento(dados_pagamento):
        """Salva os detalhes do pagamento"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            # Hash do número do cartão (apenas últimos 4 dígitos)
            numero_cartao = dados_pagamento.get('numero_cartao', '')
            numero_hash = f"****-****-****-{numero_cartao[-4:]}" if len(numero_cartao) >= 4 else "****"
            
            cursor.execute("""
                INSERT INTO pagamentos (
                    transacao_id, numero_cartao_hash, nome_cartao, 
                    bandeira_cartao, parcelas, codigo_autorizacao, nsu
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                dados_pagamento.get('transacao_id'),
                numero_hash,
                dados_pagamento.get('nome_cartao'),
                dados_pagamento.get('bandeira_cartao', 'Visa'),
                dados_pagamento.get('parcelas', 1),
                f"AUT{random.randint(100000, 999999)}",
                f"NSU{random.randint(1000000, 9999999)}"
            ))
            
            conn.commit()
            conn.close()
            return True
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao salvar pagamento: {e}")
            return False


# Inicializar as tabelas quando o módulo for importado
DatabaseIngressos.inicializar_tabelas()


class SelecaoIngressosScreen(MDScreen):
    """Tela de seleção de ingressos"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.ingressos_data = []
    
    def on_enter(self, *args):
        """Carrega os ingressos quando a tela é exibida"""
        print("🎫 Entrando na tela de seleção de ingressos...")
        from kivy.clock import Clock
        # Aguardar um pouco para garantir que a interface esteja carregada
        Clock.schedule_once(lambda dt: self.carregar_ingressos(), 0.1)
    
    def carregar_ingressos(self):
        """Carrega e exibe os ingressos disponíveis"""
        try:
            self.ingressos_data = DatabaseIngressos.obter_ingressos()
            print(f"📋 Carregados {len(self.ingressos_data)} ingressos")
            
            if hasattr(self, 'ids') and 'container_ingressos' in self.ids:
                container = self.ids.container_ingressos
                container.clear_widgets()
                
                if self.ingressos_data:
                    for ingresso in self.ingressos_data:
                        card = self.criar_card_ingresso(ingresso)
                        container.add_widget(card)
                    print("✅ Cards de ingressos adicionados com sucesso")
                else:
                    # Adicionar mensagem se não houver ingressos
                    from kivymd.uix.label import MDLabel
                    no_data_label = MDLabel(
                        text="Nenhum ingresso disponível no momento",
                        theme_text_color="Secondary",
                        halign="center",
                        size_hint_y=None,
                        height="100dp"
                    )
                    container.add_widget(no_data_label)
            else:
                print("❌ Container não encontrado, tentando novamente...")
                from kivy.clock import Clock
                Clock.schedule_once(lambda dt: self.carregar_ingressos(), 0.5)
        except Exception as e:
            print(f"❌ Erro ao carregar ingressos: {e}")
            import traceback
            traceback.print_exc()
    
    def criar_card_ingresso(self, ingresso):
        """Cria um card para exibir um ingresso"""
        from kivymd.uix.card import MDCard
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.label import MDLabel
        from kivymd.uix.button import MDRaisedButton
        from kivymd.uix.label import MDIcon
        from kivy.metrics import dp
        
        card = MDCard(
            size_hint_y=None,
            height=dp(160),
            elevation=3,
            radius=[15, 15, 15, 15],
            md_bg_color=[1, 1, 1, 1]
        )
        
        layout = MDBoxLayout(
            orientation="horizontal",
            padding=[dp(20), dp(15), dp(20), dp(15)],
            spacing=dp(15)
        )
        
        # Imagem do ingresso (usar ícone)
        imagem = MDIcon(
            icon="ticket",
            size_hint_x=0.25,
            font_size=dp(60),
            theme_text_color="Custom",
            text_color=[0.13, 0.45, 0.85, 1]
        )
        
        layout.add_widget(imagem)
        
        # Informações do ingresso
        info_layout = MDBoxLayout(
            orientation="vertical",
            spacing=dp(5)
        )
        
        # Nome
        nome_label = MDLabel(
            text=ingresso['nome'],
            font_size=dp(18),
            bold=True,
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(25)
        )
        info_layout.add_widget(nome_label)
        
        # Descrição
        desc_label = MDLabel(
            text=ingresso['descricao'][:60] + "..." if len(ingresso['descricao']) > 60 else ingresso['descricao'],
            font_size=dp(12),
            theme_text_color="Secondary",
            text_size=(None, None),
            size_hint_y=None,
            height=dp(35)
        )
        info_layout.add_widget(desc_label)
        
        # Valor e botão
        bottom_layout = MDBoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(40)
        )
        
        valor_label = MDLabel(
            text=f"R$ {ingresso['valor']:.2f}",
            font_size=dp(20),
            bold=True,
            theme_text_color="Primary",
            color=[0.2, 0.7, 0.3, 1],
            size_hint_x=0.6
        )
        bottom_layout.add_widget(valor_label)
        
        btn_selecionar = MDRaisedButton(
            text="Selecionar",
            md_bg_color=[0.13, 0.45, 0.85, 1],
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1],
            size_hint_x=0.4,
            size_hint_y=None,
            height=dp(35),
            on_release=lambda x, ing=ingresso: self.selecionar_ingresso(ing)
        )
        bottom_layout.add_widget(btn_selecionar)
        
        info_layout.add_widget(bottom_layout)
        layout.add_widget(info_layout)
        card.add_widget(layout)
        
        return card
    
    def selecionar_ingresso(self, ingresso):
        """Seleciona um ingresso e vai para a tela de detalhes"""
        try:
            # Armazenar dados do ingresso selecionado
            app = MDApp.get_running_app()
            app.ingresso_selecionado = ingresso
            
            # Navegar para tela de detalhes
            self.manager.current = "detalhes_ingresso"
        except Exception as e:
            print(f"❌ Erro ao selecionar ingresso: {e}")
    
    def voltar(self):
        """Volta para a tela anterior"""
        self.manager.current = "principal"


class DetalhesIngressoScreen(MDScreen):
    """Tela de detalhes do ingresso selecionado"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.ingresso = None
        self.quantidade = 1
        self.taxa_servico = 10.00
    
    def on_enter(self, *args):
        """Carrega os detalhes quando a tela é exibida"""
        app = MDApp.get_running_app()
        if hasattr(app, 'ingresso_selecionado'):
            self.ingresso = app.ingresso_selecionado
            self.carregar_detalhes()
    
    def carregar_detalhes(self):
        """Carrega os detalhes do ingresso na interface"""
        if not self.ingresso:
            return
        
        # Atualizar informações básicas
        self.ids.nome_ingresso.text = self.ingresso['nome']
        self.ids.descricao_ingresso.text = self.ingresso['descricao']
        self.ids.valor_ingresso.text = f"R$ {self.ingresso['valor']:.2f}"
        self.ids.beneficios_ingresso.text = self.ingresso['beneficios']
        
        # Tentar carregar imagem
        try:
            self.ids.imagem_ingresso.source = self.ingresso.get('imagem_path', 'assets/images/ingresso_default.png')
        except:
            pass
        
        # Atualizar resumo
        self.atualizar_resumo()
    
    def aumentar_quantidade(self):
        """Aumenta a quantidade de ingressos"""
        if self.quantidade < 10:  # Limite máximo
            self.quantidade += 1
            self.ids.quantidade_label.text = str(self.quantidade)
            self.atualizar_resumo()
    
    def diminuir_quantidade(self):
        """Diminui a quantidade de ingressos"""
        if self.quantidade > 1:
            self.quantidade -= 1
            self.ids.quantidade_label.text = str(self.quantidade)
            self.atualizar_resumo()
    
    def atualizar_resumo(self):
        """Atualiza o resumo do pedido"""
        if not self.ingresso:
            return
        
        valor_unitario = self.ingresso['valor']
        subtotal = valor_unitario * self.quantidade
        total = subtotal + self.taxa_servico
        
        # Atualizar labels
        self.ids.resumo_item.text = f"{self.ingresso['nome']} x {self.quantidade}"
        self.ids.resumo_valor.text = f"R$ {subtotal:.2f}"
        self.ids.total_label.text = f"R$ {total:.2f}"
    
    def ir_para_pagamento(self):
        """Vai para a tela de pagamento"""
        if not self.ingresso:
            return
        
        # Armazenar dados do pedido
        app = MDApp.get_running_app()
        app.pedido_atual = {
            'ingresso': self.ingresso,
            'quantidade': self.quantidade,
            'valor_unitario': self.ingresso['valor'],
            'subtotal': self.ingresso['valor'] * self.quantidade,
            'taxa_servico': self.taxa_servico,
            'total': (self.ingresso['valor'] * self.quantidade) + self.taxa_servico
        }
        
        self.manager.current = "pagamento_ingresso"
    
    def voltar(self):
        """Volta para a tela de seleção"""
        self.manager.current = "selecao_ingressos"


class PagamentoIngressoScreen(MDScreen):
    """Tela de pagamento do ingresso"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.metodo_selecionado = "cartao"
        self.parcelas_selecionadas = 1
        self.pedido = None
    
    def on_enter(self, *args):
        """Carrega os dados quando a tela é exibida"""
        app = MDApp.get_running_app()
        if hasattr(app, 'pedido_atual'):
            self.pedido = app.pedido_atual
            self.carregar_resumo()
    
    def carregar_resumo(self):
        """Carrega o resumo do pedido"""
        if not self.pedido:
            return
        
        ingresso = self.pedido['ingresso']
        quantidade = self.pedido['quantidade']
        
        self.ids.resumo_ingresso.text = f"{ingresso['nome']} x {quantidade}"
        self.ids.resumo_valor_ingresso.text = f"R$ {self.pedido['subtotal']:.2f}"
        self.ids.total_pagamento.text = f"R$ {self.pedido['total']:.2f}"
    
    def selecionar_metodo(self, metodo):
        """Seleciona o método de pagamento"""
        self.metodo_selecionado = metodo
        
        # Resetar cores dos botões
        self.ids.btn_cartao.md_bg_color = [0.9, 0.9, 0.9, 1]
        self.ids.btn_cartao.text_color = [0.5, 0.5, 0.5, 1]
        self.ids.btn_carteira.md_bg_color = [0.9, 0.9, 0.9, 1]
        self.ids.btn_carteira.text_color = [0.5, 0.5, 0.5, 1]
        self.ids.btn_pix.md_bg_color = [0.9, 0.9, 0.9, 1]
        self.ids.btn_pix.text_color = [0.5, 0.5, 0.5, 1]
        
        # Destacar botão selecionado
        if metodo == "cartao":
            self.ids.btn_cartao.md_bg_color = [0.13, 0.45, 0.85, 1]
            self.ids.btn_cartao.text_color = [1, 1, 1, 1]
            self.ids.form_cartao.opacity = 1
            self.ids.form_cartao.disabled = False
        else:
            self.ids.form_cartao.opacity = 0.3
            self.ids.form_cartao.disabled = True
            
        if metodo == "carteira":
            self.ids.btn_carteira.md_bg_color = [0.13, 0.45, 0.85, 1]
            self.ids.btn_carteira.text_color = [1, 1, 1, 1]
            
        if metodo == "pix":
            self.ids.btn_pix.md_bg_color = [0.13, 0.45, 0.85, 1]
            self.ids.btn_pix.text_color = [1, 1, 1, 1]
    
    def selecionar_parcelas(self, parcelas):
        """Seleciona o número de parcelas"""
        self.parcelas_selecionadas = parcelas
        
        # Resetar cores
        self.ids.btn_avista.md_bg_color = [0.9, 0.9, 0.9, 1]
        self.ids.btn_avista.text_color = [0.5, 0.5, 0.5, 1]
        self.ids.btn_parcelado.md_bg_color = [0.9, 0.9, 0.9, 1]
        self.ids.btn_parcelado.text_color = [0.5, 0.5, 0.5, 1]
        
        # Destacar selecionado
        if parcelas == 1:
            self.ids.btn_avista.md_bg_color = [0.13, 0.45, 0.85, 1]
            self.ids.btn_avista.text_color = [1, 1, 1, 1]
        else:
            self.ids.btn_parcelado.md_bg_color = [0.13, 0.45, 0.85, 1]
            self.ids.btn_parcelado.text_color = [1, 1, 1, 1]
    
    def validar_formulario(self):
        """Valida os dados do formulário"""
        erros = []
        
        # Validar dados do comprador
        if not self.ids.nome_comprador.text.strip():
            erros.append("Nome é obrigatório")
        
        if not self.ids.email_comprador.text.strip():
            erros.append("E-mail é obrigatório")
        elif "@" not in self.ids.email_comprador.text:
            erros.append("E-mail inválido")
        
        if not self.ids.cpf_comprador.text.strip():
            erros.append("CPF é obrigatório")
        
        # Validar dados do cartão se método for cartão
        if self.metodo_selecionado == "cartao":
            if not self.ids.numero_cartao.text.strip():
                erros.append("Número do cartão é obrigatório")
            
            if not self.ids.nome_cartao.text.strip():
                erros.append("Nome no cartão é obrigatório")
            
            if not self.ids.data_validade.text.strip():
                erros.append("Data de validade é obrigatória")
            
            if not self.ids.cvv.text.strip():
                erros.append("CVV é obrigatório")
        
        return erros
    
    def mostrar_erros(self, erros):
        """Mostra os erros de validação"""
        erro_text = "\n".join([f"• {erro}" for erro in erros])
        
        dialog = MDDialog(
            title="Erro na validação",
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
    
    def mostrar_processando(self):
        """Mostra dialog de processamento"""
        from kivymd.uix.dialog import MDDialog
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.label import MDLabel
        from kivymd.uix.spinner import MDSpinner
        from kivy.metrics import dp
        
        content = MDBoxLayout(
            orientation="horizontal",
            spacing=dp(20),
            size_hint_y=None,
            height=dp(60)
        )
        
        spinner = MDSpinner(
            size_hint=(None, None),
            size=(dp(40), dp(40)),
            active=True
        )
        content.add_widget(spinner)
        
        label = MDLabel(
            text="Processando pagamento...",
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(40),
            valign="center"
        )
        content.add_widget(label)
        
        self.dialog_processando = MDDialog(
            title="Aguarde",
            type="custom",
            content_cls=content,
            auto_dismiss=False
        )
        self.dialog_processando.open()
        
        # Fechar o dialog após 1.2 segundos
        from kivy.clock import Clock
        Clock.schedule_once(lambda dt: self.dialog_processando.dismiss(), 1.2)
    
    def finalizar_pagamento(self):
        """Processa o pagamento e finaliza a compra"""
        erros = self.validar_formulario()
        
        if erros:
            self.mostrar_erros(erros)
            return
        
        try:
            # Salvar comprador
            dados_comprador = {
                'nome': self.ids.nome_comprador.text.strip(),
                'email': self.ids.email_comprador.text.strip(),
                'telefone': self.ids.telefone_comprador.text.strip(),
                'cpf': self.ids.cpf_comprador.text.strip(),
            }
            
            comprador_id = DatabaseIngressos.salvar_comprador(dados_comprador)
            if not comprador_id:
                print("Erro ao salvar comprador")
                return
            
            # Gerar código da compra
            codigo_compra = DatabaseIngressos.gerar_codigo_compra()
            
            # Salvar transação
            dados_transacao = {
                'codigo_compra': codigo_compra,
                'comprador_id': comprador_id,
                'ingresso_id': self.pedido['ingresso']['id'],
                'quantidade': self.pedido['quantidade'],
                'valor_unitario': self.pedido['valor_unitario'],
                'valor_total': self.pedido['total'],
                'taxa_servico': self.pedido['taxa_servico'],
                'metodo_pagamento': self.metodo_selecionado,
                'validade_dias': self.pedido['ingresso']['validade_dias']
            }
            
            transacao_id = DatabaseIngressos.salvar_transacao(dados_transacao)
            if not transacao_id:
                print("Erro ao salvar transação")
                return
            
            # Salvar dados do pagamento se for cartão
            if self.metodo_selecionado == "cartao":
                dados_pagamento = {
                    'transacao_id': transacao_id,
                    'numero_cartao': self.ids.numero_cartao.text.strip(),
                    'nome_cartao': self.ids.nome_cartao.text.strip(),
                    'parcelas': self.parcelas_selecionadas
                }
                
                DatabaseIngressos.salvar_pagamento(dados_pagamento)
            
            # Armazenar dados para tela de confirmação
            app = MDApp.get_running_app()
            app.compra_finalizada = {
                'codigo_compra': codigo_compra,
                'valor_total': self.pedido['total'],
                'metodo_pagamento': self.metodo_selecionado,
                'numero_cartao': self.ids.numero_cartao.text.strip() if self.metodo_selecionado == "cartao" else "",
                'data_compra': datetime.datetime.now().strftime("%d/%m/%Y")
            }
            
            # Mostrar feedback de processamento
            self.mostrar_processando()
            
            # Ir para tela de confirmação após um breve delay
            from kivy.clock import Clock
            Clock.schedule_once(lambda dt: setattr(self.manager, 'current', "confirmacao_compra"), 1.5)
            
        except Exception as e:
            print(f"Erro ao processar pagamento: {e}")
    
    def voltar(self):
        """Volta para a tela de detalhes"""
        self.manager.current = "detalhes_ingresso"


class ConfirmacaoCompraScreen(MDScreen):
    """Tela de confirmação de compra bem-sucedida"""
    
    def on_enter(self, *args):
        """Carrega os dados da compra quando a tela é exibida"""
        from kivymd.app import MDApp
        app = MDApp.get_running_app()
        if hasattr(app, 'compra_finalizada'):
            compra = app.compra_finalizada
            self.carregar_dados_compra(compra)
    
    def carregar_dados_compra(self, compra):
        """Carrega os dados da compra na interface"""
        self.ids.codigo_compra.text = f"#{compra['codigo_compra']}"
        self.ids.data_compra.text = compra['data_compra']
        self.ids.valor_total.text = f"R$ {compra['valor_total']:.2f}"
        
        # Formatar método de pagamento
        if compra['metodo_pagamento'] == "cartao" and compra['numero_cartao']:
            numero = compra['numero_cartao']
            self.ids.metodo_pagamento.text = f"•••••••{numero[-4:]}" if len(numero) >= 4 else "••••••••"
        else:
            metodos = {
                'cartao': 'Cartão de Crédito',
                'carteira': 'Carteira Digital',
                'pix': 'PIX'
            }
            self.ids.metodo_pagamento.text = metodos.get(compra['metodo_pagamento'], 'Cartão')
    
    def ver_ingressos(self):
        """Navega para a tela de ingressos do usuário"""
        self.manager.current = "meus_ingressos"
    
    def voltar_home(self):
        """Volta para a tela principal"""
        self.manager.current = "principal"


class MeusIngressosScreen(MDScreen):
    """Tela para visualizar os ingressos do usuário"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.ingressos_usuario = []
    
    def on_enter(self, *args):
        """Carrega os ingressos quando a tela é exibida"""
        from kivy.clock import Clock
        Clock.schedule_once(lambda dt: self.carregar_ingressos(), 0.1)
    
    def carregar_ingressos(self):
        """Carrega os ingressos do usuário logado"""
        try:
            # Por enquanto, buscar todos os ingressos válidos
            # Em uma implementação real, filtrar por usuário logado
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT t.codigo_compra, i.nome, t.quantidade, t.valor_total, 
                       t.data_compra, t.data_validade, t.status_pagamento,
                       c.nome as comprador_nome
                FROM transacoes t
                JOIN ingressos i ON t.ingresso_id = i.id
                JOIN compradores c ON t.comprador_id = c.id
                WHERE t.status_pagamento = 'aprovado'
                ORDER BY t.data_compra DESC
                LIMIT 10
            """)
            
            self.ingressos_usuario = []
            for row in cursor.fetchall():
                ingresso = {
                    'codigo_compra': row[0],
                    'nome_ingresso': row[1],
                    'quantidade': row[2],
                    'valor_total': row[3],
                    'data_compra': row[4],
                    'data_validade': row[5],
                    'status': row[6],
                    'comprador': row[7]
                }
                self.ingressos_usuario.append(ingresso)
            
            conn.close()
            self.atualizar_interface()
            
        except Exception as e:
            print(f"❌ Erro ao carregar ingressos: {e}")
    
    def atualizar_interface(self):
        """Atualiza a interface com os ingressos"""
        if not hasattr(self, 'ids') or 'container_ingressos' not in self.ids:
            return
        
        container = self.ids.container_ingressos
        container.clear_widgets()
        
        if self.ingressos_usuario:
            for ingresso in self.ingressos_usuario:
                card = self.criar_card_ingresso(ingresso)
                container.add_widget(card)
        else:
            # Mensagem quando não há ingressos
            from kivymd.uix.label import MDLabel
            no_data_label = MDLabel(
                text="Você ainda não possui ingressos.\nCompre seu primeiro ingresso!",
                theme_text_color="Secondary",
                halign="center",
                size_hint_y=None,
                height="100dp"
            )
            container.add_widget(no_data_label)
    
    def criar_card_ingresso(self, ingresso):
        """Cria um card para exibir um ingresso do usuário"""
        from kivymd.uix.card import MDCard
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.label import MDLabel
        from kivymd.uix.button import MDRaisedButton
        from kivymd.uix.label import MDIcon
        from kivy.metrics import dp
        import datetime
        
        card = MDCard(
            size_hint_y=None,
            height=dp(140),
            elevation=3,
            radius=[15, 15, 15, 15],
            md_bg_color=[1, 1, 1, 1]
        )
        
        layout = MDBoxLayout(
            orientation="horizontal",
            padding=[dp(20), dp(15), dp(20), dp(15)],
            spacing=dp(15)
        )
        
        # Ícone do ingresso
        icone = MDIcon(
            icon="ticket-confirmation",
            theme_icon_color="Custom",
            icon_color=[0.13, 0.45, 0.85, 1],
            size_hint_x=0.2,
            icon_size=dp(40)
        )
        layout.add_widget(icone)
        
        # Informações do ingresso
        info_layout = MDBoxLayout(
            orientation="vertical",
            spacing=dp(5)
        )
        
        # Nome e código
        nome_label = MDLabel(
            text=f"{ingresso['nome_ingresso']} x{ingresso['quantidade']}",
            font_size=dp(16),
            bold=True,
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(25)
        )
        info_layout.add_widget(nome_label)
        
        codigo_label = MDLabel(
            text=f"Código: {ingresso['codigo_compra']}",
            font_size=dp(12),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(20)
        )
        info_layout.add_widget(codigo_label)
        
        # Data de validade
        try:
            data_validade = datetime.datetime.strptime(ingresso['data_validade'], '%Y-%m-%d').strftime('%d/%m/%Y')
        except:
            data_validade = ingresso['data_validade']
        
        validade_label = MDLabel(
            text=f"Válido até: {data_validade}",
            font_size=dp(12),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(20)
        )
        info_layout.add_widget(validade_label)
        
        # Valor
        valor_label = MDLabel(
            text=f"R$ {ingresso['valor_total']:.2f}",
            font_size=dp(14),
            bold=True,
            theme_text_color="Primary",
            color=[0.2, 0.7, 0.3, 1],
            size_hint_y=None,
            height=dp(25)
        )
        info_layout.add_widget(valor_label)
        
        layout.add_widget(info_layout)
        
        # Botão de ação
        btn_usar = MDRaisedButton(
            text="Usar",
            md_bg_color=[0.13, 0.45, 0.85, 1],
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1],
            size_hint_x=0.25,
            size_hint_y=None,
            height=dp(35),
            on_release=lambda x, ing=ingresso: self.usar_ingresso(ing)
        )
        layout.add_widget(btn_usar)
        
        card.add_widget(layout)
        return card
    
    def usar_ingresso(self, ingresso):
        """Simula o uso do ingresso"""
        print(f"Usando ingresso: {ingresso['codigo_compra']}")
        # Aqui poderia implementar a lógica de validação do ingresso
        
    def voltar(self):
        """Volta para a tela anterior"""
        self.manager.current = "principal"


# Função utilitária para formatar número de cartão
def formatar_numero_cartao(numero):
    """Formata o número do cartão com espaços"""
    numero = ''.join(filter(str.isdigit, numero))
    return ' '.join([numero[i:i+4] for i in range(0, len(numero), 4)])


# Função utilitária para validar CPF (simplificada)
def validar_cpf(cpf):
    """Validação básica de CPF"""
    cpf = ''.join(filter(str.isdigit, cpf))
    return len(cpf) == 11


# Função utilitária para validar email
def validar_email(email):
    """Validação básica de email"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


if __name__ == "__main__":
    # Teste das funcionalidades do sistema de ingressos
    print("🎫 Sistema de Ingressos - Infinity Park")
    print("=" * 50)
    
    # Inicializar banco
    DatabaseIngressos.inicializar_tabelas()
    
    # Testar obtenção de ingressos
    ingressos = DatabaseIngressos.obter_ingressos()
    print(f"📋 Ingressos disponíveis: {len(ingressos)}")
    
    for ingresso in ingressos:
        print(f"  • {ingresso['nome']} - R$ {ingresso['valor']:.2f}")
    
    print("\n✅ Sistema de ingressos funcionando corretamente!")