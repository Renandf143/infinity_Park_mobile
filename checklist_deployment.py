#!/usr/bin/env python3
"""
Lista de Verificação - Infinity Park
Verifica dependências, arquivos e compatibilidade para execução em qualquer ambiente
"""

import os
import sys
import sqlite3
import importlib
from pathlib import Path

class InfinityParkChecker:
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.success = []
        
    def log_error(self, message):
        self.errors.append(f"❌ ERRO: {message}")
        print(f"❌ ERRO: {message}")
    
    def log_warning(self, message):
        self.warnings.append(f"⚠️ AVISO: {message}")
        print(f"⚠️ AVISO: {message}")
    
    def log_success(self, message):
        self.success.append(f"✅ OK: {message}")
        print(f"✅ OK: {message}")
    
    def check_python_version(self):
        """Verifica versão do Python"""
        print("\n🔍 Verificando versão do Python...")
        version = sys.version_info
        
        if version.major == 3 and version.minor >= 8:
            self.log_success(f"Python {version.major}.{version.minor}.{version.micro}")
        else:
            self.log_error(f"Python {version.major}.{version.minor} não suportado. Requer Python 3.8+")
    
    def check_dependencies(self):
        """Verifica dependências Python"""
        print("\n🔍 Verificando dependências...")
        
        required_packages = [
            'kivy',
            'kivymd',
            'sqlite3',
            'hashlib',
            'datetime',
            'json',
            'os',
            'sys',
            'pathlib'
        ]
        
        for package in required_packages:
            try:
                if package in ['sqlite3', 'hashlib', 'datetime', 'json', 'os', 'sys', 'pathlib']:
                    # Módulos built-in
                    importlib.import_module(package)
                    self.log_success(f"Módulo {package} (built-in)")
                else:
                    importlib.import_module(package)
                    self.log_success(f"Pacote {package} instalado")
            except ImportError:
                self.log_error(f"Pacote {package} não encontrado")
                if package == 'kivy':
                    print("   Instale com: pip install kivy")
                elif package == 'kivymd':
                    print("   Instale com: pip install kivymd")
    
    def check_database(self):
        """Verifica banco de dados"""
        print("\n🔍 Verificando banco de dados...")
        
        db_path = "infinity.db"
        if not os.path.exists(db_path):
            self.log_error(f"Banco de dados {db_path} não encontrado")
            return
        
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Verificar tabelas essenciais
            essential_tables = [
                'usuarios', 'atracoes', 'shows_eventos', 
                'hoteis', 'tipos_ingressos', 'locais_parque'
            ]
            
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            existing_tables = [row[0] for row in cursor.fetchall()]
            
            for table in essential_tables:
                if table in existing_tables:
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    count = cursor.fetchone()[0]
                    self.log_success(f"Tabela {table} ({count} registros)")
                else:
                    self.log_warning(f"Tabela {table} não encontrada")
            
            # Verificar tabela de admin
            admin_tables = ['admin_users', 'administradores']
            admin_found = False
            for admin_table in admin_tables:
                if admin_table in existing_tables:
                    cursor.execute(f"SELECT COUNT(*) FROM {admin_table}")
                    count = cursor.fetchone()[0]
                    self.log_success(f"Tabela admin {admin_table} ({count} usuários)")
                    admin_found = True
                    break
            
            if not admin_found:
                self.log_error("Nenhuma tabela de administradores encontrada")
            
            conn.close()
            
        except Exception as e:
            self.log_error(f"Erro ao acessar banco: {e}")
    
    def check_main_files(self):
        """Verifica arquivos principais"""
        print("\n🔍 Verificando arquivos principais...")
        
        main_files = [
            'main.py',
            'admin_panel_infinity.py',
            'config.py'
        ]
        
        for file in main_files:
            if os.path.exists(file):
                size = os.path.getsize(file)
                self.log_success(f"Arquivo {file} ({size} bytes)")
            else:
                if file == 'main.py':
                    self.log_error(f"Arquivo principal {file} não encontrado")
                else:
                    self.log_warning(f"Arquivo {file} não encontrado")
    
    def check_kv_files(self):
        """Verifica arquivos KV"""
        print("\n🔍 Verificando arquivos KV...")
        
        kv_dir = "kv"
        if not os.path.exists(kv_dir):
            self.log_warning("Diretório kv/ não encontrado")
            return
        
        kv_files = [
            'principal.kv',
            'cardapio_restaurante.kv',
            'admin_panel.kv'
        ]
        
        for kv_file in kv_files:
            kv_path = os.path.join(kv_dir, kv_file)
            if os.path.exists(kv_path):
                size = os.path.getsize(kv_path)
                self.log_success(f"Arquivo KV {kv_file} ({size} bytes)")
            else:
                self.log_warning(f"Arquivo KV {kv_file} não encontrado")
    
    def check_assets(self):
        """Verifica assets (imagens, vídeos)"""
        print("\n🔍 Verificando assets...")
        
        assets_dir = "assets"
        if not os.path.exists(assets_dir):
            self.log_warning("Diretório assets/ não encontrado")
            return
        
        # Verificar estrutura de diretórios
        expected_dirs = [
            'imagens',
            'videos',
            'icons'
        ]
        
        for dir_name in expected_dirs:
            dir_path = os.path.join(assets_dir, dir_name)
            if os.path.exists(dir_path):
                files_count = len([f for f in os.listdir(dir_path) if os.path.isfile(os.path.join(dir_path, f))])
                self.log_success(f"Diretório {dir_name}/ ({files_count} arquivos)")
            else:
                self.log_warning(f"Diretório {dir_name}/ não encontrado")
        
        # Verificar imagens críticas
        critical_images = [
            'assets/imagens/logo.png',
            'assets/imagens/background.jpg',
            'assets/icons/app_icon.png'
        ]
        
        for img_path in critical_images:
            if os.path.exists(img_path):
                size = os.path.getsize(img_path)
                self.log_success(f"Imagem crítica {os.path.basename(img_path)} ({size} bytes)")
            else:
                self.log_warning(f"Imagem crítica {img_path} não encontrada")
    
    def check_system_compatibility(self):
        """Verifica compatibilidade do sistema"""
        print("\n🔍 Verificando compatibilidade do sistema...")
        
        # Sistema operacional
        import platform
        os_name = platform.system()
        os_version = platform.release()
        
        self.log_success(f"Sistema: {os_name} {os_version}")
        
        # Arquitetura
        arch = platform.machine()
        self.log_success(f"Arquitetura: {arch}")
        
        # Verificar variáveis de ambiente importantes
        env_vars = ['PATH', 'PYTHONPATH']
        for var in env_vars:
            if var in os.environ:
                self.log_success(f"Variável {var} definida")
            else:
                self.log_warning(f"Variável {var} não definida")
    
    def check_permissions(self):
        """Verifica permissões de arquivos"""
        print("\n🔍 Verificando permissões...")
        
        # Verificar permissão de escrita no diretório atual
        if os.access('.', os.W_OK):
            self.log_success("Permissão de escrita no diretório atual")
        else:
            self.log_error("Sem permissão de escrita no diretório atual")
        
        # Verificar permissão de leitura no banco
        if os.path.exists('infinity.db'):
            if os.access('infinity.db', os.R_OK):
                self.log_success("Permissão de leitura no banco de dados")
            else:
                self.log_error("Sem permissão de leitura no banco de dados")
            
            if os.access('infinity.db', os.W_OK):
                self.log_success("Permissão de escrita no banco de dados")
            else:
                self.log_error("Sem permissão de escrita no banco de dados")
    
    def create_missing_directories(self):
        """Cria diretórios ausentes"""
        print("\n🔧 Criando diretórios ausentes...")
        
        dirs_to_create = [
            'assets',
            'assets/imagens',
            'assets/videos',
            'assets/icons',
            'kv',
            'logs',
            'backups'
        ]
        
        for dir_path in dirs_to_create:
            if not os.path.exists(dir_path):
                try:
                    os.makedirs(dir_path, exist_ok=True)
                    self.log_success(f"Diretório {dir_path} criado")
                except Exception as e:
                    self.log_error(f"Erro ao criar {dir_path}: {e}")
            else:
                self.log_success(f"Diretório {dir_path} já existe")
    
    def generate_report(self):
        """Gera relatório final"""
        print("\n" + "="*60)
        print("📋 RELATÓRIO FINAL")
        print("="*60)
        
        print(f"\n✅ SUCESSOS ({len(self.success)}):")
        for success in self.success:
            print(f"  {success}")
        
        print(f"\n⚠️ AVISOS ({len(self.warnings)}):")
        for warning in self.warnings:
            print(f"  {warning}")
        
        print(f"\n❌ ERROS ({len(self.errors)}):")
        for error in self.errors:
            print(f"  {error}")
        
        # Status geral
        if len(self.errors) == 0:
            if len(self.warnings) == 0:
                print(f"\n🎉 SISTEMA PRONTO PARA EXECUÇÃO!")
                print("   Todos os requisitos foram atendidos.")
            else:
                print(f"\n✅ SISTEMA FUNCIONAL COM AVISOS")
                print("   O sistema deve funcionar, mas alguns recursos podem estar limitados.")
        else:
            print(f"\n🚫 SISTEMA COM PROBLEMAS CRÍTICOS")
            print("   Corrija os erros antes de executar o sistema.")
        
        return len(self.errors) == 0
    
    def run_full_check(self):
        """Executa verificação completa"""
        print("🔍 INFINITY PARK - VERIFICAÇÃO DE SISTEMA")
        print("="*60)
        
        self.check_python_version()
        self.check_dependencies()
        self.check_database()
        self.check_main_files()
        self.check_kv_files()
        self.check_assets()
        self.check_system_compatibility()
        self.check_permissions()
        self.create_missing_directories()
        
        return self.generate_report()

def main():
    """Função principal"""
    checker = InfinityParkChecker()
    success = checker.run_full_check()
    
    if success:
        print(f"\n🚀 Para executar o sistema:")
        print(f"   python main.py")
        print(f"   python admin_panel_infinity.py")
    else:
        print(f"\n🔧 Corrija os erros listados acima antes de continuar.")
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())