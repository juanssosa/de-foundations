import pytest
import requests
from extraer_usuarios import get_con_reintentos


class RespuestaFalsa:
    """Imita lo mínimo de una respuesta de requests: status_code, raise_for_status y json."""

    def __init__(self, status_code, datos=None):
        self.status_code = status_code
        self._datos = datos

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.exceptions.HTTPError(f"{self.status_code} Error")

    def json(self):
        return self._datos


@pytest.fixture
def api_falsa(monkeypatch):
    """Reemplaza requests.get y time.sleep. Cuenta las llamadas y guarda las esperas."""
    estado = {"respuestas": [], "llamadas": 0, "esperas": []}

    def get_falso(url, params=None, timeout=None):
        estado["llamadas"] += 1
        siguiente = estado["respuestas"].pop(0)
        if isinstance(siguiente, Exception):
            raise siguiente
        return siguiente

    monkeypatch.setattr("extraer_usuarios.requests.get", get_falso)
    monkeypatch.setattr("extraer_usuarios.time.sleep", lambda s: estado["esperas"].append(s))
    return estado


def test_reintenta_503_y_luego_tiene_exito(api_falsa):
    api_falsa["respuestas"] = [RespuestaFalsa(503), RespuestaFalsa(503), RespuestaFalsa(200, [{"id": 1}])]

    respuesta = get_con_reintentos("http://falsa", {}, timeout=5)

    assert respuesta.status_code == 200
    assert api_falsa["llamadas"] == 3
    assert api_falsa["esperas"] == [1, 2]


def test_404_no_se_reintenta(api_falsa):
    api_falsa["respuestas"] = [RespuestaFalsa(404)]

    with pytest.raises(requests.exceptions.HTTPError):
        get_con_reintentos("http://falsa", {}, timeout=5)

    assert api_falsa["llamadas"] == 1
    assert api_falsa["esperas"] == []

def test_timeout_agota_los_intentos(api_falsa):
    api_falsa["respuestas"] = [requests.exceptions.Timeout(), requests.exceptions.Timeout(), requests.exceptions.Timeout()]

    with pytest.raises(requests.exceptions.Timeout):
        respuesta = get_con_reintentos("http://test", {}, timeout=5)

    assert api_falsa["llamadas"] == 3
    assert api_falsa["esperas"] == [1,2]

