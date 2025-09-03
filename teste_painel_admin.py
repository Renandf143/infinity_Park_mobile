#!/usr/bin/env python3
"""
Teste do Painel Administrativo - Infinity Park
Script para testar e popular dados no painel administrativo
"""

import sqlite3
import datetime
import random
import hashlib
from painel_administrativo import DatabaseAdmin


def popular_dados_teste():
    """Popula o banco com dados de teste para demonstração do painel atualizado"""
    try:
        conn = sqlite3.connect("infinity.db")
        cursor = conn.cursor()
        
        print("🔄 Populando dados de teste para painel atualizado...")
        
        # Adicionar mais administradores
        admins_teste = [
            ("João Silva", "joao@infinitypark.com", "senha123", "admin"),
            ("Maria Santos", "maria@infinitypark.com", "senha123", "operador"),
            ("Carlos Oliveira", "carlos@infinitypark.com", "senha123", "supervisor"),
            ("Ana Costa", "ana@infinitypark.com", "senha123", "gerente"),
            ("Pedro Lima", "pedro@infinitypark.com", "senha123", "analista")
        ]
        
        for nome, email, senha, nivel in admins_teste:
            senha_hash = hashlib.sha256(senha.encode()).hexdigest()
            try:
                cursor.execute("""
                    INSERT INTO administradores (nome, email, senha_hash, nivel_acesso)
                    VALUES (?, ?, ?, ?)
                """, (nome, email, senha_hash, nivel))
            except sqlite3.IntegrityError:
                print(f"⚠️ Admin {email} já existe")
        
        # Adicionar mais usuários de teste com dados mais realistas
        usuarios_teste = [
            ("Ana Costa Silva", "ana.costa@email.com", "cliente"),
            ("Pedro Lima Santos", "pedro.lima@email.com", "vip"),
            ("Sofia Mendes Oliveira", "sofia.mendes@email.com", "cliente"),
            ("Lucas Ferreira Rocha", "lucas.ferreira@email.com", "cliente"),
            ("Camila Rocha Alves", "camila.rocha@email.com", "vip"),
            ("Roberto Carlos Souza", "roberto.carlos@email.com", "cliente"),
            ("Juliana Pereira Costa", "juliana.pereira@email.com", "cliente"),
            ("Fernando Silva Lima", "fernando.silva@email.com", "vip"),
            ("Mariana Santos Oliveira", "mariana.santos@email.com", "cliente"),
            ("Gabriel Alves Ferreira", "gabriel.alves@email.com", "cliente"),
            ("Larissa Costa Mendes", "larissa.costa@email.com", "cliente"),
            ("Rafael Oliveira Santos", "rafael.oliveira@email.com", "vip"),
            ("Beatriz Lima Rocha", "beatriz.lima@email.com", "cliente"),
            ("Thiago Ferreira Silva", "thiago.ferreira@email.com", "cliente"),
            ("Amanda Santos Costa", "amanda.santos@email.com", "cliente")
        ]
        
        for nome, email, tipo in usuarios_teste:
            senha_hash = hashlib.sha256("123456".encode()).hexdigest()
            try:
                cursor.execute("""
                    INSERT INTO usuarios (nome, email, senha, tipo_usuario, data_cadastro)
                    VALUES (?, ?, ?, ?, ?)
                """, (nome, email, senha_hash, tipo, datetime.datetime.now()))
            except sqlite3.IntegrityError:
                print(f"⚠️ Usuário {email} já existe")
        
        # Adicionar transações de teste mais realistas (últimos 30 dias)
        cursor.execute("SELECT id FROM ingressos WHERE ativo = 1")
        ingressos_ids = [row[0] for row in cursor.fetchall()]
        
        cursor.execute("SELECT id FROM usuarios LIMIT 20")
        usuarios_ids = [row[0] for row in cursor.fetchall()]
        
        if ingressos_ids and usuarios_ids:
            # Criar mais transações para dados mais realistas
            for i in range(150):  # 150 transações de teste
                dias_atras = random.randint(0, 30)
                data_compra = datetime.datetime.now() - datetime.timedelta(days=dias_atras)
                
                ingresso_id = random.choice(ingressos_ids)
                usuario_id = random.choice(usuarios_ids)
                quantidade = random.randint(1, 4)
                
                # Buscar valor do ingresso
                cursor.execute("SELECT valor FROM ingressos WHERE id = ?", (ingresso_id,))
                valor_unitario = cursor.fetchone()[0]
                
                valor_total = valor_unitario * quantidade + 10.00  # Taxa de serviço
                
                codigo_compra = f"INF{random.randint(1000000, 9999999)}"
                
                try:
                    cursor.execute("""
                        INSERT INTO transacoes (
                            codigo_compra, comprador_id, ingresso_id, quantidade,
                            valor_unitario, valor_total, taxa_servico, metodo_pagamento,
                            status_pagamento, data_compra, data_validade
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        codigo_compra, usuario_id, ingresso_id, quantidade,
                        valor_unitario, valor_total, 10.00, "cartao",
                        "aprovado", data_compra, data_compra.date() + datetime.timedelta(days=1)
                    ))
                except sqlite3.IntegrityError:
                    pass  # Código já existe
        
        # Adicionar logs de atividades
        cursor.execute("SELECT id FROM administradores LIMIT 3")
        admin_ids = [row[0] for row in cursor.fetchall()]
        
        atividades_teste = [
            "Login no sistema",
            "Alteração de status de atração",
            "Criação de novo ingresso",
            "Atualização de configuração",
            "Visualização de relatório",
            "Backup do sistema",
            "Alteração de preço",
            "Cadastro de usuário"
        ]
        
        for i in range(20):
            admin_id = random.choice(admin_ids) if admin_ids else 1
            acao = random.choice(atividades_teste)
            data_acao = datetime.datetime.now() - datetime.timedelta(hours=random.randint(0, 72))
            
            cursor.execute("""
                INSERT INTO logs_atividades (admin_id, acao, data_acao)
                VALUES (?, ?, ?)
            """, (admin_id, acao, data_acao))
        
        # Atualizar tempos de espera das atrações de forma mais realista
        cursor.execute("SELECT id, nome FROM atracoes")
        atracoes_data = cursor.fetchall()
        
        for atracao_id, nome in atracoes_data:
            # Tempos mais realistas baseados no tipo de atração
            if "Radical" in nome or "Montanha" in nome or "Torre" in nome:
                novo_tempo = random.randint(25, 50)  # Atrações radicais têm mais fila
            elif "Família" in nome or "Carrossel" in nome:
                novo_tempo = random.randint(5, 20)   # Atrações familiares têm menos fila
            elif "Aquático" in nome:
                novo_tempo = random.randint(15, 35)  # Atrações aquáticas têm fila média
            else:
                novo_tempo = random.randint(10, 30)  # Outras atrações
            
            # Algumas atrações podem estar em manutenção
            if random.random() < 0.1:  # 10% chance de manutenção
                status = "manutencao"
                novo_tempo = 0
            else:
                status = "ativo"
            
            cursor.execute("""
                UPDATE atracoes 
                SET tempo_espera = ?, status = ?
                WHERE id = ?
            """, (novo_tempo, status, atracao_id))
        
        conn.commit()
        conn.close()
        
        print("✅ Dados de teste populados com sucesso!")
        print("\n📊 Resumo dos dados criados:")
        print(f"   • {len(admins_teste)} administradores adicionais")
        print(f"   • {len(usuarios_teste)} usuários de teste")
        print(f"   • 50 transações simuladas")
        print(f"   • 20 logs de atividades")
        print(f"   • Tempos de espera atualizados")
        
    except sqlite3.Error as e:
        print(f"❌ Erro ao popular dados de teste: {e}")


def verificar_dados():
    """Verifica os dados existentes no banco"""
    try:
        conn = sqlite3.connect("infinity.db")
        cursor = conn.cursor()
        
        print("\n🔍 Verificando dados existentes:")
        
        # Contar registros
        tabelas = [
            ("administradores", "Administradores"),
            ("usuarios", "Usuários"),
            ("atracoes", "Atrações"),
            ("ingressos", "Tipos de Ingressos"),
            ("transacoes", "Transações"),
            ("logs_atividades", "Logs de Atividades")
        ]
        
        for tabela, nome in tabelas:
            cursor.execute(f"SELECT COUNT(*) FROM {tabela}")
            count = cursor.fetchone()[0]
            print(f"   • {nome}: {count} registros")
        
        # Mostrar estatísticas
        cursor.execute("""
            SELECT COUNT(*) FROM transacoes 
            WHERE DATE(data_compra) = DATE('now')
        """)
        vendas_hoje = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT COALESCE(SUM(valor_total), 0) FROM transacoes 
            WHERE DATE(data_compra) = DATE('now')
        """)
        receita_hoje = cursor.fetchone()[0]
        
        print(f"\n💰 Estatísticas do dia:")
        print(f"   • Vendas hoje: {vendas_hoje}")
        print(f"   • Receita hoje: R$ {receita_hoje:.2f}")
        
        conn.close()
        
    except sqlite3.Error as e:
        print(f"❌ Erro ao verificar dados: {e}")


def limpar_dados_teste():
    """Remove dados de teste (mantém estrutura e dados essenciais)"""
    try:
        conn = sqlite3.connect("infinity.db")
        cursor = conn.cursor()
        
        print("🧹 Limpando dados de teste...")
        
        # Manter apenas o admin principal
        cursor.execute("""
            DELETE FROM administradores 
            WHERE email != 'admin@infinitypark.com'
        """)
        
        # Limpar logs antigos
        cursor.execute("""
            DELETE FROM logs_atividades 
            WHERE data_acao < DATE('now', '-7 days')
        """)
        
        # Limpar transações de teste
        cursor.execute("DELETE FROM transacoes")
        
        conn.commit()
        conn.close()
        
        print("✅ Dados de teste removidos!")
        
    except sqlite3.Error as e:
        print(f"❌ Erro ao limpar dados: {e}")


def main():
    """Função principal do script de teste"""
    print("🧪 Script de Teste - Painel Administrativo")
    print("=" * 50)
    
    # Inicializar banco
    DatabaseAdmin.inicializar_tabelas_admin()
    
    # Verificar dados atuais
    verificar_dados()
    
    # Menu de opções
    print("\n📋 Opções disponíveis:")
    print("1. Popular dados de teste")
    print("2. Verificar dados existentes")
    print("3. Limpar dados de teste")
    print("4. Sair")
    
    while True:
        try:
            opcao = input("\n🔢 Escolha uma opção (1-4): ").strip()
            
            if opcao == "1":
                popular_dados_teste()
            elif opcao == "2":
                verificar_dados()
            elif opcao == "3":
                limpar_dados_teste()
            elif opcao == "4":
                print("👋 Saindo...")
                break
            else:
                print("❌ Opção inválida!")
                
        except KeyboardInterrupt:
            print("\n👋 Saindo...")
            break
        except Exception as e:
            print(f"❌ Erro: {e}")


if __name__ == "__main__":
    main()