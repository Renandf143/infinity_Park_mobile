#!/usr/bin/env python3
"""
Configurações do Infinity Park
"""

# Configurações do banco de dados
DATABASE_CONFIG = {
    'name': 'infinity.db',
    'backup_interval': 3600,  # Backup a cada hora (em segundos)
    'max_backups': 24  # Manter 24 backups (24 horas)
}

# Configurações do simulador
SIMULATOR_CONFIG = {
    'enabled': True,
    'min_interval': 10,  # Mínimo 10 segundos entre atividades
    'max_interval': 60,  # Máximo 60 segundos entre atividades
    'activities': {
        'nova_compra': 0.4,      # 40% chance
        'novo_usuario': 0.2,     # 20% chance
        'atualizar_tempo_espera': 0.3,  # 30% chance
        'mudanca_status_atracao': 0.1   # 10% chance
    }
}

# Configurações da interface
UI_CONFIG = {
    'theme': 'Light',
    'primary_color': 'Blue',
    'window_size': (375, 812),
    'min_window_size': (320, 568),
    'language': 'pt_BR',
    'date_format': '%d/%m/%Y',
    'time_format': '%H:%M',
    'currency_symbol': 'R$'
}

# Configurações de notificações
NOTIFICATIONS_CONFIG = {
    'enabled': True,
    'email_notifications': False,  # Desabilitado por padrão
    'push_notifications': True,
    'alert_thresholds': {
        'tempo_espera_alto': 45,
        'capacidade_alta': 80,  # Percentual
        'vendas_baixas': 5,     # Por dia
        'usuarios_inativos': 7  # Dias
    }
}

def get_config(section=None):
    """Retorna configuração específica ou todas as configurações"""
    configs = {
        'database': DATABASE_CONFIG,
        'simulator': SIMULATOR_CONFIG,
        'ui': UI_CONFIG,
        'notifications': NOTIFICATIONS_CONFIG
    }
    
    if section:
        return configs.get(section, {})
    return configs

def update_config(section, key, value):
    """Atualiza uma configuração específica"""
    configs = get_config()
    if section in configs and key in configs[section]:
        configs[section][key] = value
        return True
    return False

if __name__ == "__main__":
    # Teste das configurações
    print("🔧 Configurações do Infinity Park")
    print("=" * 50)
    
    for section_name, config in get_config().items():
        print(f"\n📋 {section_name.upper()}:")
        for key, value in config.items():
            print(f"   • {key}: {value}")