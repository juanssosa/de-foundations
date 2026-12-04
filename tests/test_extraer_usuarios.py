#test_registros_validos_pasan	Una lista con un registro completo	No lanzar nada
#test_dict_es_rechazado	Un diccionario en vez de una lista	Lanzar ValueError que mencione "lista"
#test_lista_vacia_es_rechazada	[]	Lanzar ValueError que mencione "vacía"
#test_campo_faltante_es_rechazado	Un registro sin email	Lanzar ValueError que mencione email

import pytest
from extraer_usuarios import validar_registros

def test_registros_validos_pasan():
    datos = [{"id": 1, "name": "Ana", "email": "a@x.com"}]
    validar_registros(datos, ["id", "name", "email"])

def test_dict_es_rechazado():
    datos = {}
    with pytest.raises(ValueError, match="lista"):
        validar_registros(datos, ["id"])

def test_lista_vacia_es_rechazada():
    datos = []
    with pytest.raises(ValueError, match="vacía"):
        validar_registros(datos, ["id"])

def test_campo_faltante_es_rechazado():
    datos = [{"id": 1}]
    with pytest.raises(ValueError, match="email"):
        validar_registros(datos, ["id", "email"])
