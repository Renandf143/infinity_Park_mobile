# Sistema de Traduções - Infinity Park
# Suporte para Português e Inglês

class TranslationManager:
    """Gerenciador de traduções para múltiplos idiomas"""
    
    def __init__(self):
        self.current_language = "pt"  # Idioma padrão: português
        self.translations = {
            "pt": {
                # Tela de Configurações
                "settings": "Configurações",
                "notifications": "Notificações",
                "promotions_offers": "Promoções e Ofertas",
                "promotions_desc": "Receber notificações sobre promoções",
                "shows_events": "Shows e Eventos",
                "shows_desc": "Atualizações sobre shows e eventos",
                "booking_reminders": "Lembretes de Reserva",
                "booking_desc": "Lembretes sobre suas reservas",
                "privacy": "Privacidade",
                "privacy_policy": "Política de Privacidade",
                "terms_of_use": "Termos de Uso",
                "about_app": "Sobre o App",
                "app_version": "Versão do App",
                "language": "Idioma",
                "change_password": "Alterar Senha",
                "account_security": "Segurança da Conta",
                
                # Tela de Alteração de Senha
                "change_password_title": "Alterar Senha",
                "change_password_desc": "Atualize sua senha para manter sua conta segura. Sua nova senha deve ter pelo menos 8 caracteres.",
                "current_password": "Senha Atual",
                "current_password_hint": "Digite sua senha atual",
                "new_password": "Nova Senha",
                "new_password_hint": "Digite sua nova senha",
                "confirm_password": "Confirmar Nova Senha",
                "confirm_password_hint": "Confirme sua nova senha",
                "password_requirements": "Requisitos de senha:",
                "min_8_chars": "Mínimo de 8 caracteres",
                "min_1_uppercase": "Pelo menos 1 letra maiúscula",
                "min_1_number": "Pelo menos 1 número",
                "min_1_special": "Pelo menos 1 caractere especial",
                "save_new_password": "Salvar Nova Senha",
                "cancel": "Cancelar",
                
                # Tela de Idioma
                "language_title": "Idioma",
                "language_desc": "Selecione o idioma de sua preferência",
                "portuguese": "Português",
                "english": "English",
                "spanish": "Español",
                "french": "Français",
                "german": "Deutsch",
                "language_note": "O idioma selecionado será aplicado a todos os elementos do aplicativo Infinity Park.",
                "save": "Salvar",
                
                # Mensagens de Validação
                "password_too_short": "A senha deve ter pelo menos 8 caracteres",
                "password_no_uppercase": "A senha deve conter pelo menos uma letra maiúscula",
                "password_no_number": "A senha deve conter pelo menos um número",
                "password_no_special": "A senha deve conter pelo menos um caractere especial",
                "passwords_dont_match": "As senhas não coincidem",
                "current_password_wrong": "Senha atual incorreta",
                "password_changed_success": "Senha alterada com sucesso!",
                "fill_all_fields": "Preencha todos os campos",
                "language_changed": "Idioma alterado com sucesso!",
                
                # Navegação
                "home": "Início",
                "map": "Mapa",
                "tickets": "Ingressos",
                "account": "Conta",
                "attractions": "Atrações",
                "favorites": "Favoritos",
                "back": "Voltar",
                
                # Geral
                "yes": "Sim",
                "no": "Não",
                "ok": "OK",
                "error": "Erro",
                "success": "Sucesso",
                "warning": "Aviso",
                "info": "Informação"
            },
            
            "en": {
                # Settings Screen
                "settings": "Settings",
                "notifications": "Notifications",
                "promotions_offers": "Promotions & Offers",
                "promotions_desc": "Receive notifications about promotions",
                "shows_events": "Shows & Events",
                "shows_desc": "Updates about shows and events",
                "booking_reminders": "Booking Reminders",
                "booking_desc": "Reminders about your bookings",
                "privacy": "Privacy",
                "privacy_policy": "Privacy Policy",
                "terms_of_use": "Terms of Use",
                "about_app": "About App",
                "app_version": "App Version",
                "language": "Language",
                "change_password": "Change Password",
                "account_security": "Account Security",
                
                # Change Password Screen
                "change_password_title": "Change Password",
                "change_password_desc": "Update your password to keep your account secure. Your new password must be at least 8 characters long.",
                "current_password": "Current Password",
                "current_password_hint": "Enter your current password",
                "new_password": "New Password",
                "new_password_hint": "Enter your new password",
                "confirm_password": "Confirm New Password",
                "confirm_password_hint": "Confirm your new password",
                "password_requirements": "Password requirements:",
                "min_8_chars": "Minimum 8 characters",
                "min_1_uppercase": "At least 1 uppercase letter",
                "min_1_number": "At least 1 number",
                "min_1_special": "At least 1 special character",
                "save_new_password": "Save New Password",
                "cancel": "Cancel",
                
                # Language Screen
                "language_title": "Language",
                "language_desc": "Select your preferred language",
                "portuguese": "Português",
                "english": "English",
                "spanish": "Español",
                "french": "Français",
                "german": "Deutsch",
                "language_note": "The selected language will be applied to all elements of the Infinity Park application.",
                "save": "Save",
                
                # Validation Messages
                "password_too_short": "Password must be at least 8 characters long",
                "password_no_uppercase": "Password must contain at least one uppercase letter",
                "password_no_number": "Password must contain at least one number",
                "password_no_special": "Password must contain at least one special character",
                "passwords_dont_match": "Passwords do not match",
                "current_password_wrong": "Current password is incorrect",
                "password_changed_success": "Password changed successfully!",
                "fill_all_fields": "Please fill in all fields",
                "language_changed": "Language changed successfully!",
                
                # Navigation
                "home": "Home",
                "map": "Map",
                "tickets": "Tickets",
                "account": "Account",
                "attractions": "Attractions",
                "favorites": "Favorites",
                "back": "Back",
                
                # General
                "yes": "Yes",
                "no": "No",
                "ok": "OK",
                "error": "Error",
                "success": "Success",
                "warning": "Warning",
                "info": "Information"
            }
        }
    
    def set_language(self, language_code):
        """Define o idioma atual"""
        if language_code in self.translations:
            self.current_language = language_code
            return True
        return False
    
    def get_language(self):
        """Retorna o idioma atual"""
        return self.current_language
    
    def get_text(self, key):
        """Retorna o texto traduzido para a chave especificada"""
        try:
            return self.translations[self.current_language].get(key, key)
        except KeyError:
            return key
    
    def get_available_languages(self):
        """Retorna lista de idiomas disponíveis"""
        return [
            {"code": "pt", "name": "Português", "flag": "🇧🇷"},
            {"code": "en", "name": "English", "flag": "🇺🇸"}
        ]

# Instância global do gerenciador de traduções
translation_manager = TranslationManager()

def get_text(key):
    """Função helper para obter texto traduzido"""
    return translation_manager.get_text(key)

def set_language(language_code):
    """Função helper para definir idioma"""
    return translation_manager.set_language(language_code)

def get_current_language():
    """Função helper para obter idioma atual"""
    return translation_manager.get_language()