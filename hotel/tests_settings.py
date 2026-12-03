"""Pruebas de configuracion: regresion del hallazgo H-02.

Verifica que sin la variable DEBUG en el entorno, el proyecto parta en
modo produccion (DEBUG False), nunca en modo desarrollo por omision.
"""
import importlib
import os
import unittest


class ConfiguracionProduccionTest(unittest.TestCase):
    def test_debug_por_omision_es_falso(self):
        os.environ.pop('DEBUG', None)
        import config.settings
        importlib.reload(config.settings)
        self.assertFalse(config.settings.DEBUG)
        importlib.reload(config.settings)
