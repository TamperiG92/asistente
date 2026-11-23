#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
═══════════════════════════════════════════════════════════════════════════════
   TESTS BÁSICOS - Midnight v2.1
═══════════════════════════════════════════════════════════════════════════════

Tests unitarios para verificar:
1. Optimizaciones (cache, debounce, throttle)
2. Manejo de errores (Ollama, peticiones incompletas)
3. Sistema de protocolos
4. Control de procesamiento (pausar, cancelar)

Ejecutar: python test_basico.py
"""

import unittest
import time
import sys
import os
from unittest.mock import Mock, patch, MagicMock
import requests

# Agregar path para importar módulos
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Importar módulos a testear
from optimizaciones import cached, debounce, throttle, perf_monitor
import protocolos as proto_mod


# ═══════════════════════════════════════════════════════════════════════════
# TEST 1: CACHE
# ═══════════════════════════════════════════════════════════════════════════

class TestCache(unittest.TestCase):
    """Tests para el sistema de caché"""

    def test_cache_funciona(self):
        """Verifica que el cache retorna valores guardados"""
        contador = {"llamadas": 0}

        @cached(ttl=10, maxsize=5)
        def funcion_prueba(x):
            contador["llamadas"] += 1
            return x * 2

        # Primera llamada - debe ejecutar
        resultado1 = funcion_prueba(5)
        self.assertEqual(resultado1, 10)
        self.assertEqual(contador["llamadas"], 1)

        # Segunda llamada con mismo argumento - debe usar cache
        resultado2 = funcion_prueba(5)
        self.assertEqual(resultado2, 10)
        self.assertEqual(contador["llamadas"], 1, "Cache no funcionó - ejecutó de nuevo")

        # Tercera llamada con argumento diferente - debe ejecutar
        resultado3 = funcion_prueba(7)
        self.assertEqual(resultado3, 14)
        self.assertEqual(contador["llamadas"], 2)

    def test_cache_ttl_expira(self):
        """Verifica que el cache expira después del TTL"""
        contador = {"llamadas": 0}

        @cached(ttl=1, maxsize=5)  # TTL de 1 segundo
        def funcion_prueba(x):
            contador["llamadas"] += 1
            return x * 2

        # Primera llamada
        resultado1 = funcion_prueba(5)
        self.assertEqual(contador["llamadas"], 1)

        # Esperar que expire el TTL
        time.sleep(1.5)

        # Segunda llamada - debe ejecutar de nuevo porque expiró
        resultado2 = funcion_prueba(5)
        self.assertEqual(contador["llamadas"], 2, "TTL no expiró correctamente")


# ═══════════════════════════════════════════════════════════════════════════
# TEST 2: DEBOUNCE
# ═══════════════════════════════════════════════════════════════════════════

class TestDebounce(unittest.TestCase):
    """Tests para debounce"""

    def test_debounce_reduce_llamadas(self):
        """Verifica que debounce reduce múltiples llamadas rápidas"""
        contador = {"llamadas": 0}

        @debounce(wait=0.5)
        def funcion_prueba(x):
            contador["llamadas"] += 1
            return x * 2

        # Llamadas rápidas consecutivas
        for i in range(5):
            funcion_prueba(i)

        # Debería haberse ejecutado solo 1 vez (la última)
        time.sleep(0.6)  # Esperar que se ejecute el debounce
        self.assertEqual(contador["llamadas"], 1, "Debounce no redujo las llamadas")


# ═══════════════════════════════════════════════════════════════════════════
# TEST 3: THROTTLE
# ═══════════════════════════════════════════════════════════════════════════

class TestThrottle(unittest.TestCase):
    """Tests para throttle"""

    def test_throttle_limita_frecuencia(self):
        """Verifica que throttle limita la frecuencia de ejecución"""
        contador = {"llamadas": 0}

        @throttle(wait=0.2)
        def funcion_prueba():
            contador["llamadas"] += 1

        # Llamar múltiples veces rápidamente
        for _ in range(10):
            funcion_prueba()
            time.sleep(0.05)  # 50ms entre llamadas

        # Con throttle de 200ms, solo debería ejecutarse ~2-3 veces en 500ms
        self.assertLess(contador["llamadas"], 5, "Throttle no limitó la frecuencia")


# ═══════════════════════════════════════════════════════════════════════════
# TEST 4: MANEJO DE ERRORES DE OLLAMA
# ═══════════════════════════════════════════════════════════════════════════

class TestManejoErrores(unittest.TestCase):
    """Tests para manejo de errores"""

    @patch('requests.post')
    def test_error_ollama_desconectado(self, mock_post):
        """Verifica detección de Ollama desconectado"""
        # Simular ConnectionError
        mock_post.side_effect = requests.exceptions.ConnectionError()

        # Importar aquí para que use el mock
        from interfaz import consultar_ollama

        resultado = consultar_ollama([], "sistema")
        self.assertIn("No puedo conectarme con Ollama", resultado)
        self.assertIn("Ollama", resultado)

    @patch('requests.post')
    def test_error_timeout(self, mock_post):
        """Verifica manejo de timeout"""
        mock_post.side_effect = requests.exceptions.Timeout()

        from interfaz import consultar_ollama

        resultado = consultar_ollama([], "sistema")
        self.assertIn("incompleta", resultado)
        self.assertIn("timeout", resultado.lower())

    @patch('requests.post')
    def test_error_http_no_200(self, mock_post):
        """Verifica manejo de errores HTTP"""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.text = "Internal Server Error"
        mock_post.return_value = mock_response

        from interfaz import consultar_ollama

        resultado = consultar_ollama([], "sistema")
        self.assertIn("incompleta", resultado)
        self.assertIn("500", resultado)


# ═══════════════════════════════════════════════════════════════════════════
# TEST 5: SISTEMA DE PROTOCOLOS
# ═══════════════════════════════════════════════════════════════════════════

class TestProtocolos(unittest.TestCase):
    """Tests para el sistema de protocolos"""

    def setUp(self):
        """Limpiar protocolos antes de cada test"""
        self.datos_test = {}

    def test_crear_protocolo(self):
        """Verifica creación de protocolos"""
        exito = proto_mod.crear_protocolo(
            nombre="test_protocolo",
            descripcion="Protocolo de prueba",
            accion_tipo="mensaje_whatsapp",
            parametros={"contacto": "test", "mensaje": "Hola"}
        )

        self.assertTrue(exito, "No se pudo crear el protocolo")

        # Verificar que se creó
        protocolo = proto_mod.obtener_protocolo("test_protocolo")
        self.assertIsNotNone(protocolo)
        self.assertEqual(protocolo["nombre"], "test_protocolo")

    def test_protocolo_existe(self):
        """Verifica detección de protocolos existentes"""
        # Crear protocolo
        proto_mod.crear_protocolo(
            nombre="test_existe",
            descripcion="Test",
            accion_tipo="buscar",
            parametros={"query": "test"}
        )

        # Verificar que existe
        self.assertTrue(proto_mod.protocolo_existe("test_existe"))
        self.assertFalse(proto_mod.protocolo_existe("no_existe"))

    def test_eliminar_protocolo(self):
        """Verifica eliminación de protocolos"""
        # Crear y luego eliminar
        proto_mod.crear_protocolo(
            nombre="test_eliminar",
            descripcion="Test",
            accion_tipo="abrir_app",
            parametros={"app": "notepad"}
        )

        self.assertTrue(proto_mod.protocolo_existe("test_eliminar"))

        exito = proto_mod.eliminar_protocolo("test_eliminar")
        self.assertTrue(exito)
        self.assertFalse(proto_mod.protocolo_existe("test_eliminar"))


# ═══════════════════════════════════════════════════════════════════════════
# TEST 6: PERFORMANCE MONITOR
# ═══════════════════════════════════════════════════════════════════════════

class TestPerformanceMonitor(unittest.TestCase):
    """Tests para performance monitor"""

    def test_perf_monitor_mide_tiempo(self):
        """Verifica que perf_monitor mide tiempos"""
        @perf_monitor.measure
        def funcion_lenta():
            time.sleep(0.1)
            return "done"

        # Limpiar stats anteriores
        # perf_monitor.clear() - método no existe

        # Ejecutar función
        resultado = funcion_lenta()
        self.assertEqual(resultado, "done")

        # Verificar que se registraron stats
        # Verificar que se registraron stats (perf_monitor.stats es un dict)
        self.assertIsInstance(perf_monitor.stats, dict)
        stats = perf_monitor.stats
        self.assertIn("funcion_lenta", stats)
        self.assertGreaterEqual(stats["funcion_lenta"]["calls"], 1)
        avg_time = stats["funcion_lenta"]["total_time"] / stats["funcion_lenta"]["calls"]
        self.assertGreater(avg_time, 0.09)


# ═══════════════════════════════════════════════════════════════════════════
# EJECUTAR TESTS
# ═══════════════════════════════════════════════════════════════════════════

def run_tests():
    """Ejecuta todos los tests y muestra resultados"""
    print("═" * 80)
    print("   🧪 EJECUTANDO TESTS BÁSICOS - Midnight v2.1")
    print("═" * 80)
    print()

    # Crear suite de tests
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Agregar todas las clases de test
    suite.addTests(loader.loadTestsFromTestCase(TestCache))
    suite.addTests(loader.loadTestsFromTestCase(TestDebounce))
    suite.addTests(loader.loadTestsFromTestCase(TestThrottle))
    suite.addTests(loader.loadTestsFromTestCase(TestManejoErrores))
    suite.addTests(loader.loadTestsFromTestCase(TestProtocolos))
    suite.addTests(loader.loadTestsFromTestCase(TestPerformanceMonitor))

    # Ejecutar tests con verbosidad
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Resumen final
    print()
    print("═" * 80)
    print("   📊 RESUMEN DE TESTS")
    print("═" * 80)
    print(f"   ✅ Tests exitosos: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"   ❌ Tests fallidos: {len(result.failures)}")
    print(f"   ⚠️  Errores: {len(result.errors)}")
    print(f"   📝 Total ejecutados: {result.testsRun}")
    print("═" * 80)

    # Retornar True si todos pasaron
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
