#!/usr/bin/env python3
"""
Sistema de Hotéis - Infinity Park
Implementa as telas de lista de hotéis e detalhes do hotel
"""

import sqlite3
import datetime
import random
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.gridlayout import MDGridLayout
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDIconButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.chip import MDChip
from kivy.metrics import dp
from kivy.uix.image import Image
from kivymd.uix.fitimage import FitImage


class DatabaseHoteis:
    """Gerenciador do banco de dados para o sistema de hotéis"""
    
    @staticmethod
    def inicializar_tabelas():
        """Cria as tabelas necessárias para o sistema de hotéis"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            # Tabela de hotéis
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS hoteis (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL,
                    descricao TEXT,
                    localizacao TEXT NOT NULL,
                    endereco TEXT,
                    preco_medio REAL NOT NULL,
                    avaliacao REAL DEFAULT 0,
                    total_avaliacoes INTEGER DEFAULT 0,
                    categoria TEXT,
                    telefone TEXT,
                    email TEXT,
                    site TEXT,
                    check_in TEXT DEFAULT '14:00',
                    check_out TEXT DEFAULT '12:00',
                    politicas TEXT,
                    latitude REAL,
                    longitude REAL,
                    ativo BOOLEAN DEFAULT 1,
                    data_criacao DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Tabela de imagens dos hotéis
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS hotel_imagens (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    hotel_id INTEGER,
                    caminho_imagem TEXT NOT NULL,
                    descricao TEXT,
                    tipo TEXT DEFAULT 'geral',
                    ordem INTEGER DEFAULT 0,
                    ativo BOOLEAN DEFAULT 1,
                    FOREIGN KEY (hotel_id) REFERENCES hoteis (id)
                )
            """)
            
            # Tabela de comodidades
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS comodidades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL UNIQUE,
                    icone TEXT,
                    categoria TEXT,
                    descricao TEXT
                )
            """)
            
            # Tabela de relacionamento hotel-comodidades
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS hotel_comodidades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    hotel_id INTEGER,
                    comodidade_id INTEGER,
                    disponivel BOOLEAN DEFAULT 1,
                    observacoes TEXT,
                    FOREIGN KEY (hotel_id) REFERENCES hoteis (id),
                    FOREIGN KEY (comodidade_id) REFERENCES comodidades (id),
                    UNIQUE(hotel_id, comodidade_id)
                )
            """)
            
            # Tabela de avaliações
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS hotel_avaliacoes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    hotel_id INTEGER,
                    nome_usuario TEXT NOT NULL,
                    nota INTEGER CHECK(nota >= 1 AND nota <= 5),
                    comentario TEXT,
                    data_avaliacao DATETIME DEFAULT CURRENT_TIMESTAMP,
                    verificado BOOLEAN DEFAULT 0,
                    FOREIGN KEY (hotel_id) REFERENCES hoteis (id)
                )
            """)
            
            # Tabela de tipos de quartos
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tipos_quartos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    hotel_id INTEGER,
                    nome TEXT NOT NULL,
                    descricao TEXT,
                    preco_diaria REAL NOT NULL,
                    capacidade INTEGER DEFAULT 2,
                    area_m2 REAL,
                    comodidades_quarto TEXT,
                    imagem_path TEXT,
                    disponivel BOOLEAN DEFAULT 1,
                    FOREIGN KEY (hotel_id) REFERENCES hoteis (id)
                )
            """)
            
            # Inserir comodidades padrão se não existirem
            cursor.execute("SELECT COUNT(*) FROM comodidades")
            if cursor.fetchone()[0] == 0:
                comodidades_padrao = [
                    ("Wi-Fi Gratuito", "wifi", "Internet", "Internet sem fio gratuita"),
                    ("Piscina", "pool", "Lazer", "Piscina para relaxamento"),
                    ("Academia", "dumbbell", "Fitness", "Academia completa"),
                    ("Restaurante", "silverware-fork-knife", "Alimentação", "Restaurante no local"),
                    ("Spa", "spa", "Bem-estar", "Serviços de spa e massagem"),
                    ("Estacionamento", "car", "Transporte", "Estacionamento gratuito"),
                    ("Pet Friendly", "dog", "Serviços", "Aceita animais de estimação"),
                    ("Room Service", "room-service", "Serviços", "Serviço de quarto 24h"),
                    ("Bar", "glass-cocktail", "Alimentação", "Bar e lounge"),
                    ("Ar Condicionado", "air-conditioner", "Conforto", "Ar condicionado nos quartos"),
                    ("TV a Cabo", "television", "Entretenimento", "TV com canais a cabo"),
                    ("Cofre", "safe", "Segurança", "Cofre no quarto"),
                    ("Frigobar", "fridge", "Conforto", "Frigobar no quarto"),
                    ("Lavanderia", "washing-machine", "Serviços", "Serviço de lavanderia"),
                    ("Transfer", "bus", "Transporte", "Transfer para o parque")
                ]
                
                cursor.executemany("""
                    INSERT INTO comodidades (nome, icone, categoria, descricao)
                    VALUES (?, ?, ?, ?)
                """, comodidades_padrao)
            
            # Inserir hotéis padrão se não existirem
            cursor.execute("SELECT COUNT(*) FROM hoteis")
            if cursor.fetchone()[0] == 0:
                hoteis_padrao = [
                    (
                        "Grand Infinity Resort & Spa",
                        "Experimente o luxo incomparável em nosso resort 5 estrelas. Com quartos elegantes, spa de classe mundial e gastronomia excepcional, oferecemos uma experiência inesquecível no coração do Infinity Park.",
                        "Dentro do Parque",
                        "Av. Infinity Park, 1000 - Setor Central",
                        850.00,
                        4.8,
                        324,
                        "Luxury Resort",
                        "(11) 3000-1000",
                        "reservas@grandinfinity.com",
                        "www.grandinfinity.com",
                        "15:00",
                        "11:00",
                        "Check-in: 15:00 | Check-out: 11:00 | Cancelamento gratuito até 24h antes | Não fumante",
                        -23.5505,
                        -46.6333,
                        1
                    ),
                    (
                        "Infinity Grand Hotel",
                        "Hotel moderno e sofisticado localizado na entrada do parque. Oferece conforto excepcional com vista panorâmica e acesso direto às atrações principais.",
                        "Entrada do Parque",
                        "Av. Principal, 500 - Portaria Norte",
                        620.00,
                        4.6,
                        198,
                        "Business Hotel",
                        "(11) 3000-2000",
                        "contato@infinitygrand.com",
                        "www.infinitygrand.com",
                        "14:00",
                        "12:00",
                        "Check-in: 14:00 | Check-out: 12:00 | Política de cancelamento flexível | Quartos para não fumantes",
                        -23.5515,
                        -46.6343,
                        1
                    ),
                    (
                        "Park View Resort",
                        "Resort familiar com vista privilegiada para o parque. Ideal para famílias, oferece atividades para todas as idades e proximidade com as principais atrações.",
                        "Vista do Parque",
                        "Rua das Palmeiras, 200 - Setor Família",
                        429.00,
                        4.4,
                        156,
                        "Family Resort",
                        "(11) 3000-3000",
                        "reservas@parkview.com",
                        "www.parkviewresort.com",
                        "14:00",
                        "11:00",
                        "Check-in: 14:00 | Check-out: 11:00 | Crianças até 12 anos não pagam | Pet friendly",
                        -23.5525,
                        -46.6353,
                        1
                    ),
                    (
                        "Family Fun Suites",
                        "Suítes espaçosas perfeitas para famílias grandes. Ambiente descontraído com área kids, piscina infantil e programação especial para crianças.",
                        "Área Família",
                        "Av. das Crianças, 150 - Setor Kids",
                        549.00,
                        4.3,
                        89,
                        "Family Hotel",
                        "(11) 3000-4000",
                        "familia@funsuites.com",
                        "www.familyfunsuites.com",
                        "15:00",
                        "12:00",
                        "Check-in: 15:00 | Check-out: 12:00 | Berço gratuito | Área kids supervisionada",
                        -23.5535,
                        -46.6363,
                        1
                    ),
                    (
                        "Comfort Inn Express",
                        "Hotel econômico com excelente custo-benefício. Quartos confortáveis, café da manhã incluso e localização estratégica próxima ao transporte público.",
                        "Próximo ao Parque",
                        "Rua do Conforto, 80 - Distrito Turístico",
                        289.00,
                        4.1,
                        267,
                        "Budget Hotel",
                        "(11) 3000-5000",
                        "reservas@comfortexpress.com",
                        "www.comfortinnexpress.com",
                        "14:00",
                        "11:00",
                        "Check-in: 14:00 | Check-out: 11:00 | Café da manhã incluso | Shuttle gratuito",
                        -23.5545,
                        -46.6373,
                        1
                    )
                ]
                
                cursor.executemany("""
                    INSERT INTO hoteis (
                        nome, descricao, localizacao, endereco, preco_medio, avaliacao, 
                        total_avaliacoes, categoria, telefone, email, site, check_in, 
                        check_out, politicas, latitude, longitude, ativo
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, hoteis_padrao)
                
                # Inserir imagens dos hotéis
                imagens_hoteis = [
                    (1, "assets/images/hoteis/infinity_palace_resort.png", "Infinity Palace Resort & Spa", "principal", 1),
                    (2, "assets/images/hoteis/grand_infinity_resort.png", "Grand Infinity Resort & Spa", "principal", 1),
                    (3, "assets/images/hoteis/infinity_grand_hotel.png", "Infinity Grand Hotel", "principal", 1),
                    (4, "assets/images/hoteis/infinity_family_resort.png", "Infinity Family Resort", "principal", 1),
                    (5, "assets/images/hoteis/comfort_inn_express.png", "Comfort Inn Express", "principal", 1)
                ]
                
                cursor.executemany("""
                    INSERT INTO hotel_imagens (hotel_id, caminho_imagem, descricao, tipo, ordem)
                    VALUES (?, ?, ?, ?, ?)
                """, imagens_hoteis)
                
                # Inserir relacionamentos hotel-comodidades
                hotel_comodidades_rel = [
                    # Grand Infinity Resort & Spa (todas as comodidades)
                    (1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (1, 7), (1, 8), (1, 9), (1, 10), (1, 11), (1, 12), (1, 13), (1, 14), (1, 15),
                    # Infinity Grand Hotel (maioria das comodidades)
                    (2, 1), (2, 3), (2, 4), (2, 6), (2, 8), (2, 9), (2, 10), (2, 11), (2, 12), (2, 14), (2, 15),
                    # Park View Resort (comodidades familiares)
                    (3, 1), (3, 2), (3, 4), (3, 6), (3, 7), (3, 9), (3, 10), (3, 11), (3, 15),
                    # Family Fun Suites (foco em família)
                    (4, 1), (4, 2), (4, 6), (4, 7), (4, 9), (4, 10), (4, 11), (4, 15),
                    # Comfort Inn Express (básicas)
                    (5, 1), (5, 6), (5, 9), (5, 10), (5, 11), (5, 15)
                ]
                
                cursor.executemany("""
                    INSERT INTO hotel_comodidades (hotel_id, comodidade_id)
                    VALUES (?, ?)
                """, hotel_comodidades_rel)
                
                # Inserir tipos de quartos
                tipos_quartos_data = [
                    # Grand Infinity Resort & Spa
                    (1, "Quarto Deluxe", "Quarto elegante com vista para o jardim, cama king size e banheiro de mármore", 650.00, 2, 35.0, "Ar condicionado, TV 55', Frigobar, Cofre, Wi-Fi", "assets/images/rooms/deluxe.jpg"),
                    (1, "Suíte Executiva", "Suíte espaçosa com sala de estar separada e vista panorâmica", 950.00, 3, 55.0, "Sala de estar, Varanda, Banheira de hidromassagem, Butler service", "assets/images/rooms/suite_exec.jpg"),
                    (1, "Suíte Presidential", "A mais luxuosa acomodação com terraço privativo e serviços exclusivos", 1500.00, 4, 85.0, "Terraço privativo, Jacuzzi, Sala de jantar, Serviço de mordomo 24h", "assets/images/rooms/presidential.jpg"),
                    
                    # Infinity Grand Hotel
                    (2, "Quarto Standard", "Quarto confortável com todas as comodidades essenciais", 520.00, 2, 28.0, "Ar condicionado, TV 42', Frigobar, Wi-Fi", "assets/images/rooms/standard.jpg"),
                    (2, "Quarto Superior", "Quarto amplo com vista para a cidade e comodidades premium", 720.00, 2, 32.0, "Vista cidade, TV 50', Cofre, Roupões, Amenities premium", "assets/images/rooms/superior.jpg"),
                    
                    # Park View Resort
                    (3, "Quarto Família", "Quarto especialmente projetado para famílias com crianças", 380.00, 4, 40.0, "Beliche, Área de jogos, TV com canais infantis, Frigobar", "assets/images/rooms/familia.jpg"),
                    (3, "Suíte Vista Parque", "Suíte com vista privilegiada para o parque temático", 580.00, 3, 45.0, "Vista parque, Varanda, Sala de estar, Cozinha compacta", "assets/images/rooms/vista_parque.jpg"),
                    
                    # Family Fun Suites
                    (4, "Suíte Diversão", "Suíte temática com decoração lúdica para crianças", 450.00, 4, 50.0, "Decoração temática, Área de jogos, Cozinha, Sala de estar", "assets/images/rooms/diversao.jpg"),
                    (4, "Suíte Aventura", "Suíte com tema de aventura e comodidades especiais", 650.00, 6, 65.0, "Tema aventura, Beliche temático, Sala de jogos, Cozinha completa", "assets/images/rooms/aventura.jpg"),
                    
                    # Comfort Inn Express
                    (5, "Quarto Econômico", "Quarto simples e confortável com excelente custo-benefício", 220.00, 2, 22.0, "Ar condicionado, TV 32', Wi-Fi, Café da manhã incluso", "assets/images/rooms/economico.jpg"),
                    (5, "Quarto Twin", "Quarto com duas camas de solteiro, ideal para amigos", 250.00, 2, 24.0, "Duas camas solteiro, Ar condicionado, TV, Wi-Fi", "assets/images/rooms/twin.jpg")
                ]
                
                cursor.executemany("""
                    INSERT INTO tipos_quartos (hotel_id, nome, descricao, preco_diaria, capacidade, area_m2, comodidades_quarto, imagem_path)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, tipos_quartos_data)
                
                # Inserir avaliações
                avaliacoes_data = [
                    # Grand Infinity Resort & Spa
                    (1, "Ana Luiza", 5, "Estadia incrível! O hotel é luxuoso e o atendimento impecável. O spa é maravilhoso e a localização perfeita para visitar o parque."),
                    (1, "Ricardo Mendes", 5, "Superou todas as expectativas. Quartos espaçosos, comida excelente e staff muito atencioso. Voltarei com certeza!"),
                    (1, "Camila Santos", 4, "Hotel muito bom, mas o preço é um pouco salgado. A experiência vale a pena para ocasiões especiais."),
                    
                    # Infinity Grand Hotel
                    (2, "João Silva", 5, "Excelente hotel! Localização perfeita, quartos confortáveis e café da manhã delicioso."),
                    (2, "Maria Oliveira", 4, "Muito bom custo-benefício. Hotel moderno e bem localizado. Recomendo!"),
                    
                    # Park View Resort
                    (3, "Família Costa", 4, "Perfeito para famílias! As crianças adoraram a piscina e a vista do parque é linda."),
                    (3, "Pedro Santos", 4, "Bom hotel familiar. Funcionários muito simpáticos com as crianças."),
                    
                    # Family Fun Suites
                    (4, "Roberta Lima", 4, "As crianças ficaram encantadas com a decoração temática. Suítes espaçosas e bem equipadas."),
                    (4, "Carlos Ferreira", 5, "Melhor hotel para famílias na região! Meus filhos não queriam ir embora."),
                    
                    # Comfort Inn Express
                    (5, "Lucas Pereira", 4, "Ótimo custo-benefício! Hotel simples mas limpo e confortável."),
                    (5, "Sandra Alves", 4, "Recomendo para quem quer economizar sem abrir mão do conforto básico.")
                ]
                
                cursor.executemany("""
                    INSERT INTO hotel_avaliacoes (hotel_id, nome_usuario, nota, comentario)
                    VALUES (?, ?, ?, ?)
                """, avaliacoes_data)
            
            conn.commit()
            conn.close()
            print("✅ Tabelas do sistema de hotéis criadas com sucesso")
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao criar tabelas de hotéis: {e}")
            if 'conn' in locals():
                conn.close()
    
    @staticmethod
    def obter_hoteis(filtros=None):
        """Retorna lista de hotéis com filtros opcionais"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            query = """
                SELECT h.id, h.nome, h.descricao, h.localizacao, h.preco_medio, 
                       h.avaliacao, h.total_avaliacoes, h.categoria,
                       (SELECT caminho_imagem FROM hotel_imagens hi 
                        WHERE hi.hotel_id = h.id AND hi.ativo = 1 
                        ORDER BY hi.ordem LIMIT 1) as imagem_principal
                FROM hoteis h 
                WHERE h.ativo = 1
            """
            
            params = []
            
            if filtros:
                if filtros.get('pesquisa'):
                    query += " AND (h.nome LIKE ? OR h.localizacao LIKE ? OR h.descricao LIKE ?)"
                    pesquisa = f"%{filtros['pesquisa']}%"
                    params.extend([pesquisa, pesquisa, pesquisa])
                
                if filtros.get('preco_min'):
                    query += " AND h.preco_medio >= ?"
                    params.append(filtros['preco_min'])
                
                if filtros.get('preco_max'):
                    query += " AND h.preco_medio <= ?"
                    params.append(filtros['preco_max'])
                
                if filtros.get('avaliacao_min'):
                    query += " AND h.avaliacao >= ?"
                    params.append(filtros['avaliacao_min'])
                
                if filtros.get('localizacao'):
                    query += " AND h.localizacao LIKE ?"
                    params.append(f"%{filtros['localizacao']}%")
            
            query += " ORDER BY h.avaliacao DESC, h.preco_medio ASC"
            
            cursor.execute(query, params)
            
            hoteis = []
            for row in cursor.fetchall():
                hotel = {
                    'id': row[0],
                    'nome': row[1],
                    'descricao': row[2],
                    'localizacao': row[3],
                    'preco_medio': row[4],
                    'avaliacao': row[5],
                    'total_avaliacoes': row[6],
                    'categoria': row[7],
                    'imagem_principal': row[8] or 'assets/images/hotel_default.png'
                }
                hoteis.append(hotel)
            
            conn.close()
            return hoteis
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao obter hotéis: {e}")
            return []
    
    @staticmethod
    def obter_hotel_detalhes(hotel_id):
        """Retorna detalhes completos de um hotel"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            # Dados básicos do hotel
            cursor.execute("""
                SELECT * FROM hoteis WHERE id = ? AND ativo = 1
            """, (hotel_id,))
            
            hotel_row = cursor.fetchone()
            if not hotel_row:
                return None
            
            hotel = {
                'id': hotel_row[0],
                'nome': hotel_row[1],
                'descricao': hotel_row[2],
                'localizacao': hotel_row[3],
                'endereco': hotel_row[4],
                'preco_medio': hotel_row[5],
                'avaliacao': hotel_row[6],
                'total_avaliacoes': hotel_row[7],
                'categoria': hotel_row[8],
                'telefone': hotel_row[9],
                'email': hotel_row[10],
                'site': hotel_row[11],
                'check_in': hotel_row[12],
                'check_out': hotel_row[13],
                'politicas': hotel_row[14],
                'latitude': hotel_row[15],
                'longitude': hotel_row[16]
            }
            
            # Imagens do hotel
            cursor.execute("""
                SELECT caminho_imagem, descricao, tipo 
                FROM hotel_imagens 
                WHERE hotel_id = ? AND ativo = 1 
                ORDER BY ordem
            """, (hotel_id,))
            
            hotel['imagens'] = []
            for img_row in cursor.fetchall():
                hotel['imagens'].append({
                    'caminho': img_row[0],
                    'descricao': img_row[1],
                    'tipo': img_row[2]
                })
            
            # Comodidades do hotel
            cursor.execute("""
                SELECT c.nome, c.icone, c.categoria, c.descricao
                FROM comodidades c
                JOIN hotel_comodidades hc ON c.id = hc.comodidade_id
                WHERE hc.hotel_id = ? AND hc.disponivel = 1
                ORDER BY c.categoria, c.nome
            """, (hotel_id,))
            
            hotel['comodidades'] = []
            for com_row in cursor.fetchall():
                hotel['comodidades'].append({
                    'nome': com_row[0],
                    'icone': com_row[1],
                    'categoria': com_row[2],
                    'descricao': com_row[3]
                })
            
            # Avaliações do hotel
            cursor.execute("""
                SELECT nome_usuario, nota, comentario, data_avaliacao
                FROM hotel_avaliacoes
                WHERE hotel_id = ?
                ORDER BY data_avaliacao DESC
                LIMIT 10
            """, (hotel_id,))
            
            hotel['avaliacoes'] = []
            for av_row in cursor.fetchall():
                hotel['avaliacoes'].append({
                    'nome_usuario': av_row[0],
                    'nota': av_row[1],
                    'comentario': av_row[2],
                    'data': av_row[3]
                })
            
            # Tipos de quartos
            cursor.execute("""
                SELECT nome, descricao, preco_diaria, capacidade, area_m2, 
                       comodidades_quarto, imagem_path
                FROM tipos_quartos
                WHERE hotel_id = ? AND disponivel = 1
                ORDER BY preco_diaria
            """, (hotel_id,))
            
            hotel['tipos_quartos'] = []
            for quarto_row in cursor.fetchall():
                hotel['tipos_quartos'].append({
                    'nome': quarto_row[0],
                    'descricao': quarto_row[1],
                    'preco_diaria': quarto_row[2],
                    'capacidade': quarto_row[3],
                    'area_m2': quarto_row[4],
                    'comodidades': quarto_row[5],
                    'imagem': quarto_row[6]
                })
            
            conn.close()
            return hotel
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao obter detalhes do hotel: {e}")
            return None


# Inicializar as tabelas quando o módulo for importado
DatabaseHoteis.inicializar_tabelas()


class ListaHoteisScreen(MDScreen):
    """Tela de lista de hotéis com filtros e pesquisa"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.hoteis_data = []
        self.filtros_ativos = {}
        self.pesquisa_visivel = False
    
    def on_enter(self, *args):
        """Carrega os hotéis quando a tela é exibida"""
        from kivy.clock import Clock
        # Aguardar um pouco mais para garantir que a interface esteja pronta
        Clock.schedule_once(lambda dt: self.carregar_hoteis(), 0.5)
    
    def carregar_hoteis(self):
        """Carrega e exibe os hotéis disponíveis"""
        try:
            # Verificar se a tela está pronta
            if not hasattr(self, 'ids') or not self.ids:
                print("⏳ Tela não está pronta, reagendando...")
                from kivy.clock import Clock
                Clock.schedule_once(lambda dt: self.carregar_hoteis(), 0.5)
                return
            
            if 'container_hoteis' not in self.ids:
                print("⏳ Container não encontrado, reagendando...")
                from kivy.clock import Clock
                Clock.schedule_once(lambda dt: self.carregar_hoteis(), 0.5)
                return
            
            self.hoteis_data = DatabaseHoteis.obter_hoteis(self.filtros_ativos)
            print(f"📋 Carregados {len(self.hoteis_data)} hotéis")
            
            container = self.ids.container_hoteis
            container.clear_widgets()
            
            if self.hoteis_data:
                for hotel in self.hoteis_data:
                    try:
                        card = self.criar_card_hotel(hotel)
                        container.add_widget(card)
                    except Exception as e:
                        print(f"❌ Erro ao criar card do hotel {hotel.get('nome', 'N/A')}: {e}")
                        continue
                print(f"✅ {len(self.hoteis_data)} cards de hotéis adicionados com sucesso")
            else:
                # Adicionar mensagem se não houver hotéis
                no_data_label = MDLabel(
                    text="Nenhum hotel encontrado com os filtros selecionados",
                    theme_text_color="Secondary",
                    halign="center",
                    size_hint_y=None,
                    height=dp(100)
                )
                container.add_widget(no_data_label)
                print("ℹ️ Nenhum hotel encontrado")
                
        except Exception as e:
            print(f"❌ Erro ao carregar hotéis: {e}")
            import traceback
            traceback.print_exc()
    
    def criar_card_hotel(self, hotel):
        """Cria um card para exibir um hotel"""
        try:
            from kivymd.uix.card import MDCard
            from kivymd.uix.boxlayout import MDBoxLayout
            from kivymd.uix.label import MDLabel
            from kivymd.uix.button import MDRaisedButton
            from kivy.metrics import dp
            
            # Card principal
            card = MDCard(
                size_hint_y=None,
                height=dp(200),
                elevation=3,
                radius=[15, 15, 15, 15],
                md_bg_color=[1, 1, 1, 1],
                on_release=lambda x: self.abrir_detalhes_hotel(hotel['id'])
            )
            
            # Layout principal
            main_layout = MDBoxLayout(
                orientation="vertical",
                padding=[dp(15), dp(15), dp(15), dp(15)],
                spacing=dp(10)
            )
            
            # Nome do hotel
            nome_label = MDLabel(
                text=hotel.get('nome', 'Hotel'),
                font_size=dp(18),
                bold=True,
                theme_text_color="Primary",
                size_hint_y=None,
                height=dp(30)
            )
            main_layout.add_widget(nome_label)
            
            # Localização
            loc_label = MDLabel(
                text=f"📍 {hotel.get('localizacao', 'Localização')}",
                font_size=dp(14),
                theme_text_color="Secondary",
                size_hint_y=None,
                height=dp(25)
            )
            main_layout.add_widget(loc_label)
            
            # Avaliação
            avaliacao_label = MDLabel(
                text=f"⭐ {hotel.get('avaliacao', 0):.1f} ({hotel.get('total_avaliacoes', 0)} avaliações)",
                font_size=dp(14),
                theme_text_color="Secondary",
                size_hint_y=None,
                height=dp(25)
            )
            main_layout.add_widget(avaliacao_label)
            
            # Layout do preço e botão
            bottom_layout = MDBoxLayout(
                orientation="horizontal",
                size_hint_y=None,
                height=dp(50),
                spacing=dp(10)
            )
            
            # Preço
            preco_layout = MDBoxLayout(
                orientation="vertical",
                size_hint_x=0.6
            )
            
            preco_label = MDLabel(
                text=f"R$ {hotel.get('preco_medio', 0):.0f}",
                font_size=dp(20),
                bold=True,
                color=[1, 0.4, 0.1, 1],
                size_hint_y=None,
                height=dp(30)
            )
            preco_layout.add_widget(preco_label)
            
            por_noite_label = MDLabel(
                text="por noite",
                font_size=dp(12),
                theme_text_color="Secondary",
                size_hint_y=None,
                height=dp(20)
            )
            preco_layout.add_widget(por_noite_label)
            
            bottom_layout.add_widget(preco_layout)
            
            # Botão reservar
            btn_reservar = MDRaisedButton(
                text="Ver Detalhes",
                md_bg_color=[0.13, 0.45, 0.85, 1],
                theme_text_color="Custom",
                text_color=[1, 1, 1, 1],
                size_hint_x=0.4,
                size_hint_y=None,
                height=dp(40),
                on_release=lambda x: self.abrir_detalhes_hotel(hotel['id'])
            )
            bottom_layout.add_widget(btn_reservar)
            
            main_layout.add_widget(bottom_layout)
            card.add_widget(main_layout)
            
            return card
            
        except Exception as e:
            print(f"❌ Erro ao criar card do hotel: {e}")
            # Retornar um card simples em caso de erro
            from kivymd.uix.card import MDCard
            from kivymd.uix.label import MDLabel
            from kivy.metrics import dp
            
            card_erro = MDCard(
                size_hint_y=None,
                height=dp(100),
                md_bg_color=[0.9, 0.9, 0.9, 1]
            )
            
            label_erro = MDLabel(
                text=f"Erro ao carregar hotel: {hotel.get('nome', 'N/A')}",
                halign="center",
                theme_text_color="Secondary"
            )
            
            card_erro.add_widget(label_erro)
            return card_erro
    
    def toggle_pesquisa(self):
        """Mostra/esconde a seção de pesquisa"""
        from kivy.animation import Animation
        
        card_pesquisa = self.ids.card_pesquisa
        
        if not self.pesquisa_visivel:
            # Mostrar pesquisa
            anim = Animation(height=dp(120), opacity=1, duration=0.3)
            anim.start(card_pesquisa)
            self.pesquisa_visivel = True
        else:
            # Esconder pesquisa
            anim = Animation(height=0, opacity=0, duration=0.3)
            anim.start(card_pesquisa)
            self.pesquisa_visivel = False
    
    def pesquisar_hoteis(self, texto):
        """Pesquisa hotéis por texto"""
        if texto.strip():
            self.filtros_ativos['pesquisa'] = texto.strip()
        else:
            self.filtros_ativos.pop('pesquisa', None)
        
        # Recarregar hotéis com filtro
        from kivy.clock import Clock
        Clock.schedule_once(lambda dt: self.carregar_hoteis(), 0.3)
    
    def filtrar_por_categoria(self, categoria):
        """Filtra hotéis por categoria"""
        # Resetar seleção dos chips
        chips = ['chip_todos', 'chip_luxury', 'chip_familia', 'chip_economico']
        for chip_id in chips:
            if chip_id in self.ids:
                self.ids[chip_id].selected = False
        
        # Selecionar chip atual
        chip_map = {
            'todos': 'chip_todos',
            'luxury': 'chip_luxury',
            'familia': 'chip_familia',
            'economico': 'chip_economico'
        }
        
        if chip_map[categoria] in self.ids:
            self.ids[chip_map[categoria]].selected = True
        
        # Aplicar filtro
        if categoria == 'todos':
            self.filtros_ativos.pop('categoria', None)
        else:
            categoria_map = {
                'luxury': 'Luxury',
                'familia': 'Family',
                'economico': 'Budget'
            }
            self.filtros_ativos['categoria'] = categoria_map.get(categoria, categoria)
        
        self.carregar_hoteis()
    
    def buscar_hoteis(self):
        """Executa busca com filtros atuais"""
        self.carregar_hoteis()
    
    def abrir_detalhes_hotel(self, hotel_id):
        """Abre a tela de detalhes do hotel"""
        from kivymd.app import MDApp
        app = MDApp.get_running_app()
        app.hotel_selecionado_id = hotel_id
        self.manager.current = "detalhes_hotel"
    
    def voltar(self):
        """Volta para a tela anterior"""
        self.manager.current = "principal"
    
    def on_pre_enter(self, *args):
        """Chamado antes da tela ser exibida"""
        print("🔄 Preparando tela de hotéis...")
        # Garantir que os dados estejam carregados
        if not self.hoteis_data:
            from kivy.clock import Clock
            Clock.schedule_once(lambda dt: self.carregar_hoteis(), 0.2)


class DetalhesHotelScreen(MDScreen):
    """Tela de detalhes completos do hotel"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.hotel = None
        self.imagem_atual = 0
    
    def on_enter(self, *args):
        """Carrega os detalhes quando a tela é exibida"""
        from kivymd.app import MDApp
        app = MDApp.get_running_app()
        if hasattr(app, 'hotel_selecionado_id'):
            hotel_id = app.hotel_selecionado_id
            self.carregar_detalhes_hotel(hotel_id)
    
    def carregar_detalhes_hotel(self, hotel_id):
        """Carrega os detalhes completos do hotel"""
        try:
            self.hotel = DatabaseHoteis.obter_hotel_detalhes(hotel_id)
            
            if not self.hotel:
                print("❌ Hotel não encontrado")
                return
            
            # Atualizar informações básicas
            self.ids.nome_hotel.text = self.hotel['nome']
            self.ids.localizacao_hotel.text = f"📍 {self.hotel['localizacao']}"
            self.ids.preco_hotel.text = f"R$ {self.hotel['preco_medio']:.0f}/noite"
            self.ids.descricao_hotel.text = self.hotel['descricao']
            self.ids.endereco_hotel.text = self.hotel['endereco']
            
            # Carregar imagem principal
            if self.hotel.get('imagens'):
                self.ids.imagem_principal.source = self.hotel['imagens'][0]['caminho']
            
            # Carregar comodidades
            self.carregar_comodidades()
            
            # Carregar tipos de quartos
            self.carregar_tipos_quartos()
            

            
            print(f"✅ Detalhes do hotel '{self.hotel['nome']}' carregados")
            
        except Exception as e:
            print(f"❌ Erro ao carregar detalhes do hotel: {e}")
            import traceback
            traceback.print_exc()
    
    def carregar_comodidades(self):
        """Carrega as comodidades principais do hotel - versão minimalista"""
        try:
            container = self.ids.grid_comodidades
            container.clear_widgets()
            
            comodidades = self.hotel.get('comodidades', [])
            
            # Mostrar até 4 comodidades como texto simples
            for comodidade in comodidades[:4]:
                label = MDLabel(
                    text=f"• {comodidade['nome']}",
                    font_size=dp(14),
                    theme_text_color="Primary",
                    size_hint_y=None,
                    height=dp(20)
                )
                container.add_widget(label)
            
            # Ajustar altura
            container.height = dp(20 * min(len(comodidades), 4))
                
        except Exception as e:
            print(f"❌ Erro ao carregar comodidades: {e}")
    
    def carregar_tipos_quartos(self):
        """Carrega os tipos de quartos disponíveis - versão minimalista"""
        try:
            container = self.ids.container_quartos
            container.clear_widgets()
            
            tipos_quartos = self.hotel.get('tipos_quartos', [])
            
            if not tipos_quartos:
                label = MDLabel(
                    text="Informações de quartos não disponíveis.",
                    font_size=dp(14),
                    theme_text_color="Secondary",
                    size_hint_y=None,
                    height=dp(24)
                )
                container.add_widget(label)
                return
            
            # Mostrar quartos de forma simples
            for quarto in tipos_quartos:
                quarto_layout = MDBoxLayout(
                    orientation="horizontal",
                    size_hint_y=None,
                    height=dp(40),
                    spacing=dp(12)
                )
                
                # Info do quarto
                info_layout = MDBoxLayout(
                    orientation="vertical",
                    size_hint_x=0.7
                )
                
                nome_label = MDLabel(
                    text=quarto['nome'],
                    font_size=dp(16),
                    bold=True,
                    size_hint_y=None,
                    height=dp(20)
                )
                info_layout.add_widget(nome_label)
                
                capacidade_label = MDLabel(
                    text=f"👥 {quarto['capacidade']} pessoas",
                    font_size=dp(12),
                    theme_text_color="Secondary",
                    size_hint_y=None,
                    height=dp(20)
                )
                info_layout.add_widget(capacidade_label)
                
                quarto_layout.add_widget(info_layout)
                
                # Preço
                preco_label = MDLabel(
                    text=f"R$ {quarto['preco_diaria']:.0f}",
                    font_size=dp(18),
                    bold=True,
                    theme_text_color="Custom",
                    text_color=[0.1, 0.6, 0.2, 1],
                    halign="right",
                    size_hint_x=0.3
                )
                quarto_layout.add_widget(preco_label)
                
                container.add_widget(quarto_layout)
                
        except Exception as e:
            print(f"❌ Erro ao carregar tipos de quartos: {e}")
    

    
    def reservar_hotel(self):
        """Inicia processo de reserva do hotel"""
        if not self.hotel:
            return
        
        # Armazenar dados do hotel selecionado
        from kivymd.app import MDApp
        app = MDApp.get_running_app()
        app.hotel_selecionado = self.hotel
        
        self.manager.current = "reserva_hotel"
    
    def voltar(self):
        """Volta para a tela anterior"""
        try:
            # Tentar voltar para lista de hotéis primeiro
            if self.manager.has_screen("lista_hoteis"):
                self.manager.current = "lista_hoteis"
            # Se não existir, tentar voltar para a tela principal
            elif self.manager.has_screen("principal"):
                self.manager.current = "principal"
            # Como último recurso, tentar voltar para home
            elif self.manager.has_screen("home"):
                self.manager.current = "home"
            else:
                print("❌ Nenhuma tela de destino encontrada para voltar")
        except Exception as e:
            print(f"❌ Erro ao voltar: {e}")
    
    def ir_para_reserva(self):
        """Navega para a tela de reserva"""
        self.reservar_hotel()
    
    def ligar_hotel(self):
        """Abre o discador para ligar para o hotel"""
        if not self.hotel:
            return
        
        telefone = self.hotel.get('telefone', '')
        if telefone:
            try:
                # No Android, isso abriria o discador
                from kivy.utils import platform
                if platform == 'android':
                    from jnius import autoclass
                    Intent = autoclass('android.content.Intent')
                    Uri = autoclass('android.net.Uri')
                    PythonActivity = autoclass('org.kivy.android.PythonActivity')
                    
                    intent = Intent(Intent.ACTION_DIAL)
                    intent.setData(Uri.parse(f"tel:{telefone}"))
                    PythonActivity.mActivity.startActivity(intent)
                else:
                    # Em desktop, mostrar o número
                    print(f"📞 Telefone do hotel: {telefone}")
                    from kivymd.uix.snackbar import Snackbar
                    Snackbar(text=f"Telefone: {telefone}").open()
            except Exception as e:
                print(f"❌ Erro ao tentar ligar: {e}")
                from kivymd.uix.snackbar import Snackbar
                Snackbar(text=f"Telefone: {telefone}").open()
        else:
            from kivymd.uix.snackbar import Snackbar
            Snackbar(text="Telefone não disponível").open()
    
    def ver_localizacao(self):
        """Abre o mapa com a localização do hotel"""
        if not self.hotel:
            return
        
        try:
            # Tentar abrir no Google Maps
            latitude = self.hotel.get('latitude')
            longitude = self.hotel.get('longitude')
            
            if latitude and longitude:
                from kivy.utils import platform
                if platform == 'android':
                    from jnius import autoclass
                    Intent = autoclass('android.content.Intent')
                    Uri = autoclass('android.net.Uri')
                    PythonActivity = autoclass('org.kivy.android.PythonActivity')
                    
                    # Abrir no Google Maps
                    uri = f"geo:{latitude},{longitude}?q={latitude},{longitude}({self.hotel['nome']})"
                    intent = Intent(Intent.ACTION_VIEW)
                    intent.setData(Uri.parse(uri))
                    PythonActivity.mActivity.startActivity(intent)
                else:
                    # Em desktop, mostrar as coordenadas
                    endereco = self.hotel.get('endereco', 'Endereço não disponível')
                    print(f"📍 Localização: {endereco}")
                    print(f"🗺️ Coordenadas: {latitude}, {longitude}")
                    from kivymd.uix.snackbar import Snackbar
                    Snackbar(text=f"📍 {endereco}").open()
            else:
                endereco = self.hotel.get('endereco', 'Localização não disponível')
                from kivymd.uix.snackbar import Snackbar
                Snackbar(text=f"📍 {endereco}").open()
                
        except Exception as e:
            print(f"❌ Erro ao abrir localização: {e}")
            endereco = self.hotel.get('endereco', 'Localização não disponível')
            from kivymd.uix.snackbar import Snackbar
            Snackbar(text=f"📍 {endereco}").open()


class ReservaHotelScreen(MDScreen):
    """Tela de reserva de hotel"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.hotel = None
        self.data_checkin = None
        self.data_checkout = None
        self.num_hospedes = 2
        self.tipo_quarto_selecionado = None
        self.valor_total = 0
    
    def on_enter(self, *args):
        """Carrega os dados quando a tela é exibida"""
        from kivymd.app import MDApp
        app = MDApp.get_running_app()
        if hasattr(app, 'hotel_selecionado'):
            self.hotel = app.hotel_selecionado
            self.carregar_dados_hotel()
    
    def carregar_dados_hotel(self):
        """Carrega os dados do hotel na interface"""
        if not self.hotel:
            return
        
        # Verificar se os IDs existem antes de acessá-los
        if not hasattr(self, 'ids'):
            print("❌ IDs não disponíveis ainda, tentando novamente...")
            from kivy.clock import Clock
            Clock.schedule_once(lambda dt: self.carregar_dados_hotel(), 0.1)
            return
        
        # Atualizar informações básicas
        if 'nome_hotel' in self.ids:
            self.ids.nome_hotel.text = self.hotel['nome']
        if 'localizacao_hotel' in self.ids:
            self.ids.localizacao_hotel.text = self.hotel['localizacao']
        
        # Carregar tipos de quartos
        self.carregar_tipos_quartos()
        
        # Definir datas padrão (hoje + 1 dia para check-in, +2 para check-out)
        import datetime
        hoje = datetime.date.today()
        self.data_checkin = hoje + datetime.timedelta(days=1)
        self.data_checkout = hoje + datetime.timedelta(days=2)
        
        # Atualizar datas na interface se os IDs existirem
        if 'data_checkin' in self.ids:
            self.ids.data_checkin.text = self.data_checkin.strftime("%d/%m/%Y")
        if 'data_checkout' in self.ids:
            self.ids.data_checkout.text = self.data_checkout.strftime("%d/%m/%Y")
        
        # Atualizar número de hóspedes se o ID existir
        if 'num_hospedes' in self.ids:
            self.ids.num_hospedes.text = str(self.num_hospedes)
    
    def carregar_tipos_quartos(self):
        """Carrega os tipos de quartos disponíveis"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT nome, descricao, preco_diaria, capacidade
                FROM tipos_quartos 
                WHERE hotel_id = ?
                ORDER BY preco_diaria ASC
            """, (self.hotel['id'],))
            
            quartos = cursor.fetchall()
            conn.close()
            
            if hasattr(self, 'ids') and 'container_quartos' in self.ids:
                container = self.ids.container_quartos
                container.clear_widgets()
                
                for quarto in quartos:
                    card = self.criar_card_quarto({
                        'nome': quarto[0],
                        'descricao': quarto[1],
                        'preco_diaria': quarto[2],
                        'capacidade': quarto[3]
                    })
                    container.add_widget(card)
                    
                    # Selecionar o primeiro quarto por padrão
                    if not self.tipo_quarto_selecionado:
                        self.tipo_quarto_selecionado = {
                            'nome': quarto[0],
                            'preco_diaria': quarto[2]
                        }
                
                self.calcular_total()
                
        except Exception as e:
            print(f"❌ Erro ao carregar tipos de quartos: {e}")
    
    def criar_card_quarto(self, quarto):
        """Cria um card para exibir um tipo de quarto"""
        from kivymd.uix.card import MDCard
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.label import MDLabel
        from kivymd.uix.button import MDFlatButton
        from kivy.metrics import dp
        
        card = MDCard(
            size_hint_y=None,
            height=dp(120),
            elevation=2,
            radius=[10, 10, 10, 10],
            md_bg_color=[1, 1, 1, 1]
        )
        
        layout = MDBoxLayout(
            orientation="vertical",
            padding=[dp(15), dp(10), dp(15), dp(10)],
            spacing=dp(8)
        )
        
        # Nome do quarto
        nome_label = MDLabel(
            text=quarto['nome'],
            font_size=dp(16),
            bold=True,
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(25)
        )
        layout.add_widget(nome_label)
        
        # Descrição
        desc_label = MDLabel(
            text=quarto['descricao'],
            font_size=dp(12),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(30)
        )
        layout.add_widget(desc_label)
        
        # Preço e botão
        bottom_layout = MDBoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(35)
        )
        
        preco_label = MDLabel(
            text=f"R$ {quarto['preco_diaria']:.2f}/noite",
            font_size=dp(14),
            bold=True,
            color=[0.2, 0.7, 0.3, 1],
            size_hint_x=0.6
        )
        bottom_layout.add_widget(preco_label)
        
        btn_selecionar = MDFlatButton(
            text="Selecionar",
            md_bg_color=[0.13, 0.45, 0.85, 1],
            text_color=[1, 1, 1, 1],
            size_hint_x=0.4,
            size_hint_y=None,
            height=dp(30),
            on_release=lambda x, q=quarto: self.selecionar_quarto(q)
        )
        bottom_layout.add_widget(btn_selecionar)
        
        layout.add_widget(bottom_layout)
        card.add_widget(layout)
        
        return card
    
    def selecionar_quarto(self, quarto):
        """Seleciona um tipo de quarto"""
        self.tipo_quarto_selecionado = quarto
        self.calcular_total()
        
        # Atualizar interface para mostrar seleção
        self.ids.quarto_selecionado.text = f"Selecionado: {quarto['nome']}"
    
    def alterar_hospedes(self, incremento):
        """Altera o número de hóspedes"""
        novo_num = self.num_hospedes + incremento
        if 1 <= novo_num <= 10:  # Limite entre 1 e 10 hóspedes
            self.num_hospedes = novo_num
            self.ids.num_hospedes.text = str(self.num_hospedes)
            self.calcular_total()
    
    def calcular_total(self):
        """Calcula o valor total da reserva"""
        if not self.tipo_quarto_selecionado or not self.data_checkin or not self.data_checkout:
            return
        
        # Calcular número de noites
        delta = self.data_checkout - self.data_checkin
        num_noites = delta.days
        
        if num_noites <= 0:
            return
        
        # Calcular valores
        valor_diarias = self.tipo_quarto_selecionado['preco_diaria'] * num_noites
        taxa_servico = valor_diarias * 0.1  # 10% de taxa
        self.valor_total = valor_diarias + taxa_servico
        
        # Atualizar interface
        self.ids.num_noites.text = f"{num_noites} noite{'s' if num_noites > 1 else ''}"
        self.ids.valor_diarias.text = f"R$ {valor_diarias:.2f}"
        self.ids.taxa_servico.text = f"R$ {taxa_servico:.2f}"
        self.ids.valor_total.text = f"R$ {self.valor_total:.2f}"
    
    def finalizar_reserva(self):
        """Vai para a tela de pagamento da reserva"""
        if not self.tipo_quarto_selecionado:
            print("❌ Nenhum quarto selecionado")
            return
        
        # Armazenar dados da reserva
        from kivymd.app import MDApp
        app = MDApp.get_running_app()
        app.reserva_atual = {
            'hotel': self.hotel,
            'quarto': self.tipo_quarto_selecionado,
            'data_checkin': self.data_checkin,
            'data_checkout': self.data_checkout,
            'num_hospedes': self.num_hospedes,
            'valor_total': self.valor_total,
            'num_noites': (self.data_checkout - self.data_checkin).days
        }
        
        self.manager.current = "pagamento_hotel"
    
    def voltar(self):
        """Volta para os detalhes do hotel"""
        self.manager.current = "detalhes_hotel"


class PagamentoHotelScreen(MDScreen):
    """Tela de pagamento da reserva de hotel"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.reserva = None
        self.metodo_selecionado = "cartao"
        self.cvv_visivel = False
    
    def on_enter(self, *args):
        """Carrega os dados quando a tela é exibida"""
        from kivymd.app import MDApp
        app = MDApp.get_running_app()
        if hasattr(app, 'reserva_atual'):
            self.reserva = app.reserva_atual
            self.carregar_resumo()
    
    def carregar_resumo(self):
        """Carrega o resumo da reserva"""
        if not self.reserva:
            # Dados de exemplo se não houver reserva
            self.ids.nome_hotel_resumo.text = "Grand Infinity Resort & Spa"
            self.ids.datas_resumo.text = "15/12 - 17/12"
            self.ids.hospedes_resumo.text = "2 hóspedes"
            self.ids.valor_total_resumo.text = "R$ 850,00"
            return
        
        hotel = self.reserva['hotel']
        
        self.ids.nome_hotel_resumo.text = hotel['nome']
        self.ids.datas_resumo.text = f"{self.reserva['data_checkin'].strftime('%d/%m')} - {self.reserva['data_checkout'].strftime('%d/%m')}"
        self.ids.hospedes_resumo.text = f"{self.reserva['num_hospedes']} hóspede{'s' if self.reserva['num_hospedes'] > 1 else ''}"
        self.ids.valor_total_resumo.text = f"R$ {self.reserva['valor_total']:.2f}"
    
    def selecionar_metodo(self, metodo):
        """Seleciona o método de pagamento com animação"""
        self.metodo_selecionado = metodo
        
        # Resetar cores dos botões
        self.ids.btn_cartao.md_bg_color = [0.9, 0.9, 0.9, 1]
        self.ids.btn_cartao.text_color = [0.5, 0.5, 0.5, 1]
        self.ids.btn_pix.md_bg_color = [0.9, 0.9, 0.9, 1]
        self.ids.btn_pix.text_color = [0.5, 0.5, 0.5, 1]
        
        # Destacar botão selecionado com animação
        from kivy.animation import Animation
        
        if metodo == "cartao":
            # Animar botão do cartão
            anim = Animation(md_bg_color=[0.1, 0.6, 0.2, 1], duration=0.2)
            anim.start(self.ids.btn_cartao)
            self.ids.btn_cartao.text_color = [1, 1, 1, 1]
            
            # Mostrar formulário do cartão com animação
            anim_form = Animation(opacity=1, duration=0.3)
            anim_form.start(self.ids.form_cartao)
            self.ids.form_cartao.disabled = False
            
        elif metodo == "pix":
            # Animar botão do PIX
            anim = Animation(md_bg_color=[0.1, 0.6, 0.2, 1], duration=0.2)
            anim.start(self.ids.btn_pix)
            self.ids.btn_pix.text_color = [1, 1, 1, 1]
            
            # Esconder formulário do cartão com animação
            anim_form = Animation(opacity=0.3, duration=0.3)
            anim_form.start(self.ids.form_cartao)
            self.ids.form_cartao.disabled = True
    
    def toggle_cvv_visibility(self):
        """Alterna a visibilidade do CVV com animação"""
        from kivy.animation import Animation
        
        cvv_field = self.ids.cvv_cartao
        btn_ver = self.ids.btn_ver_cvv
        
        # Animação de rotação do ícone
        if self.cvv_visivel:
            # Esconder CVV
            cvv_field.password = True
            btn_ver.icon = "eye-off"
            # Animação de rotação
            anim = Animation(icon_color=[0.5, 0.5, 0.5, 1], duration=0.2)
            anim.start(btn_ver)
            self.cvv_visivel = False
        else:
            # Mostrar CVV
            cvv_field.password = False
            btn_ver.icon = "eye"
            # Animação de rotação e mudança de cor
            anim = Animation(icon_color=[0.1, 0.6, 0.2, 1], duration=0.2)
            anim.start(btn_ver)
            self.cvv_visivel = True
        
        # Animação de "pulse" no campo CVV
        pulse_anim = Animation(size_hint_x=1.05, duration=0.1) + Animation(size_hint_x=1.0, duration=0.1)
        pulse_anim.start(cvv_field)
    
    def validar_formulario(self):
        """Valida os dados do formulário"""
        erros = []
        
        # Validar dados do hóspede
        if not self.ids.nome_hospede.text.strip():
            erros.append("Nome do hóspede é obrigatório")
        
        if not self.ids.email_hospede.text.strip():
            erros.append("E-mail é obrigatório")
        elif "@" not in self.ids.email_hospede.text:
            erros.append("E-mail inválido")
        
        if not self.ids.cpf_hospede.text.strip():
            erros.append("CPF é obrigatório")
        
        # Validar dados do cartão se método for cartão
        if self.metodo_selecionado == "cartao":
            if not self.ids.numero_cartao.text.strip():
                erros.append("Número do cartão é obrigatório")
            
            if not self.ids.nome_cartao.text.strip():
                erros.append("Nome no cartão é obrigatório")
            
            if not self.ids.validade_cartao.text.strip():
                erros.append("Validade do cartão é obrigatória")
            
            if not self.ids.cvv_cartao.text.strip():
                erros.append("CVV é obrigatório")
        
        return erros
    
    def processar_pagamento(self):
        """Processa o pagamento da reserva"""
        erros = self.validar_formulario()
        
        if erros:
            from kivymd.uix.snackbar import Snackbar
            Snackbar(text=erros[0]).open()
            return
        
        try:
            # Simular processamento
            from kivymd.uix.snackbar import Snackbar
            Snackbar(text="Processando pagamento...").open()
            
            # Aqui seria a integração com gateway de pagamento
            # Por enquanto, vamos simular sucesso
            
            # Navegar para confirmação
            self.manager.current = "confirmacao_reserva"
            
        except Exception as e:
            from kivymd.uix.snackbar import Snackbar
            Snackbar(text=f"Erro ao processar pagamento: {e}").open()
    
    def voltar(self):
        """Volta para a tela anterior"""
        try:
            if self.manager.has_screen("reserva_hotel"):
                self.manager.current = "reserva_hotel"
            elif self.manager.has_screen("detalhes_hotel"):
                self.manager.current = "detalhes_hotel"
            else:
                self.manager.current = "principal"
        except Exception as e:
            print(f"❌ Erro ao voltar: {e}")
    
    # Métodos de navegação do bottom menu
    def ir_para_principal(self):
        """Navega para a tela principal"""
        try:
            if self.manager.has_screen("principal"):
                self.manager.current = "principal"
            else:
                print("❌ Tela principal não encontrada")
        except Exception as e:
            print(f"❌ Erro ao ir para principal: {e}")

    def ir_para_mapa(self):
        """Navega para o mapa"""
        try:
            if self.manager.has_screen("mapa"):
                self.manager.current = "mapa"
            else:
                print("❌ Tela do mapa não encontrada")
        except Exception as e:
            print(f"❌ Erro ao ir para mapa: {e}")

    def ir_para_ingressos(self):
        """Navega para ingressos"""
        try:
            if self.manager.has_screen("ingressos"):
                self.manager.current = "ingressos"
            else:
                print("❌ Tela de ingressos não encontrada")
        except Exception as e:
            print(f"❌ Erro ao ir para ingressos: {e}")

    def ir_para_minha_conta(self):
        """Navega para minha conta"""
        try:
            if self.manager.has_screen("minha_conta"):
                self.manager.current = "minha_conta"
            else:
                print("❌ Tela minha conta não encontrada")
        except Exception as e:
            print(f"❌ Erro ao ir para minha conta: {e}")


class ConfirmacaoReservaScreen(MDScreen):
    """Tela de confirmação de reserva bem-sucedida"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.reserva = None
    
    def on_enter(self, *args):
        """Carrega os dados da reserva quando a tela é exibida"""
        from kivymd.app import MDApp
        app = MDApp.get_running_app()
        if hasattr(app, 'reserva_finalizada'):
            self.reserva = app.reserva_finalizada
            self.carregar_dados_reserva()
        else:
            # Dados de exemplo se não houver reserva
            self.carregar_dados_exemplo()
    
    def carregar_dados_reserva(self):
        """Carrega os dados da reserva na interface"""
        if not self.reserva:
            return
            
        import random
        import string
        
        # Gerar código de reserva
        codigo = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        self.ids.codigo_reserva.text = f"Código: #{codigo}"
        
        self.ids.nome_hotel_confirmacao.text = self.reserva['hotel']['nome']
        self.ids.datas_confirmacao.text = f"{self.reserva['data_checkin'].strftime('%d/%m/%Y')} - {self.reserva['data_checkout'].strftime('%d/%m/%Y')}"
        self.ids.hospedes_confirmacao.text = f"{self.reserva['num_hospedes']} hóspede{'s' if self.reserva['num_hospedes'] > 1 else ''}"
        self.ids.valor_total_confirmacao.text = f"Total: R$ {self.reserva['valor_total']:.2f}"
    
    def carregar_dados_exemplo(self):
        """Carrega dados de exemplo"""
        self.ids.codigo_reserva.text = "Código: #RES12345"
        self.ids.nome_hotel_confirmacao.text = "Grand Infinity Resort & Spa"
        self.ids.datas_confirmacao.text = "15/12/2024 - 17/12/2024"
        self.ids.hospedes_confirmacao.text = "2 hóspedes"
        self.ids.valor_total_confirmacao.text = "Total: R$ 850,00"
    
    def ir_para_home(self):
        """Volta para a tela principal"""
        try:
            if self.manager.has_screen("principal"):
                self.manager.current = "principal"
            elif self.manager.has_screen("home"):
                self.manager.current = "home"
            else:
                print("❌ Tela principal não encontrada")
        except Exception as e:
            print(f"❌ Erro ao ir para home: {e}")
    
    def ver_reservas(self):
        """Navega para a tela de reservas do usuário"""
        # Por enquanto, volta para o início
        self.ir_para_home()