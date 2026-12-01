import sys
import requests
from extraer_usuarios import get_con_reintentos, guardar_json

URL_POSTS = "https://jsonplaceholder.typicode.com/posts"
LIMITE = 10
MAX_PAGINAS = 50
TIMEOUT_SEGUNDOS = 5
RUTA_SALIDA = "data/raw/posts.json"


def obtener_todo(url, limite, timeout):
    """Recorre todas las páginas. Devuelve (registros, total_informado_por_la_api)."""
    todos = []
    total = None
    pagina = 1
    while True:
        respuesta = get_con_reintentos(url, {"_page": pagina, "_limit": limite}, timeout)
        if total is None:
            total = int(respuesta.headers["X-Total-Count"])   # viene como texto
        datos = respuesta.json()
        if not datos:                       # condición de parada: página vacía
            break
        todos.extend(datos)              # ¿extend o append?
        pagina += 1
        if pagina > MAX_PAGINAS:
            raise RuntimeError(f"Se superó el tope de {MAX_PAGINAS} páginas")
    return todos, total

def main():
    try:
        todos, total = obtener_todo(URL_POSTS, LIMITE, TIMEOUT_SEGUNDOS)
        if len(todos) != total:
            print(f"ERROR: extracción incompleta: llegaron {len(todos)} de {total}", file=sys.stderr)
            sys.exit(1)                      # ← antes de guardar: no se guarda nada incompleto
        guardar_json(todos, RUTA_SALIDA)
        print(f"OK: {len(todos)} posts guardados en {RUTA_SALIDA}")
    except requests.exceptions.Timeout:
            print(f"ERROR: la API no respondió en {TIMEOUT_SEGUNDOS} segundos: {URL_POSTS}", file=sys.stderr)
            sys.exit(1)
    except requests.exceptions.ConnectionError as e:
            print(f"ERROR: no se pudo conectar a {URL_POSTS}: {e}", file=sys.stderr)
            sys.exit(1)
    except requests.exceptions.HTTPError as e:
            print(f"ERROR: la API respondió con un error HTTP: {e}", file=sys.stderr)
            sys.exit(1)
    except RuntimeError as e:
            print(f"ERROR: Error tipo runtime: {e}", file=sys.stderr)
            sys.exit(1)
if __name__ == "__main__":
    main()
