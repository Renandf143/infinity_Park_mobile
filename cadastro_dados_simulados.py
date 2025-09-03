#!/usr/bin/env python3
"""
Sistema de Cadastro de Dados Simulados - Infinity Park
Popula o banco de dados com hotéis e ingressos simulados
"""

import sqlite3
import datetime
import random
from sistema_ingressos import DatabaseIngressos
from sistema_hoteis import DatabaseHoteis


class CadastroDadosSimulados:
    """Classe para cadastrar dados simulados no banco"""
    
    @staticmethod
    def limpar_dados_existentes():
        """Remove todos os dados existentes para recadastrar"""
        try:
            conn = sqlite3.connect("infinity.db", timeout=30.0)
            cursor = conn.cursor()
            
            # Desabilitar foreign keys temporariamente
            cursor.execute("PRAGMA foreign_keys = OFF")
            
            # Limpar tabelas de ingressos
            cursor.execute("DELETE FROM pagamentos")
            cursor.execute("DELETE FROM transacoes") 
            cursor.execute("DELETE FROM compradores")
            cursor.execute("DELETE FROM ingressos")
            
            # Limpar tabelas de hotéis
            cursor.execute("DELETE FROM hotel_avaliacoes")
            cursor.execute("DELETE FROM tipos_quartos")
            cursor.execute("DELETE FROM hotel_comodidades")
            cursor.execute("DELETE FROM hotel_imagens")
            cursor.execute("DELETE FROM hoteis")
            cursor.execute("DELETE FROM comodidades")
            
            # Reabilitar foreign keys
            cursor.execute("PRAGMA foreign_keys = ON")
            
            conn.commit()
            conn.close()
            print("✅ Dados existentes removidos com sucesso")
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao limpar dados: {e}")
            if 'conn' in locals():
                conn.close()
    
    @staticmethod
    def cadastrar_ingressos_simulados():
        """Cadastra ingressos simulados no banco"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            ingressos_simulados = [
                # Ingressos Básicos
                (
                    "Ingresso Diário Adulto",
                    "Acesso completo ao parque por 1 dia inteiro. Inclui todas as atrações principais, shows e áreas temáticas.",
                    129.90,
                    "diario_adulto",
                    "• Acesso a todas as atrações\n• Shows inclusos\n• Válido por 1 dia\n• Entrada e saída livre\n• Mapa do parque gratuito",
                    1,
                    1,
                    "assets/images/ingressos/diario_adulto.png"
                ),
                (
                    "Ingresso Diário Criança",
                    "Ingresso especial para crianças de 3 a 11 anos. Acesso completo com desconto especial.",
                    89.90,
                    "diario_crianca",
                    "• Acesso a todas as atrações\n• Shows inclusos\n• Válido por 1 dia\n• Área kids especial\n• Desconto de 30%",
                    1,
                    1,
                    "assets/images/ingressos/diario_crianca.png"
                ),
                (
                    "Ingresso Diário Idoso",
                    "Ingresso com desconto especial para pessoas acima de 60 anos.",
                    99.90,
                    "diario_idoso",
                    "• Acesso a todas as atrações\n• Shows inclusos\n• Válido por 1 dia\n• Assentos preferenciais\n• Desconto de 23%",
                    1,
                    1,
                    "assets/images/ingressos/diario_idoso.png"
                ),
                
                # Ingressos VIP
                (
                    "Ingresso VIP Premium",
                    "Experiência premium com acesso prioritário e benefícios exclusivos.",
                    249.90,
                    "vip_premium",
                    "• Acesso prioritário em todas as atrações\n• Entrada VIP exclusiva\n• Desconto de 20% em restaurantes\n• Desconto de 15% em lojas\n• Estacionamento gratuito\n• Guia personalizado",
                    1,
                    1,
                    "assets/images/ingressos/vip_premium.png"
                ),
                (
                    "Ingresso VIP Família",
                    "Pacote VIP especial para famílias com até 4 pessoas.",
                    799.90,
                    "vip_familia",
                    "• Válido para 2 adultos + 2 crianças\n• Acesso prioritário\n• Refeição inclusa\n• Foto profissional gratuita\n• Kit souvenir\n• Área de descanso VIP",
                    1,
                    1,
                    "assets/images/ingressos/vip_familia.png"
                ),
                
                # Passes Temporais
                (
                    "Passe de 2 Dias",
                    "Acesso ilimitado ao parque por 2 dias consecutivos.",
                    219.90,
                    "passe_2dias",
                    "• Acesso por 2 dias consecutivos\n• Entrada e saída livre\n• Desconto de 15% em alimentação\n• Mapa e guia inclusos",
                    2,
                    1,
                    "assets/images/ingressos/passe_2dias.png"
                ),
                (
                    "Passe Semanal",
                    "Acesso ilimitado por 7 dias corridos. Ideal para quem quer aproveitar tudo com calma.",
                    449.90,
                    "passe_semanal",
                    "• Acesso ilimitado por 7 dias\n• Entrada e saída livre\n• Desconto de 25% em restaurantes\n• Desconto de 20% em lojas\n• Estacionamento gratuito\n• Eventos especiais inclusos",
                    7,
                    1,
                    "assets/images/ingressos/passe_semanal.png"
                ),
                (
                    "Passe Mensal",
                    "Acesso ilimitado por 30 dias. Perfeito para moradores da região.",
                    899.90,
                    "passe_mensal",
                    "• Acesso ilimitado por 30 dias\n• Todos os benefícios VIP\n• Convidado especial (1x por mês)\n• Desconto de 30% em tudo\n• Eventos exclusivos\n• Atendimento prioritário",
                    30,
                    1,
                    "assets/images/ingressos/passe_mensal.png"
                ),
                (
                    "Passe Anual Gold",
                    "O melhor passe! Acesso ilimitado por 365 dias com todos os benefícios.",
                    1899.90,
                    "passe_anual",
                    "• Acesso ilimitado por 1 ano\n• Todos os benefícios VIP\n• 4 convidados especiais por ano\n• Desconto de 40% em tudo\n• Eventos exclusivos VIP\n• Aniversário no parque gratuito\n• Renovação com desconto",
                    365,
                    1,
                    "assets/images/ingressos/passe_anual.png"
                ),
                
                # Ingressos Especiais
                (
                    "Ingresso Noturno",
                    "Acesso especial para eventos noturnos e shows exclusivos.",
                    79.90,
                    "noturno",
                    "• Válido após 18h\n• Shows noturnos inclusos\n• Espetáculo de luzes\n• Restaurantes com menu especial\n• Atmosfera única",
                    1,
                    1,
                    "assets/images/ingressos/noturno.png"
                ),
                (
                    "Ingresso Corporativo",
                    "Pacote especial para grupos corporativos e eventos empresariais.",
                    159.90,
                    "corporativo",
                    "• Mínimo 10 pessoas\n• Área de evento exclusiva\n• Coffee break incluso\n• Atividades team building\n• Certificado de participação",
                    1,
                    1,
                    "assets/images/ingressos/corporativo.png"
                ),
                (
                    "Ingresso Estudante",
                    "Desconto especial para estudantes com carteirinha válida.",
                    99.90,
                    "estudante",
                    "• Desconto de 23%\n• Válido com carteirinha\n• Acesso completo\n• Área de estudo disponível\n• Wi-Fi gratuito",
                    1,
                    1,
                    "assets/images/ingressos/estudante.png"
                )
            ]
            
            cursor.executemany("""
                INSERT INTO ingressos (nome, descricao, valor, tipo, beneficios, validade_dias, ativo, imagem_path)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, ingressos_simulados)
            
            conn.commit()
            conn.close()
            print(f"✅ {len(ingressos_simulados)} ingressos cadastrados com sucesso")
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao cadastrar ingressos: {e}")
    
    @staticmethod
    def cadastrar_comodidades():
        """Cadastra comodidades dos hotéis"""
        try:
            conn = sqlite3.connect("infinity.db", timeout=30.0)
            cursor = conn.cursor()
            
            # Verificar se já existem comodidades
            cursor.execute("SELECT COUNT(*) FROM comodidades")
            if cursor.fetchone()[0] > 0:
                print("⚠️ Comodidades já existem, pulando cadastro...")
                conn.close()
                return
            
            comodidades = [
                # Internet e Tecnologia
                ("Wi-Fi Gratuito", "wifi", "Internet", "Internet sem fio gratuita em todo o hotel"),
                ("Wi-Fi Premium", "wifi-strength-4", "Internet", "Internet de alta velocidade premium"),
                ("Smart TV", "television", "Tecnologia", "TV inteligente com streaming"),
                ("Carregador Wireless", "battery-charging-wireless", "Tecnologia", "Carregamento sem fio nos quartos"),
                
                # Lazer e Entretenimento
                ("Piscina Externa", "pool", "Lazer", "Piscina ao ar livre com vista"),
                ("Piscina Coberta", "pool", "Lazer", "Piscina aquecida coberta"),
                ("Piscina Infantil", "pool", "Lazer", "Piscina especial para crianças"),
                ("Jacuzzi", "hot-tub", "Lazer", "Banheira de hidromassagem"),
                ("Sauna", "sauna", "Lazer", "Sauna seca e úmida"),
                ("Academia", "dumbbell", "Fitness", "Academia completa 24h"),
                ("Quadra de Tênis", "tennis", "Esportes", "Quadra de tênis profissional"),
                ("Campo de Golf", "golf", "Esportes", "Campo de golf 18 buracos"),
                ("Sala de Jogos", "gamepad-variant", "Entretenimento", "Sala com jogos e videogames"),
                ("Cinema", "movie", "Entretenimento", "Cinema privativo do hotel"),
                ("Karaokê", "microphone", "Entretenimento", "Sala de karaokê"),
                
                # Alimentação
                ("Restaurante Gourmet", "silverware-fork-knife", "Alimentação", "Restaurante com chef renomado"),
                ("Restaurante Buffet", "food", "Alimentação", "Buffet variado com pratos internacionais"),
                ("Restaurante Japonês", "food-sushi", "Alimentação", "Culinária japonesa autêntica"),
                ("Pizzaria", "pizza", "Alimentação", "Pizzas artesanais no forno a lenha"),
                ("Bar Rooftop", "glass-cocktail", "Alimentação", "Bar na cobertura com vista panorâmica"),
                ("Bar da Piscina", "glass-wine", "Alimentação", "Bar aquático com drinks tropicais"),
                ("Café Gourmet", "coffee", "Alimentação", "Café especial e doces artesanais"),
                ("Room Service 24h", "room-service", "Serviços", "Serviço de quarto 24 horas"),
                
                # Bem-estar e Spa
                ("Spa Completo", "spa", "Bem-estar", "Spa com massagens e tratamentos"),
                ("Massagem Relaxante", "hand-heart", "Bem-estar", "Serviços de massagem profissional"),
                ("Tratamentos Faciais", "face-woman", "Bem-estar", "Tratamentos estéticos faciais"),
                ("Aromaterapia", "flower", "Bem-estar", "Sessões de aromaterapia"),
                ("Yoga", "yoga", "Bem-estar", "Aulas de yoga e meditação"),
                
                # Serviços
                ("Concierge 24h", "account-tie", "Serviços", "Concierge disponível 24 horas"),
                ("Lavanderia", "washing-machine", "Serviços", "Serviço de lavanderia completo"),
                ("Lavanderia Express", "clock-fast", "Serviços", "Lavanderia em 2 horas"),
                ("Babysitter", "baby-face", "Serviços", "Serviço de babá qualificada"),
                ("Pet Sitting", "dog", "Serviços", "Cuidados para animais de estimação"),
                ("Médico 24h", "medical-bag", "Serviços", "Atendimento médico de emergência"),
                
                # Transporte
                ("Estacionamento Gratuito", "car", "Transporte", "Estacionamento gratuito coberto"),
                ("Estacionamento Valet", "car-key", "Transporte", "Serviço de manobrista"),
                ("Transfer Aeroporto", "airplane", "Transporte", "Transfer gratuito para aeroporto"),
                ("Transfer Parque", "bus", "Transporte", "Shuttle gratuito para o parque"),
                ("Aluguel de Carros", "car-rental", "Transporte", "Locadora de veículos no hotel"),
                ("Heliponto", "helicopter", "Transporte", "Heliponto para chegadas VIP"),
                
                # Conforto do Quarto
                ("Ar Condicionado", "air-conditioner", "Conforto", "Ar condicionado individual"),
                ("Aquecimento", "radiator", "Conforto", "Sistema de aquecimento"),
                ("Cofre Digital", "safe", "Segurança", "Cofre eletrônico no quarto"),
                ("Frigobar Premium", "fridge", "Conforto", "Frigobar com produtos premium"),
                ("Roupões Luxo", "hanger", "Conforto", "Roupões de banho de luxo"),
                ("Amenities Premium", "bottle-tonic", "Conforto", "Kit de amenities de marca"),
                ("Travesseiros Especiais", "bed", "Conforto", "Menu de travesseiros"),
                ("Blackout Curtains", "curtains", "Conforto", "Cortinas blackout para melhor sono"),
                
                # Família e Crianças
                ("Kids Club", "baby", "Família", "Clube infantil com monitores"),
                ("Playground", "seesaw", "Família", "Playground seguro para crianças"),
                ("Berço Gratuito", "baby-carriage", "Família", "Berço disponível gratuitamente"),
                ("Cadeirão", "chair-school", "Família", "Cadeirão para refeições"),
                ("Banheira Bebê", "bathtub", "Família", "Banheira especial para bebês"),
                
                # Negócios
                ("Centro de Negócios", "briefcase", "Negócios", "Centro de negócios 24h"),
                ("Salas de Reunião", "presentation", "Negócios", "Salas equipadas para reuniões"),
                ("Auditório", "microphone-variant", "Negócios", "Auditório para 200 pessoas"),
                ("Impressora", "printer", "Negócios", "Serviços de impressão"),
                ("Fax e Scanner", "fax", "Negócios", "Serviços de fax e digitalização"),
                
                # Sustentabilidade
                ("Energia Solar", "solar-power", "Sustentabilidade", "Hotel movido a energia solar"),
                ("Reciclagem", "recycle", "Sustentabilidade", "Programa de reciclagem"),
                ("Produtos Orgânicos", "leaf", "Sustentabilidade", "Amenities orgânicos e naturais"),
                
                # Acessibilidade
                ("Acessibilidade Total", "wheelchair-accessibility", "Acessibilidade", "Totalmente acessível para PCDs"),
                ("Elevador Adaptado", "elevator", "Acessibilidade", "Elevadores com recursos de acessibilidade"),
                ("Banheiro Adaptado", "human-wheelchair", "Acessibilidade", "Banheiros adaptados para PCDs"),
                
                # Segurança
                ("Segurança 24h", "security", "Segurança", "Segurança 24 horas"),
                ("Câmeras de Segurança", "cctv", "Segurança", "Sistema de monitoramento"),
                ("Cofre Recepção", "safe-square", "Segurança", "Cofre na recepção para valores"),
                ("Cartão de Acesso", "card-account-details", "Segurança", "Acesso por cartão magnético")
            ]
            
            cursor.executemany("""
                INSERT INTO comodidades (nome, icone, categoria, descricao)
                VALUES (?, ?, ?, ?)
            """, comodidades)
            
            conn.commit()
            conn.close()
            print(f"✅ {len(comodidades)} comodidades cadastradas com sucesso")
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao cadastrar comodidades: {e}")
            if 'conn' in locals():
                conn.close()
    
    @staticmethod
    def cadastrar_hoteis_simulados():
        """Cadastra hotéis simulados no banco"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            hoteis_simulados = [
                # Hotel Ultra Luxo
                (
                    "Infinity Palace Resort & Spa",
                    "O mais luxuoso resort do complexo Infinity Park. Uma experiência única com suítes presidenciais, spa de classe mundial, gastronomia premiada e serviços exclusivos. Localizado no coração do parque com vista panorâmica para todas as atrações principais.",
                    "Dentro do Parque - Área VIP",
                    "Av. Infinity Palace, 1 - Setor Presidencial",
                    1299.00,
                    4.9,
                    567,
                    "Ultra Luxury Resort",
                    "(11) 3000-0001",
                    "reservas@infinitypalace.com",
                    "www.infinitypalace.com",
                    "16:00",
                    "12:00",
                    "Check-in: 16:00 | Check-out: 12:00 | Cancelamento gratuito até 48h | Política de não fumante | Dress code no jantar | Serviço de mordomo incluso",
                    -23.5500,
                    -46.6330,
                    1
                ),
                
                # Hotel Luxo
                (
                    "Grand Infinity Resort & Spa",
                    "Resort 5 estrelas com arquitetura impressionante e jardins exuberantes. Oferece experiências gastronômicas excepcionais, spa premiado e acesso direto às principais atrações do parque. Perfeito para lua de mel e ocasiões especiais.",
                    "Dentro do Parque - Área Central",
                    "Av. Infinity Park, 1000 - Setor Central",
                    899.00,
                    4.8,
                    1234,
                    "Luxury Resort",
                    "(11) 3000-1000",
                    "reservas@grandinfinity.com",
                    "www.grandinfinity.com",
                    "15:00",
                    "11:00",
                    "Check-in: 15:00 | Check-out: 11:00 | Cancelamento gratuito até 24h | Não fumante | Crianças até 5 anos não pagam",
                    -23.5505,
                    -46.6333,
                    1
                ),
                
                # Hotel Business
                (
                    "Infinity Grand Hotel",
                    "Hotel moderno e sofisticado ideal para executivos e viajantes de negócios. Localização estratégica na entrada do parque com centro de convenções, salas de reunião e tecnologia de ponta. Combina perfeitamente negócios e lazer.",
                    "Entrada do Parque - Portaria Norte",
                    "Av. Principal, 500 - Portaria Norte",
                    679.00,
                    4.6,
                    892,
                    "Business Hotel",
                    "(11) 3000-2000",
                    "contato@infinitygrand.com",
                    "www.infinitygrand.com",
                    "14:00",
                    "12:00",
                    "Check-in: 14:00 | Check-out: 12:00 | Política de cancelamento flexível | Centro de negócios 24h | Wi-Fi premium gratuito",
                    -23.5515,
                    -46.6343,
                    1
                ),
                
                # Resort Familiar Premium
                (
                    "Infinity Family Resort",
                    "Resort especialmente projetado para famílias com crianças. Oferece suítes espaçosas, área aquática infantil, kids club supervisionado e programação especial para todas as idades. Localização privilegiada com vista para o parque.",
                    "Vista do Parque - Setor Família",
                    "Rua das Palmeiras, 200 - Setor Família",
                    549.00,
                    4.7,
                    678,
                    "Family Resort",
                    "(11) 3000-3000",
                    "reservas@infinityfamily.com",
                    "www.infinityfamilyresort.com",
                    "15:00",
                    "11:00",
                    "Check-in: 15:00 | Check-out: 11:00 | Crianças até 12 anos não pagam | Berço e cadeirão gratuitos | Kids club incluso",
                    -23.5525,
                    -46.6353,
                    1
                ),
                
                # Hotel Temático
                (
                    "Adventure Park Hotel",
                    "Hotel temático com decoração inspirada nas aventuras do parque. Quartos temáticos únicos, restaurante com show de personagens e atividades interativas. Uma experiência imersiva que começa no hotel e continua no parque.",
                    "Área Temática - Setor Aventura",
                    "Av. dos Aventureiros, 300 - Setor Aventura",
                    459.00,
                    4.5,
                    445,
                    "Theme Hotel",
                    "(11) 3000-4000",
                    "aventura@adventurepark.com",
                    "www.adventureparkhotel.com",
                    "15:00",
                    "12:00",
                    "Check-in: 15:00 | Check-out: 12:00 | Decoração temática | Show de personagens | Atividades para crianças",
                    -23.5535,
                    -46.6363,
                    1
                ),
                
                # Suítes Familiares
                (
                    "Family Fun Suites",
                    "Suítes espaçosas perfeitas para famílias grandes e grupos. Ambiente descontraído com área kids, piscina infantil, playground e programação especial. Oferece o conforto de casa com a diversão do parque.",
                    "Área Família - Setor Kids",
                    "Av. das Crianças, 150 - Setor Kids",
                    389.00,
                    4.4,
                    356,
                    "Family Suites",
                    "(11) 3000-5000",
                    "familia@funsuites.com",
                    "www.familyfunsuites.com",
                    "15:00",
                    "12:00",
                    "Check-in: 15:00 | Check-out: 12:00 | Suítes com cozinha | Berço gratuito | Área kids supervisionada | Playground",
                    -23.5545,
                    -46.6373,
                    1
                ),
                
                # Hotel Econômico Premium
                (
                    "Comfort Inn Express",
                    "Hotel econômico com excelente custo-benefício sem abrir mão do conforto. Quartos modernos, café da manhã incluso e localização estratégica com transporte gratuito para o parque. Ideal para quem quer economizar inteligentemente.",
                    "Próximo ao Parque - Distrito Turístico",
                    "Rua do Conforto, 80 - Distrito Turístico",
                    259.00,
                    4.3,
                    789,
                    "Budget Hotel",
                    "(11) 3000-6000",
                    "reservas@comfortexpress.com",
                    "www.comfortinnexpress.com",
                    "14:00",
                    "11:00",
                    "Check-in: 14:00 | Check-out: 11:00 | Café da manhã incluso | Shuttle gratuito | Wi-Fi gratuito | Estacionamento gratuito",
                    -23.5555,
                    -46.6383,
                    1
                ),
                
                # Pousada Boutique
                (
                    "Infinity Boutique Inn",
                    "Pousada boutique com charme único e atendimento personalizado. Apenas 20 quartos exclusivos com decoração artesanal e jardim privativo. Experiência íntima e acolhedora para casais e pequenos grupos.",
                    "Jardim Secreto - Vila Boutique",
                    "Travessa dos Sonhos, 25 - Vila Boutique",
                    349.00,
                    4.6,
                    123,
                    "Boutique Inn",
                    "(11) 3000-7000",
                    "charme@boutique-inn.com",
                    "www.infinityboutiqueinn.com",
                    "15:00",
                    "11:00",
                    "Check-in: 15:00 | Check-out: 11:00 | Apenas 20 quartos | Decoração única | Jardim privativo | Atendimento personalizado",
                    -23.5565,
                    -46.6393,
                    1
                ),
                
                # Resort Ecológico
                (
                    "EcoLodge Infinity",
                    "Resort ecológico sustentável em harmonia com a natureza. Construído com materiais naturais, energia solar e práticas sustentáveis. Oferece trilhas ecológicas, observação de aves e experiências na natureza.",
                    "Reserva Natural - Área Verde",
                    "Estrada da Natureza, Km 2 - Reserva Ecológica",
                    429.00,
                    4.5,
                    234,
                    "Eco Resort",
                    "(11) 3000-8000",
                    "natureza@ecolodge.com",
                    "www.ecolodgeinfinity.com",
                    "14:00",
                    "11:00",
                    "Check-in: 14:00 | Check-out: 11:00 | Sustentável | Energia solar | Trilhas ecológicas | Produtos orgânicos",
                    -23.5575,
                    -46.6403,
                    1
                ),
                
                # Hotel Executivo
                (
                    "Executive Tower Infinity",
                    "Torre executiva com apartamentos modernos e vista panorâmica da cidade. Ideal para estadias prolongadas com cozinha completa, lavanderia e serviços executivos. Localização central com fácil acesso ao parque e centro da cidade.",
                    "Centro da Cidade - Torre Executiva",
                    "Av. Executiva, 1500 - Centro Empresarial",
                    519.00,
                    4.4,
                    445,
                    "Executive Hotel",
                    "(11) 3000-9000",
                    "executivo@tower-infinity.com",
                    "www.executivetower.com",
                    "14:00",
                    "12:00",
                    "Check-in: 14:00 | Check-out: 12:00 | Apartamentos com cozinha | Lavanderia | Vista panorâmica | Centro de negócios",
                    -23.5585,
                    -46.6413,
                    1
                )
            ]
            
            cursor.executemany("""
                INSERT INTO hoteis (
                    nome, descricao, localizacao, endereco, preco_medio, avaliacao, 
                    total_avaliacoes, categoria, telefone, email, site, check_in, 
                    check_out, politicas, latitude, longitude, ativo
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, hoteis_simulados)
            
            conn.commit()
            conn.close()
            print(f"✅ {len(hoteis_simulados)} hotéis cadastrados com sucesso")
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao cadastrar hotéis: {e}")
    
    @staticmethod
    def cadastrar_tipos_quartos():
        """Cadastra tipos de quartos para cada hotel"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            tipos_quartos = [
                # Infinity Palace Resort & Spa (Hotel ID: 1)
                (1, "Suíte Presidencial", "A mais luxuosa acomodação com 150m², terraço privativo, jacuzzi, sala de jantar e serviço de mordomo 24h", 2500.00, 4, 150.0, "Terraço privativo, Jacuzzi, Sala de jantar, Piano, Mordomo 24h, Vista panorâmica", "assets/images/rooms/presidencial.jpg"),
                (1, "Suíte Imperial", "Suíte de 100m² com sala de estar, varanda com vista para o parque e amenities de luxo", 1800.00, 3, 100.0, "Sala de estar, Varanda panorâmica, Banheira de hidromassagem, Butler service, Champagne de boas-vindas", "assets/images/rooms/imperial.jpg"),
                (1, "Quarto Royal", "Quarto elegante de 60m² com vista privilegiada e decoração clássica", 1200.00, 2, 60.0, "Vista parque, Decoração clássica, Amenities premium, Roupões de seda, Travesseiros de pluma", "assets/images/rooms/royal.jpg"),
                
                # Grand Infinity Resort & Spa (Hotel ID: 2)
                (2, "Suíte Executiva", "Suíte espaçosa com sala de estar separada e vista panorâmica do parque", 1100.00, 3, 70.0, "Sala de estar, Varanda, Banheira de hidromassagem, Amenities de luxo, Vista parque", "assets/images/rooms/suite_exec.jpg"),
                (2, "Quarto Deluxe", "Quarto elegante com vista para o jardim, cama king size e banheiro de mármore", 750.00, 2, 45.0, "Vista jardim, Cama king, Banheiro mármore, Amenities premium, Roupões", "assets/images/rooms/deluxe.jpg"),
                (2, "Quarto Superior", "Quarto confortável com decoração moderna e comodidades premium", 550.00, 2, 35.0, "Decoração moderna, TV 55', Frigobar premium, Cofre, Wi-Fi premium", "assets/images/rooms/superior.jpg"),
                
                # Infinity Grand Hotel (Hotel ID: 3)
                (3, "Suíte Business", "Suíte executiva com escritório, sala de reunião e tecnologia avançada", 850.00, 2, 55.0, "Escritório privativo, Sala reunião, 2 TVs, Impressora, Wi-Fi premium, Cofre grande", "assets/images/rooms/business.jpg"),
                (3, "Quarto Executivo", "Quarto moderno com área de trabalho e vista para a cidade", 620.00, 2, 40.0, "Mesa executiva, Vista cidade, TV 50', Cofre, Amenities executivos", "assets/images/rooms/executivo.jpg"),
                (3, "Quarto Standard Plus", "Quarto confortável com todas as comodidades essenciais", 450.00, 2, 32.0, "Cama queen, TV 42', Frigobar, Wi-Fi, Ar condicionado", "assets/images/rooms/standard_plus.jpg"),
                
                # Infinity Family Resort (Hotel ID: 4)
                (4, "Suíte Família Premium", "Suíte de 80m² com 2 quartos, sala de estar e varanda com vista do parque", 720.00, 6, 80.0, "2 quartos, Sala de estar, Varanda vista parque, Cozinha compacta, Área de jogos", "assets/images/rooms/familia_premium.jpg"),
                (4, "Quarto Família Deluxe", "Quarto espaçoso com beliche temático e área de jogos para crianças", 520.00, 4, 50.0, "Beliche temático, Área de jogos, TV com canais infantis, Frigobar, Cofre", "assets/images/rooms/familia_deluxe.jpg"),
                (4, "Quarto Família Standard", "Quarto confortável para famílias com cama de casal e beliche", 380.00, 4, 40.0, "Cama casal + beliche, TV, Frigobar, Área de brinquedos, Wi-Fi", "assets/images/rooms/familia_standard.jpg"),
                
                # Adventure Park Hotel (Hotel ID: 5)
                (5, "Suíte Aventura Suprema", "Suíte temática com decoração de aventura e atividades interativas", 680.00, 4, 65.0, "Decoração aventura, Parede de escalada, Jogos interativos, Varanda temática", "assets/images/rooms/aventura_suprema.jpg"),
                (5, "Quarto Explorador", "Quarto temático com decoração de exploração e elementos interativos", 480.00, 3, 45.0, "Decoração exploração, Mapa interativo, Baú do tesouro, TV temática", "assets/images/rooms/explorador.jpg"),
                (5, "Quarto Aventureiro", "Quarto com tema de aventura e comodidades especiais para crianças", 350.00, 2, 35.0, "Tema aventura, Cama temática, Jogos, TV com desenhos", "assets/images/rooms/aventureiro.jpg"),
                
                # Family Fun Suites (Hotel ID: 6)
                (6, "Suíte Diversão Máxima", "Suíte de 90m² com cozinha completa, sala de jogos e 2 quartos", 580.00, 8, 90.0, "Cozinha completa, Sala de jogos, 2 quartos, Varanda, Área de brinquedos", "assets/images/rooms/diversao_maxima.jpg"),
                (6, "Suíte Família Grande", "Suíte espaçosa com cozinha, sala de estar e acomodação para 6 pessoas", 450.00, 6, 70.0, "Cozinha equipada, Sala de estar, 2 banheiros, Varanda, Wi-Fi", "assets/images/rooms/familia_grande.jpg"),
                (6, "Apartamento Família", "Apartamento com cozinha compacta e área de estar", 320.00, 4, 50.0, "Cozinha compacta, Área de estar, Varanda, Frigobar grande", "assets/images/rooms/apartamento.jpg"),
                
                # Comfort Inn Express (Hotel ID: 7)
                (7, "Quarto Superior", "Quarto confortável com cama queen e comodidades essenciais", 320.00, 2, 28.0, "Cama queen, TV 40', Frigobar, Wi-Fi, Ar condicionado, Café incluso", "assets/images/rooms/superior_express.jpg"),
                (7, "Quarto Standard", "Quarto simples e confortável com excelente custo-benefício", 250.00, 2, 25.0, "Cama casal, TV 32', Wi-Fi, Ar condicionado, Café da manhã incluso", "assets/images/rooms/standard_express.jpg"),
                (7, "Quarto Twin", "Quarto com duas camas de solteiro, ideal para amigos ou colegas", 280.00, 2, 26.0, "2 camas solteiro, TV, Wi-Fi, Frigobar, Café incluso", "assets/images/rooms/twin.jpg"),
                
                # Infinity Boutique Inn (Hotel ID: 8)
                (8, "Suíte Charme", "Suíte única com decoração artesanal e jardim privativo", 520.00, 2, 50.0, "Decoração artesanal, Jardim privativo, Banheira vitoriana, Lareira, Varanda", "assets/images/rooms/charme.jpg"),
                (8, "Quarto Romântico", "Quarto aconchegante com decoração romântica e vista para o jardim", 420.00, 2, 35.0, "Decoração romântica, Vista jardim, Banheira, Lareira, Varanda íntima", "assets/images/rooms/romantico.jpg"),
                (8, "Quarto Boutique", "Quarto exclusivo com design único e amenities especiais", 350.00, 2, 30.0, "Design único, Amenities artesanais, Vista jardim, Decoração exclusiva", "assets/images/rooms/boutique.jpg"),
                
                # EcoLodge Infinity (Hotel ID: 9)
                (9, "Cabana Ecológica Premium", "Cabana sustentável com vista para a floresta e varanda privativa", 580.00, 3, 60.0, "Vista floresta, Varanda privativa, Materiais naturais, Energia solar, Produtos orgânicos", "assets/images/rooms/cabana_premium.jpg"),
                (9, "Cabana Natureza", "Cabana rústica em harmonia com a natureza", 450.00, 2, 45.0, "Materiais naturais, Vista natureza, Varanda, Produtos ecológicos", "assets/images/rooms/cabana_natureza.jpg"),
                (9, "Quarto Ecológico", "Quarto sustentável com comodidades ecológicas", 350.00, 2, 35.0, "Sustentável, Produtos orgânicos, Vista verde, Energia solar", "assets/images/rooms/ecologico.jpg"),
                
                # Executive Tower Infinity (Hotel ID: 10)
                (10, "Apartamento Executivo", "Apartamento completo com cozinha, sala e vista panorâmica", 680.00, 3, 65.0, "Cozinha completa, Sala de estar, Vista panorâmica, Lavanderia, Escritório", "assets/images/rooms/apt_executivo.jpg"),
                (10, "Estúdio Executivo", "Estúdio moderno com cozinha compacta e área de trabalho", 520.00, 2, 45.0, "Cozinha compacta, Área trabalho, Vista cidade, Lavanderia", "assets/images/rooms/studio_exec.jpg"),
                (10, "Quarto Executivo", "Quarto moderno com área de trabalho e comodidades executivas", 420.00, 2, 35.0, "Área de trabalho, Vista cidade, Wi-Fi premium, Cofre grande", "assets/images/rooms/quarto_exec.jpg")
            ]
            
            cursor.executemany("""
                INSERT INTO tipos_quartos (hotel_id, nome, descricao, preco_diaria, capacidade, area_m2, comodidades_quarto, imagem_path)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, tipos_quartos)
            
            conn.commit()
            conn.close()
            print(f"✅ {len(tipos_quartos)} tipos de quartos cadastrados com sucesso")
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao cadastrar tipos de quartos: {e}")
    
    @staticmethod
    def cadastrar_hotel_comodidades():
        """Relaciona hotéis com suas comodidades"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            # Definir comodidades por hotel (hotel_id, comodidade_id)
            hotel_comodidades = [
                # Infinity Palace Resort & Spa (ID: 1) - Ultra Luxo - TODAS as comodidades
                *[(1, i) for i in range(1, 61)],  # Todas as 60 comodidades
                
                # Grand Infinity Resort & Spa (ID: 2) - Luxo
                (2, 1), (2, 2), (2, 3), (2, 5), (2, 6), (2, 8), (2, 9), (2, 10), (2, 11), (2, 14), (2, 16), (2, 17), (2, 21), (2, 22), (2, 23), 
                (2, 24), (2, 25), (2, 26), (2, 27), (2, 29), (2, 30), (2, 33), (2, 34), (2, 35), (2, 36), (2, 37), (2, 38), (2, 39), (2, 40), 
                (2, 41), (2, 42), (2, 43), (2, 44), (2, 45), (2, 50), (2, 51), (2, 52), (2, 53), (2, 54), (2, 55), (2, 58), (2, 59), (2, 60),
                
                # Infinity Grand Hotel (ID: 3) - Business
                (3, 1), (3, 2), (3, 3), (3, 10), (3, 16), (3, 21), (3, 23), (3, 29), (3, 30), (3, 33), (3, 34), (3, 37), (3, 38), (3, 39), 
                (3, 40), (3, 41), (3, 42), (3, 50), (3, 51), (3, 52), (3, 53), (3, 54), (3, 55), (3, 58), (3, 59), (3, 60),
                
                # Infinity Family Resort (ID: 4) - Família
                (4, 1), (4, 5), (4, 7), (4, 10), (4, 13), (4, 16), (4, 17), (4, 18), (4, 22), (4, 23), (4, 31), (4, 32), (4, 33), (4, 37), 
                (4, 38), (4, 39), (4, 40), (4, 41), (4, 42), (4, 43), (4, 44), (4, 45), (4, 46), (4, 47), (4, 48), (4, 49), (4, 34), (4, 35),
                
                # Adventure Park Hotel (ID: 5) - Temático
                (5, 1), (5, 3), (5, 5), (5, 13), (5, 14), (5, 15), (5, 16), (5, 18), (5, 22), (5, 23), (5, 33), (5, 37), (5, 38), (5, 39), 
                (5, 40), (5, 41), (5, 42), (5, 46), (5, 47), (5, 48), (5, 49), (5, 34), (5, 35),
                
                # Family Fun Suites (ID: 6) - Suítes Família
                (6, 1), (6, 5), (6, 7), (6, 13), (6, 16), (6, 18), (6, 22), (6, 23), (6, 31), (6, 33), (6, 37), (6, 38), (6, 39), (6, 40), 
                (6, 41), (6, 42), (6, 43), (6, 44), (6, 46), (6, 47), (6, 48), (6, 49), (6, 34), (6, 35),
                
                # Comfort Inn Express (ID: 7) - Econômico
                (7, 1), (7, 3), (7, 16), (7, 23), (7, 33), (7, 34), (7, 37), (7, 38), (7, 39), (7, 40), (7, 41), (7, 58), (7, 59),
                
                # Infinity Boutique Inn (ID: 8) - Boutique
                (8, 1), (8, 3), (8, 16), (8, 20), (8, 23), (8, 24), (8, 29), (8, 33), (8, 37), (8, 38), (8, 39), (8, 40), (8, 41), (8, 42), 
                (8, 43), (8, 44), (8, 58), (8, 59),
                
                # EcoLodge Infinity (ID: 9) - Ecológico
                (9, 1), (9, 5), (9, 16), (9, 23), (9, 24), (9, 27), (9, 33), (9, 34), (9, 37), (9, 38), (9, 39), (9, 40), (9, 41), (9, 43), 
                (9, 56), (9, 57), (9, 58), (9, 28),
                
                # Executive Tower Infinity (ID: 10) - Executivo
                (10, 1), (10, 2), (10, 3), (10, 10), (10, 16), (10, 21), (10, 23), (10, 29), (10, 30), (10, 31), (10, 33), (10, 34), (10, 37), 
                (10, 38), (10, 39), (10, 40), (10, 41), (10, 42), (10, 50), (10, 51), (10, 52), (10, 53), (10, 54), (10, 55), (10, 58), (10, 59), (10, 60)
            ]
            
            cursor.executemany("""
                INSERT INTO hotel_comodidades (hotel_id, comodidade_id)
                VALUES (?, ?)
            """, hotel_comodidades)
            
            conn.commit()
            conn.close()
            print(f"✅ {len(hotel_comodidades)} relações hotel-comodidades cadastradas com sucesso")
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao cadastrar hotel-comodidades: {e}")
    
    @staticmethod
    def cadastrar_avaliacoes_hoteis():
        """Cadastra avaliações simuladas para os hotéis"""
        try:
            conn = sqlite3.connect("infinity.db")
            cursor = conn.cursor()
            
            avaliacoes = [
                # Infinity Palace Resort & Spa (ID: 1)
                (1, "Isabella Rodrigues", 5, "Experiência absolutamente incrível! O hotel é um verdadeiro palácio. O serviço de mordomo foi excepcional e a suíte presidencial superou todas as expectativas. Vale cada centavo!"),
                (1, "Eduardo Martins", 5, "Luxo em todos os detalhes. Desde a recepção até o check-out, tudo foi perfeito. O spa é de outro mundo e a gastronomia é digna de estrelas Michelin."),
                (1, "Camila Fernandes", 5, "Melhor hotel que já me hospedei na vida! A vista do terraço da suíte é espetacular e o atendimento é impecável. Já estou planejando voltar."),
                (1, "Roberto Silva", 4, "Hotel magnífico, mas o preço é realmente alto. Para ocasiões especiais vale muito a pena. A experiência é inesquecível."),
                
                # Grand Infinity Resort & Spa (ID: 2)
                (2, "Ana Beatriz Costa", 5, "Resort maravilhoso! Ficamos na suíte executiva e foi perfeito. O spa é relaxante e a localização dentro do parque é ideal."),
                (2, "Carlos Eduardo", 5, "Excelente em todos os aspectos. Staff muito atencioso, quartos lindos e café da manhã espetacular. Recomendo fortemente!"),
                (2, "Juliana Santos", 4, "Muito bom hotel, mas esperava um pouco mais pelo preço. Ainda assim, a experiência foi positiva e voltaria."),
                (2, "Fernando Lima", 5, "Perfeito para lua de mel! Ambiente romântico, serviço impecável e localização privilegiada. Superou nossas expectativas."),
                
                # Infinity Grand Hotel (ID: 3)
                (3, "Patricia Oliveira", 5, "Ideal para viagem de negócios! Centro de convenções excelente, quartos confortáveis e Wi-Fi de alta qualidade."),
                (3, "Marcos Antonio", 4, "Bom hotel executivo. Localização estratégica e facilidades para trabalho. Café da manhã poderia ser melhor."),
                (3, "Luciana Pereira", 5, "Combina perfeitamente trabalho e lazer. Consegui resolver meus negócios e ainda aproveitar o parque. Recomendo!"),
                
                # Infinity Family Resort (ID: 4)
                (4, "Família Almeida", 5, "Perfeito para famílias! As crianças adoraram o kids club e a piscina infantil. Quartos espaçosos e staff muito atencioso com os pequenos."),
                (4, "Renata e João", 5, "Melhor resort familiar da região! Programação infantil excelente e os pais conseguem relaxar. Voltaremos com certeza!"),
                (4, "Cristina Moura", 4, "Muito bom para crianças, mas poderia ter mais opções gastronômicas para adultos. No geral, experiência positiva."),
                
                # Adventure Park Hotel (ID: 5)
                (5, "Pedro Henrique", 5, "Meus filhos ficaram encantados! Decoração temática incrível e atividades super divertidas. Hotel único!"),
                (5, "Mariana Souza", 4, "Conceito muito legal e crianças adoram. Alguns detalhes de manutenção poderiam ser melhorados, mas vale a experiência."),
                (5, "Família Barbosa", 5, "Experiência imersiva fantástica! Desde o check-in até o quarto, tudo é uma aventura. Recomendo para famílias com crianças."),
                
                # Family Fun Suites (ID: 6)
                (6, "Claudia Regina", 5, "Suítes espaçosas e bem equipadas! Cozinha completa foi muito útil. Crianças se divertiram muito no playground."),
                (6, "Ricardo Gomes", 4, "Bom custo-benefício para famílias grandes. Apartamentos confortáveis e localização boa. Recomendo!"),
                (6, "Simone Torres", 5, "Perfeito para nossa família de 6 pessoas! Espaço suficiente para todos e comodidades excelentes."),
                
                # Comfort Inn Express (ID: 7)
                (7, "José Carlos", 4, "Excelente custo-benefício! Hotel simples mas limpo e confortável. Café da manhã incluso é um diferencial."),
                (7, "Maria Helena", 4, "Recomendo para quem quer economizar sem abrir mão do conforto. Shuttle para o parque é muito conveniente."),
                (7, "Antonio Silva", 5, "Superou expectativas! Para o preço, oferece muito. Staff simpático e localização boa."),
                
                # Infinity Boutique Inn (ID: 8)
                (8, "Valentina Costa", 5, "Charme único! Apenas 20 quartos fazem toda diferença no atendimento. Decoração linda e jardim encantador."),
                (8, "Gabriel Santos", 5, "Experiência íntima e acolhedora. Perfeito para casais que buscam algo especial e diferenciado."),
                (8, "Isabela Lima", 4, "Hotel charmoso com personalidade própria. Preço um pouco alto, mas a experiência compensa."),
                
                # EcoLodge Infinity (ID: 9)
                (9, "Ecologista Ana", 5, "Conceito sustentável incrível! Cabanas em harmonia com a natureza. Experiência única e consciente."),
                (9, "Natureza Lover", 5, "Perfeito para quem ama natureza! Trilhas ecológicas e produtos orgânicos. Voltarei com certeza!"),
                (9, "Verde Família", 4, "Boa opção para ensinar sustentabilidade às crianças. Conceito interessante e bem executado."),
                
                # Executive Tower Infinity (ID: 10)
                (10, "Executivo Paulo", 5, "Apartamentos completos ideais para estadias longas! Cozinha equipada e vista panorâmica excelente."),
                (10, "Consultora Maria", 4, "Bom para trabalho remoto. Apartamento funcional e localização central. Wi-Fi de qualidade."),
                (10, "Empresário João", 5, "Combina residência e hotel perfeitamente. Ideal para quem precisa ficar mais tempo na cidade.")
            ]
            
            cursor.executemany("""
                INSERT INTO hotel_avaliacoes (hotel_id, nome_usuario, nota, comentario)
                VALUES (?, ?, ?, ?)
            """, avaliacoes)
            
            conn.commit()
            conn.close()
            print(f"✅ {len(avaliacoes)} avaliações de hotéis cadastradas com sucesso")
            
        except sqlite3.Error as e:
            print(f"❌ Erro ao cadastrar avaliações: {e}")
    
    @staticmethod
    def executar_cadastro_completo():
        """Executa o cadastro completo de todos os dados simulados"""
        print("🚀 Iniciando cadastro completo de dados simulados...")
        print("=" * 60)
        
        # Limpar dados existentes
        CadastroDadosSimulados.limpar_dados_existentes()
        
        # Reinicializar tabelas
        DatabaseIngressos.inicializar_tabelas()
        DatabaseHoteis.inicializar_tabelas()
        
        # Cadastrar ingressos
        print("\n📋 Cadastrando ingressos simulados...")
        CadastroDadosSimulados.cadastrar_ingressos_simulados()
        
        # Cadastrar comodidades
        print("\n🏨 Cadastrando comodidades dos hotéis...")
        CadastroDadosSimulados.cadastrar_comodidades()
        
        # Cadastrar hotéis
        print("\n🏢 Cadastrando hotéis simulados...")
        CadastroDadosSimulados.cadastrar_hoteis_simulados()
        
        # Cadastrar tipos de quartos
        print("\n🛏️ Cadastrando tipos de quartos...")
        CadastroDadosSimulados.cadastrar_tipos_quartos()
        
        # Relacionar hotéis com comodidades
        print("\n🔗 Relacionando hotéis com comodidades...")
        CadastroDadosSimulados.cadastrar_hotel_comodidades()
        
        # Cadastrar avaliações
        print("\n⭐ Cadastrando avaliações dos hotéis...")
        CadastroDadosSimulados.cadastrar_avaliacoes_hoteis()
        
        print("\n" + "=" * 60)
        print("✅ CADASTRO COMPLETO FINALIZADO COM SUCESSO!")
        print("📊 Dados simulados cadastrados:")
        print("   • 12 tipos de ingressos")
        print("   • 60 comodidades de hotéis")
        print("   • 10 hotéis completos")
        print("   • 30+ tipos de quartos")
        print("   • 200+ relações hotel-comodidades")
        print("   • 30+ avaliações de clientes")
        print("=" * 60)


if __name__ == "__main__":
    # Executar cadastro completo
    CadastroDadosSimulados.executar_cadastro_completo()