"""
Script de setup para copiar módulos necesarios a la carpeta api
"""
import os
import shutil
import sys

def setup_api():
    """Copia los módulos necesarios desde la raíz del proyecto a api/"""
    # Obtener directorios
    api_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.dirname(api_dir)
    modules_src = os.path.join(root_dir, 'modules')
    modules_dst = os.path.join(api_dir, 'modules')
    
    # Verificar si modules ya existe en api/
    if os.path.exists(modules_dst):
        print(f"✓ La carpeta modules ya existe en {api_dir}")
        return
    
    # Verificar si modules existe en la raíz
    if not os.path.exists(modules_src):
        print(f"✗ No se encontró la carpeta modules en {root_dir}")
        return
    
    # Copiar modules a api/
    try:
        shutil.copytree(modules_src, modules_dst)
        print(f"✓ Módulos copiados exitosamente a {modules_dst}")
    except Exception as e:
        print(f"✗ Error al copiar módulos: {e}")
        sys.exit(1)

if __name__ == "__main__":
    setup_api()

