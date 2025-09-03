#!/usr/bin/env python3
"""
Script simplificado para popular o banco de dados
"""

import sqlite3
import time

def popular_banco():
    """Popula o banco com dados simulados"""
    try:
        # Aguardar um pouco para garantir que não há conexões ativas
        time.sleep(2)
        
        conn = sqlite3.connect("infinity.db", timeout=30.0)
        cursor = conn.cursor()
        
        print("🚀 Populando banco de dados com dados simulados...")
        
        # Verificar se já existem dados
        cursor.execute("SELECT COUNT(*) FROM ingressos")
        ingressos_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM hoteis")
        hoteis_count = cursor.fetchone()[0]
        
        if ingressos_count > 0 and hoteis_count > 0:
            print(f"✅ Banco já possui dados: {ingressos_count} ingressos e {hoteis_count} hotéis")
            conn.close()
            return
        
        # Limpar dados existentes se necessário
        if ingressos_count > 0 or hoteis_count > 0:
            print("🧹 Limpando dados existentes...")
            cursor.execute("DELETE FROM ingressos")
            cursor.execute("DELETE FROM hoteis")
            cursor.execute("DELETE FROM comodidades")
        
        # Inserir ingressos básicos
        print("📋 Inserindo ingressos...")
        ingressos = [
            ("Ingresso Diário Adulto", "Acesso completo ao parque por 1 dia", 129.90, "diario_adulto", "• Acesso a todas as atrações\n• Shows inclusos\n• Válido por 1 dia", 1, 1, "assets/images/ingressos/diario_adulto.png"),
            ("Ingresso Diário Criança", "Ingresso especial para crianças de 3 a 11 anos", 89.90, "diario_crianca", "• Acesso a todas as atrações\n• Desconto de 30%\n• Área kids especial", 1, 1, "assets/images/ingressos/diario_crianca.png"),
            ("Ingresso VIP Premium", "Experiência premium com acesso prioritário", 249.90, "vip_premium", "• Acesso prioritário\n• Entrada VIP\n• Descontos em restaurantes", 1, 1, "assets/images/ingressos/vip_premium.png"),
            ("Passe Semanal", "Acesso ilimitado por 7 dias", 449.90, "passe_semanal", "• Acesso por 7 dias\n• Descontos especiais\n• Eventos inclusos", 7, 1, "assets/images/ingressos/passe_semanal.png"),
            ("Passe Anual Gold", "Acesso ilimitado por 365 dias", 1899.90, "passe_anual", "• Acesso ilimitado por 1 ano\n• Todos os benefícios VIP\n• Eventos exclusivos", 365, 1, "assets/images/ingressos/passe_anual.png")
        ]
        
        cursor.executemany("""
            INSERT INTO ingressos (nome, descricao, valor, tipo, beneficios, validade_dias, ativo, imagem_path)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, ingressos)
        
        # Inserir comodidades básicas
        print("🏨 Inserindo comodidades...")
        comodidades = [
            ("Wi-Fi Gratuito", "wifi", "Internet", "Internet sem fio gratuita"),
            ("Piscina", "pool", "Lazer", "Piscina para relaxamento"),
            ("Academia", "dumbbell", "Fitness", "Academia completa"),
            ("Restaurante", "silverware-fork-knife", "Alimentação", "Restaurante no local"),
            ("Spa", "spa", "Bem-estar", "Serviços de spa"),
            ("Estacionamento", "car", "Transporte", "Estacionamento gratuito"),
            ("Pet Friendly", "dog", "Serviços", "Aceita animais"),
            ("Room Service", "room-service", "Serviços", "Serviço de quarto 24h"),
            ("Bar", "glass-cocktail", "Alimentação", "Bar e lounge"),
            ("Ar Condicionado", "air-conditioner", "Conforto", "Ar condicionado")
        ]
        
        cursor.executemany("""
            INSERT INTO comodidades (nome, icone, categoria, descricao)
            VALUES (?, ?, ?, ?)
        """, comodidades)
        
        # Inserir hotéis
        print("🏢 Inserindo hotéis...")
        hoteis = [
            ("Infinity Palace Resort & Spa", "O mais luxuoso resort do complexo", "Dentro do Parque", "Av. Infinity Palace, 1", 1299.00, 4.9, 567, "Ultra Luxury", "(11) 3000-0001", "reservas@infinitypalace.com", "www.infinitypalace.com", "16:00", "12:00", "Check-in: 16:00 | Check-out: 12:00", -23.5500, -46.6330, 1),
            ("Grand Infinity Resort & Spa", "Resort 5 estrelas com spa premiado", "Dentro do Parque", "Av. Infinity Park, 1000", 899.00, 4.8, 1234, "Luxury Resort", "(11) 3000-1000", "reservas@grandinfinity.com", "www.grandinfinity.com", "15:00", "11:00", "Check-in: 15:00 | Check-out: 11:00", -23.5505, -46.6333, 1),
            ("Infinity Grand Hotel", "Hotel moderno para executivos", "Entrada do Parque", "Av. Principal, 500", 679.00, 4.6, 892, "Business Hotel", "(11) 3000-2000", "contato@infinitygrand.com", "www.infinitygrand.com", "14:00", "12:00", "Check-in: 14:00 | Check-out: 12:00", -23.5515, -46.6343, 1),
            ("Infinity Family Resort", "Resort especial para famílias", "Vista do Parque", "Rua das Palmeiras, 200", 549.00, 4.7, 678, "Family Resort", "(11) 3000-3000", "reservas@infinityfamily.com", "www.infinityfamily.com", "15:00", "11:00", "Check-in: 15:00 | Check-out: 11:00", -23.5525, -46.6353, 1),
            ("Comfort Inn Express", "Hotel econômico com ótimo custo-benefício", "Próximo ao Parque", "Rua do Conforto, 80", 259.00, 4.3, 789, "Budget Hotel", "(11) 3000-6000", "reservas@comfort.com", "www.comfort.com", "14:00", "11:00", "Check-in: 14:00 | Check-out: 11:00", -23.5555, -46.6383, 1)
        ]
        
        cursor.executemany("""
            INSERT INTO hoteis (nome, descricao, localizacao, endereco, preco_medio, avaliacao, total_avaliacoes, categoria, telefone, email, site, check_in, check_out, politicas, latitude, longitude, ativo)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, hoteis)
        
        # Inserir tipos de quartos básicos
        print("🛏️ Inserindo tipos de quartos...")
        tipos_quartos = [
            # Palace Resort
            (1, "Suíte Presidencial", "A mais luxuosa acomodação", 2500.00, 4, 150.0, "Terraço, Jacuzzi, Mordomo 24h", "assets/images/rooms/presidencial.jpg"),
            (1, "Suíte Imperial", "Suíte de luxo com vista", 1800.00, 3, 100.0, "Vista panorâmica, Banheira", "assets/images/rooms/imperial.jpg"),
            
            # Grand Resort
            (2, "Suíte Executiva", "Suíte com sala de estar", 1100.00, 3, 70.0, "Sala de estar, Vista parque", "assets/images/rooms/suite_exec.jpg"),
            (2, "Quarto Deluxe", "Quarto elegante", 750.00, 2, 45.0, "Vista jardim, Cama king", "assets/images/rooms/deluxe.jpg"),
            
            # Grand Hotel
            (3, "Suíte Business", "Suíte executiva", 850.00, 2, 55.0, "Escritório, Sala reunião", "assets/images/rooms/business.jpg"),
            (3, "Quarto Executivo", "Quarto moderno", 620.00, 2, 40.0, "Mesa executiva, Vista cidade", "assets/images/rooms/executivo.jpg"),
            
            # Family Resort
            (4, "Suíte Família Premium", "Suíte para famílias", 720.00, 6, 80.0, "2 quartos, Área de jogos", "assets/images/rooms/familia_premium.jpg"),
            (4, "Quarto Família", "Quarto espaçoso", 520.00, 4, 50.0, "Beliche, TV infantil", "assets/images/rooms/familia.jpg"),
            
            # Comfort Inn
            (5, "Quarto Standard", "Quarto confortável", 320.00, 2, 28.0, "Cama queen, Wi-Fi", "assets/images/rooms/standard.jpg"),
            (5, "Quarto Twin", "Quarto com duas camas", 280.00, 2, 26.0, "2 camas solteiro", "assets/images/rooms/twin.jpg")
        ]
        
        cursor.executemany("""
            INSERT INTO tipos_quartos (hotel_id, nome, descricao, preco_diaria, capacidade, area_m2, comodidades_quarto, imagem_path)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, tipos_quartos)
        
        # Relacionar hotéis com comodidades
        print("🔗 Relacionando hotéis com comodidades...")
        hotel_comodidades = [
            # Palace Resort - todas as comodidades
            (1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (1, 7), (1, 8), (1, 9), (1, 10),
            # Grand Resort - maioria das comodidades
            (2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (2, 6), (2, 8), (2, 9), (2, 10),
            # Grand Hotel - comodidades business
            (3, 1), (3, 3), (3, 4), (3, 6), (3, 8), (3, 9), (3, 10),
            # Family Resort - comodidades familiares
            (4, 1), (4, 2), (4, 4), (4, 6), (4, 7), (4, 9), (4, 10),
            # Comfort Inn - comodidades básicas
            (5, 1), (5, 6), (5, 9), (5, 10)
        ]
        
        cursor.executemany("""
            INSERT INTO hotel_comodidades (hotel_id, comodidade_id)
            VALUES (?, ?)
        """, hotel_comodidades)
        
        # Inserir algumas avaliações
        print("⭐ Inserindo avaliações...")
        avaliacoes = [
            (1, "Isabella R.", 5, "Experiência incrível! Hotel luxuoso com serviço impecável."),
            (1, "Eduardo M.", 5, "Melhor hotel que já me hospedei. Vale cada centavo!"),
            (2, "Ana Costa", 5, "Resort maravilhoso! Spa relaxante e localização perfeita."),
            (2, "Carlos E.", 4, "Muito bom hotel, mas preço um pouco alto."),
            (3, "Patricia O.", 5, "Ideal para negócios! Centro de convenções excelente."),
            (4, "Família Almeida", 5, "Perfeito para famílias! Crianças adoraram."),
            (5, "José Carlos", 4, "Excelente custo-benefício! Recomendo.")
        ]
        
        cursor.executemany("""
            INSERT INTO hotel_avaliacoes (hotel_id, nome_usuario, nota, comentario)
            VALUES (?, ?, ?, ?)
        """, avaliacoes)
        
        conn.commit()
        conn.close()
        
        print("✅ Banco de dados populado com sucesso!")
        print("📊 Dados inseridos:")
        print(f"   • {len(ingressos)} tipos de ingressos")
        print(f"   • {len(comodidades)} comodidades")
        print(f"   • {len(hoteis)} hotéis")
        print(f"   • {len(tipos_quartos)} tipos de quartos")
        print(f"   • {len(hotel_comodidades)} relações hotel-comodidades")
        print(f"   • {len(avaliacoes)} avaliações")
        
    except sqlite3.Error as e:
        print(f"❌ Erro ao popular banco: {e}")
    except Exception as e:
        print(f"❌ Erro geral: {e}")

if __name__ == "__main__":
    popular_banco()