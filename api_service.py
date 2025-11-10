"""
Servicio para generar licencias ESET
Encapsula la lógica del generador de licencias
"""
import sys
import os
import logging
import copy
import io
import contextlib

# Agregar rutas para importar módulos
# Primero intenta desde el directorio actual (api/modules)
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Luego intenta desde el directorio padre (raíz del proyecto)
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

# Importar módulos del proyecto original
from modules.EmailAPIs import *
from modules.EsetTools import EsetRegister as ER
from modules.EsetTools import EsetKeygen as EK
from modules.EsetTools import EsetProtectHubRegister as EPHR
from modules.EsetTools import EsetProtectHubKeygen as EPHK
from modules.EsetTools import IPBlockedException
from modules.SharedTools import *
from modules.WebDriverInstaller import WebDriverInstaller, GOOGLE_CHROME, MICROSOFT_EDGE, MOZILLA_FIREFOX, WATERFOX, APPLE_SAFARI

# Configuración por defecto
DEFAULT_EMAIL_API = 'emailfake'
AVAILABLE_EMAIL_APIS = ('1secmail', 'guerrillamail', 'developermail', 'mailticking', 'fakemail', 'inboxes', 'incognitomail', 'emailfake')
WEB_WRAPPER_EMAIL_APIS = ('guerrillamail', 'mailticking', 'fakemail', 'inboxes', 'incognitomail', 'emailfake')
EMAIL_API_CLASSES = {
    'guerrillamail': GuerRillaMailAPI,    
    '1secmail': OneSecEmailAPI,
    'developermail': DeveloperMailAPI,
    'mailticking': MailTickingAPI,
    'fakemail': FakeMailAPI,
    'inboxes': InboxesAPI,
    'incognitomail': IncognitoMailAPI,
    'emailfake': EmailFakeAPI,
}

class LicenseGeneratorService:
    """Servicio para generar licencias ESET"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
    def generate_license(self, license_type="key", email_api="emailfake", 
                        browser="auto_detect_browser", headless=True):
        """
        Genera una licencia ESET
        
        Args:
            license_type: Tipo de licencia (key, small_business_key, advanced_key, account, protecthub_account)
            email_api: API de email a utilizar
            browser: Navegador a utilizar
            headless: Ejecutar en modo headless
            
        Returns:
            dict: Resultado con los datos de la licencia o error
        """
        driver = None
        try:
            # Configurar argumentos
            args = {
                'auto_detect_browser': browser == 'auto_detect_browser',
                'chrome': browser == 'chrome',
                'firefox': browser == 'firefox',
                'waterfox': browser == 'waterfox',
                'edge': browser == 'edge',
                'safari': browser == 'safari',
                
                'key': license_type == 'key',
                'small_business_key': license_type == 'small_business_key',
                'advanced_key': license_type == 'advanced_key',
                'account': license_type == 'account',
                'protecthub_account': license_type == 'protecthub_account',
                
                'skip_webdriver_menu': True,
                'no_headless': not headless,
                'custom_browser_location': '',
                'email_api': email_api,
                'custom_email_api': False,
                'skip_update_check': True,
                'disable_progress_bar': True,
                'disable_output_file': True,
            }
            
            # Inicializar navegador
            browser_name = GOOGLE_CHROME
            custom_browser_location = None
            webdriver_installer = WebDriverInstaller(browser_name, custom_browser_location)
            
            if args['auto_detect_browser']:
                result = webdriver_installer.detect_installed_browser()
                if result is not None:
                    browser_name = result[0]
                    webdriver_installer = WebDriverInstaller(browser_name, custom_browser_location)
                else:
                    args['skip_webdriver_menu'] = True
            else:
                if args['chrome']:
                    browser_name = GOOGLE_CHROME
                elif args['firefox']:
                    browser_name = MOZILLA_FIREFOX
                elif args['waterfox']:
                    browser_name = WATERFOX
                elif args['edge']:
                    browser_name = MICROSOFT_EDGE
                elif args['safari']:
                    browser_name = APPLE_SAFARI
                webdriver_installer = WebDriverInstaller(browser_name, custom_browser_location)
            
            if browser_name == APPLE_SAFARI:
                args['skip_webdriver_menu'] = True
            
            # Inicializar webdriver
            webdriver_path = None
            if not args['skip_webdriver_menu']:
                try:
                    result = webdriver_installer.menu(args['disable_progress_bar'])
                    if result:
                        webdriver_path, custom_browser_location = result
                except Exception as e:
                    self.logger.warning(f"Error al instalar webdriver: {str(e)}, usando selenium-manager")
                    args['skip_webdriver_menu'] = True
            
            driver = initSeleniumWebDriver(
                browser_name, 
                webdriver_path, 
                custom_browser_location, 
                '',  # chrome_proxy_extension_path
                (not args['no_headless'])
            )
            
            if driver is None:
                raise RuntimeError(f'{browser_name} initialization error!')
            
            # Inicializar email API
            if args['email_api'] in WEB_WRAPPER_EMAIL_APIS:
                email_obj = EMAIL_API_CLASSES[args['email_api']](driver)
            else:
                email_obj = EMAIL_API_CLASSES[args['email_api']]()
            
            try:
                email_obj.init()
                if email_obj.email is None:
                    raise RuntimeError('Mail registration was not completed, try using a different Email API!')
            except Exception as e:
                raise RuntimeError(f'Error al inicializar email API: {str(e)}')
            
            # Generar contraseña
            e_passwd = dataGenerator(10)
            l_key = None
            l_name = None
            l_out_date = None
            obtained_from_site = False
            
            # ESET HOME
            if args['account'] or args['key'] or args['small_business_key']:
                ER_obj = ER(email_obj, e_passwd, driver)
                ER_obj.createAccount()
                ER_obj.confirmAccount()
                
                if args['key'] or args['small_business_key']:
                    EK_obj = EK(email_obj, driver, 'ESET HOME' if args['key'] else 'SMALL BUSINESS')
                    EK_obj.sendRequestForKey()
                    l_name, l_key, l_out_date = EK_obj.getLD()
            
            # ESET ProtectHub
            elif args['protecthub_account'] or args['advanced_key']:
                EPHR_obj = EPHR(email_obj, e_passwd, driver)
                EPHR_obj.createAccount()
                EPHR_obj.confirmAccount()
                EPHR_obj.activateAccount()
                
                if args['advanced_key']:
                    EPHK_obj = EPHK(email_obj, e_passwd, driver)
                    l_name, l_key, l_out_date, obtained_from_site = EPHK_obj.getLD()
                    if l_name is not None and obtained_from_site:
                        # Desvincular la clave del account si se obtuvo del sitio
                        EPHK_obj.removeLicense()
            
            # Preparar respuesta
            result = {
                "success": True,
                "email": email_obj.email,
                "password": e_passwd,
            }
            
            if l_key is not None:
                result["license_name"] = l_name
                result["license_key"] = l_key
                result["license_out_date"] = l_out_date
                result["message"] = "Licencia generada exitosamente"
            elif args['account'] or args['protecthub_account']:
                result["message"] = "Cuenta creada exitosamente"
            
            return result
            
        except IPBlockedException as e:
            self.logger.error(f"IP bloqueada: {str(e)}")
            return {
                "success": False,
                "error": f"IP bloqueada por ESET. Intenta usar VPN/Proxy o cambiar la API de email. {str(e)}"
            }
        except Exception as e:
            self.logger.error(f"Error al generar licencia: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }
        finally:
            if driver is not None:
                try:
                    driver.quit()
                except:
                    pass

