# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

import unittest
from pathlib import Path

import app

VERSION = (Path(__file__).resolve().parent / "VERSION").read_text().strip()


class AppTests(unittest.TestCase):
    def test_classificar_todos_os_backends(self):
        self.assertEqual(app.classificar("GPU")[0], "ok")
        self.assertEqual(app.classificar("HYBRID")[0], "ok")
        self.assertEqual(app.classificar("OPENCL_CPU")[0], "parcial")
        self.assertEqual(app.classificar("CPU")[0], "parcial")

    def test_backend_desconhecido_nao_quebra(self):
        nivel, mensagem = app.classificar("XYZ")
        self.assertEqual(nivel, "parcial")
        self.assertIn("XYZ", mensagem)

    def test_verificar_liga_o_motor(self):
        r = app.verificar()
        try:
            self.assertIn(r["nivel"], {"ok", "parcial"})
            self.assertIn(r["backend"], {"CPU", "GPU", "OPENCL_CPU", "HYBRID"})
            self.assertEqual(r["versao"], VERSION)
        finally:
            app.desligar(r)
        self.assertIsNone(r["sessao"])

    def test_velocidade_e_relatorio(self):
        r = app.verificar()
        try:
            mbs = app.testar_velocidade(r)
            self.assertGreater(mbs, 0)
            texto = app.montar_relatorio(r, mbs)
            self.assertIn("Resultado:", texto)
            self.assertIn("MB/s", texto)
        finally:
            app.desligar(r)

    def test_velocidade_sem_motor_devolve_menos_um(self):
        self.assertEqual(app.testar_velocidade({"sessao": None}), -1.0)


if __name__ == "__main__":
    unittest.main()
