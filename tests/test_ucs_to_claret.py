#!/usr/bin/env python3
"""
test_ucs_to_claret.py
=====================
Unit tests for the ucs-to-claret translation skill and CLARET generator.
"""

import sys
import zipfile
import tempfile
import unittest
from pathlib import Path

# Setup paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SKILL_SCRIPTS = PROJECT_ROOT / ".claude" / "skills" / "ucs-to-claret" / "scripts"
SHARED_SCRIPTS = PROJECT_ROOT / "scripts"

for p in [str(SKILL_SCRIPTS), str(SHARED_SCRIPTS), str(PROJECT_ROOT)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from doc_to_markdown import convert_document_to_markdown
from ucs_to_claret import (
    UCSParser,
    ClaretModelGenerator,
    UCSToClaretTranslator,
    identify_actor,
    clean_step_text
)

SAMPLE_UCS_MD = """# UC1 User Functionality

## 1.1 Preconditions
The iTrust2 Admin has authenticated themselves in the iTrust2 Medical Records system [UC3](uc3).

## 1.2 Main Flow
The admin selects the option to create a user [S1] or delete a user [S2].  A success message is displayed and the action is logged.

## 1.3 Sub-flows

  * [S1]: An Admin enters a user name, a password, confirm password, the role, and if the user is enabled (or active) in the system. The Admin presses the button to add the user [E1][E2].
  * [S2]: An Admin selects a user from the list of possible users, confirms the delete, and presses the button to delete the user.

## 1.4 Alternative Flows

  * [E1] The system prompts the Admin to correct the format of a required data field because the input of that data field does not match that specified in Section 1.6.
  * [E2] The password and repeated password must match or an error is displayed.
"""

class TestUCSToClaret(unittest.TestCase):

    def test_clean_step_text(self):
        text = 'An Admin enters [S1] and presses button [E1][E2] with "quotes".'
        cleaned = clean_step_text(text)
        self.assertNotIn('[S1]', cleaned)
        self.assertNotIn('[E1]', cleaned)
        self.assertNotIn('[E2]', cleaned)
        self.assertNotIn('"', cleaned)
        self.assertIn("An Admin enters", cleaned)

    def test_identify_actor(self):
        self.assertEqual(identify_actor("An Admin enters a user name")[0], "admin")
        self.assertEqual(identify_actor("The Patient views their records")[0], "patient")
        self.assertEqual(identify_actor("HCP Shelly Vang records office visit")[0], "hcp")
        self.assertEqual(identify_actor("A user logs into the system")[0], "user")

    def test_parse_and_generate_claret(self):
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
            f.write(SAMPLE_UCS_MD)
            tmp_path = Path(f.name)

        try:
            ucs = UCSParser.parse_file(tmp_path, system_name="iTrust2")
            self.assertIsNotNone(ucs)
            self.assertEqual(ucs.uc_id, "UC1")
            self.assertIn("User Functionality", ucs.uc_name)
            self.assertEqual(len(ucs.sub_flows), 2)
            self.assertEqual(len(ucs.alt_flows), 2)

            generator = ClaretModelGenerator(ucs, version="1.0")
            claret_code = generator.build_specification()

            # Verify CLARET grammar elements
            self.assertIn('systemName "iTrust2"', claret_code)
            self.assertIn('usecase "UC1 User Functionality" {', claret_code)
            self.assertIn('actor admin "Admin"', claret_code)
            self.assertIn('basic {', claret_code)
            self.assertIn('step 1 admin', claret_code)
            self.assertIn('step 2 system', claret_code)
            self.assertIn('af[1]', claret_code)
            self.assertIn('ef[1, 2]', claret_code)
            self.assertIn('alternative 1', claret_code)
            self.assertIn('bs 2', claret_code)
            self.assertIn('exception 1', claret_code)
            self.assertIn('exception 2', claret_code)
            self.assertIn('postCondition', claret_code)

            # Golden Rule check: alternation
            basic_lines = [l.strip() for l in claret_code.splitlines() if l.strip().startswith('step ')]
            self.assertTrue(len(basic_lines) >= 2)
        finally:
            tmp_path.unlink()

    def test_batch_translation_flat_output(self):
        with tempfile.TemporaryDirectory() as src_dir, tempfile.TemporaryDirectory() as out_dir:
            f1 = Path(src_dir) / "UC1.md"
            f1.write_text(SAMPLE_UCS_MD, encoding="utf-8")

            translator = UCSToClaretTranslator(
                dirs=[Path(src_dir)],
                output_dir=Path(out_dir),
                system_name="iTrust2",
                version="1.0"
            )
            results = translator.translate_all(validate=False)
            self.assertEqual(len(results), 1)
            self.assertEqual(results[0].name, "UC1UserFunctionality.claret")
            self.assertTrue((Path(out_dir) / "UC1UserFunctionality.claret").exists())

    def test_batch_translation_version_subdirectories(self):
        with tempfile.TemporaryDirectory() as base_dir, tempfile.TemporaryDirectory() as out_dir:
            v1_dir = Path(base_dir) / "v1" / "docs"
            v2_dir = Path(base_dir) / "v2" / "docs"
            v1_dir.mkdir(parents=True)
            v2_dir.mkdir(parents=True)

            (v1_dir / "UC1.md").write_text(SAMPLE_UCS_MD, encoding="utf-8")
            (v2_dir / "UC1.md").write_text(SAMPLE_UCS_MD, encoding="utf-8")

            translator = UCSToClaretTranslator(
                dirs=[Path(base_dir) / "v1", Path(base_dir) / "v2"],
                output_dir=Path(out_dir),
                system_name="iTrust2"
            )
            results = translator.translate_all(validate=False)
            self.assertEqual(len(results), 2)

            v1_out = Path(out_dir) / "v1" / "UC1UserFunctionality.claret"
            v2_out = Path(out_dir) / "v2" / "UC1UserFunctionality.claret"

            self.assertTrue(v1_out.exists(), "v1 output file must exist in v1 subfolder")
            self.assertTrue(v2_out.exists(), "v2 output file must exist in v2 subfolder")

            # Check inferred versions
            self.assertIn('version "1.0"', v1_out.read_text(encoding="utf-8"))
            self.assertIn('version "2.0"', v2_out.read_text(encoding="utf-8"))

    def test_docx_inplace_conversion_and_portuguese_table_translation(self):
        doc_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    <w:p><w:r><w:t>EUC_0099 – Consultar Cadastro</w:t></w:r></w:p>
    <w:p><w:r><w:t>ATORES</w:t></w:r></w:p>
    <w:p><w:r><w:t>Usuário</w:t></w:r></w:p>
    <w:p><w:r><w:t>Profissional de saúde.</w:t></w:r></w:p>
    <w:p><w:r><w:t>PRÉ-CONDIÇÕES</w:t></w:r></w:p>
    <w:p><w:r><w:t>Usuário autenticado.</w:t></w:r></w:p>
    <w:p><w:r><w:t>FLUXOS DE EVENTOS</w:t></w:r></w:p>
    <w:p><w:r><w:t>Fluxo Básico</w:t></w:r></w:p>
    <w:tbl>
      <w:tr><w:tc><w:p><w:r><w:t>Consultar Cadastro</w:t></w:r></w:p></w:tc></w:tr>
      <w:tr>
        <w:tc><w:p><w:r><w:t>ID</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>Passo</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>Fluxos</w:t></w:r></w:p></w:tc>
      </w:tr>
      <w:tr>
        <w:tc><w:p/></w:tc>
        <w:tc><w:p><w:r><w:t>O Sistema exibe a tela de consulta</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>FA01</w:t></w:r></w:p></w:tc>
      </w:tr>
      <w:tr>
        <w:tc><w:p/></w:tc>
        <w:tc><w:r><w:t>O Usuário informa o CPF</w:t></w:r></w:tc>
        <w:tc><w:p><w:r><w:t>-</w:t></w:r></w:p></w:tc>
      </w:tr>
      <w:tr>
        <w:tc><w:p/></w:tc>
        <w:tc><w:p><w:r><w:t>O Sistema valida o CPF</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>FE01</w:t></w:r></w:p></w:tc>
      </w:tr>
    </w:tbl>
    <w:p><w:r><w:t>Fluxos Alternativos</w:t></w:r></w:p>
    <w:tbl>
      <w:tr><w:tc><w:p><w:r><w:t>Filtrar por Nome</w:t></w:r></w:p></w:tc></w:tr>
      <w:tr>
        <w:tc><w:p><w:r><w:t>ID</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>Passo</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>Fluxos</w:t></w:r></w:p></w:tc>
      </w:tr>
      <w:tr>
        <w:tc><w:p/></w:tc>
        <w:tc><w:p><w:r><w:t>O Usuário informa o nome</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>-</w:t></w:r></w:p></w:tc>
      </w:tr>
      <w:tr>
        <w:tc><w:p/></w:tc>
        <w:tc><w:p><w:r><w:t>Retorna ao passo 2 do Fluxo Básico</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>-</w:t></w:r></w:p></w:tc>
      </w:tr>
    </w:tbl>
    <w:p><w:r><w:t>Fluxo de Exceção</w:t></w:r></w:p>
    <w:tbl>
      <w:tr><w:tc><w:p><w:r><w:t>CPF Inválido</w:t></w:r></w:p></w:tc></w:tr>
      <w:tr>
        <w:tc><w:p><w:r><w:t>ID</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>Passo</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>Fluxos</w:t></w:r></w:p></w:tc>
      </w:tr>
      <w:tr>
        <w:tc><w:p/></w:tc>
        <w:tc><w:p><w:r><w:t>O Sistema exibe mensagem de erro</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>-</w:t></w:r></w:p></w:tc>
      </w:tr>
    </w:tbl>
    <w:p><w:r><w:t>PÓS-CONDIÇÕES</w:t></w:r></w:p>
    <w:p><w:r><w:t>Cadastro exibido.</w:t></w:r></w:p>
    <w:p><w:r><w:t>PONTOS DE INCLUSÃO</w:t></w:r></w:p>
    <w:p><w:r><w:t>PI1 CNES_NET_EUC_0001_Login</w:t></w:r></w:p>
    <w:p><w:r><w:t>No passo 1 do FB01.</w:t></w:r></w:p>
  </w:body>
</w:document>"""
        # Fix the cell missing <w:p> wrapper in second row just to keep valid Word XML
        doc_xml = doc_xml.replace(
            "<w:tc><w:r><w:t>O Usuário informa o CPF</w:t></w:r></w:tc>",
            "<w:tc><w:p><w:r><w:t>O Usuário informa o CPF</w:t></w:r></w:p></w:tc>",
        )

        with tempfile.TemporaryDirectory() as base_dir, tempfile.TemporaryDirectory() as out_dir:
            base = Path(base_dir)
            for fname in [
                "CNES_NET_EUC_0099_Consultar_Cadastro.docx",
                "CNES_NET_EUC_0099_Consultar_Cadastro (1).docx",
                "CNES_NET_EUC_0099_Consultar_Cadastro (2).docx",
            ]:
                with zipfile.ZipFile(base / fname, "w") as zf:
                    zf.writestr("word/document.xml", doc_xml)

            translator = UCSToClaretTranslator(
                dirs=[base],
                output_dir=Path(out_dir),
                system_name="CNES",
            )
            results = translator.translate_all(validate=False)

            # In-place .md files with exact same stems
            for stem in [
                "CNES_NET_EUC_0099_Consultar_Cadastro",
                "CNES_NET_EUC_0099_Consultar_Cadastro (1)",
                "CNES_NET_EUC_0099_Consultar_Cadastro (2)",
            ]:
                self.assertTrue((base / f"{stem}.md").exists(), f"Missing {stem}.md")

            self.assertEqual(len(results), 3)
            for vdir, ver in [("v1", "1.0"), ("v2", "2.0"), ("v3", "3.0")]:
                cpath = Path(out_dir) / vdir / "CNESNETEUC0099ConsultarCadastro.claret"
                self.assertTrue(cpath.exists(), f"Missing {cpath}")
                txt = cpath.read_text(encoding="utf-8")
                self.assertIn(f'version "{ver}"', txt)
                self.assertIn('requirements "PI1 CNES_NET_EUC_0001_Login - No passo 1 do FB01."', txt)
                self.assertIn('O Sistema exibe a tela de consulta', txt)
                self.assertIn('O Usuário informa o CPF', txt)
                self.assertIn('O Sistema valida o CPF', txt)
                self.assertIn('af[1]', txt)
                self.assertIn('ef[1]', txt)
                self.assertIn('bs ', txt)

    def test_sisreg_docx_templates_and_table_translation(self):
        doc_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    <w:p><w:pPr><w:pStyle w:val="Ttulo"/></w:pPr><w:r><w:t>UC029 – Manter Procedimento Ambulatorial</w:t></w:r></w:p>
    <w:tbl>
      <w:tr><w:tc><w:p><w:r><w:t>Atores</w:t></w:r></w:p></w:tc><w:tc><w:p/></w:tc></w:tr>
      <w:tr><w:tc><w:p><w:r><w:t>Ator</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>Descrição</w:t></w:r></w:p></w:tc></w:tr>
      <w:tr><w:tc><w:p><w:r><w:t>Administrador</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>Responsável por importar.</w:t></w:r></w:p></w:tc></w:tr>
      <w:tr><w:tc><w:p><w:r><w:t>Solicitante</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>Solicita procedimentos.</w:t></w:r></w:p></w:tc></w:tr>
    </w:tbl>
    <w:tbl>
      <w:tr><w:tc><w:p><w:r><w:t>Pré-Condição</w:t></w:r></w:p></w:tc><w:tc><w:p/></w:tc></w:tr>
      <w:tr><w:tc><w:p><w:r><w:t>O Ator precisa estar autenticado no Sistema.</w:t></w:r></w:p></w:tc></w:tr>
    </w:tbl>
    <w:tbl>
      <w:tr><w:tc><w:p><w:r><w:t>Fluxo Básico - Pesquisar</w:t></w:r></w:p></w:tc><w:tc><w:p/></w:tc></w:tr>
      <w:tr>
        <w:tc><w:p><w:r><w:t>ID</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>Passo</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>Fluxos</w:t></w:r></w:p></w:tc>
      </w:tr>
      <w:tr>
        <w:tc><w:p/></w:tc>
        <w:tc><w:p><w:r><w:t>O Caso de uso inicia quando o ator opta por Importar Procedimento Ambulatorial.</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>-</w:t></w:r></w:p></w:tc>
      </w:tr>
      <w:tr>
        <w:tc><w:p/></w:tc>
        <w:tc><w:p><w:r><w:t>O sistema apresenta os parâmetros para pesquisa;</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>FE01</w:t></w:r></w:p></w:tc>
      </w:tr>
      <w:tr>
        <w:tc><w:p/></w:tc>
        <w:tc><w:p><w:r><w:t>O ator seleciona a opção Excluir;</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>FA01</w:t></w:r></w:p></w:tc>
      </w:tr>
      <w:tr>
        <w:tc><w:p/></w:tc>
        <w:tc><w:p><w:r><w:t>O caso de Uso é finalizado.</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>-</w:t></w:r></w:p></w:tc>
      </w:tr>
    </w:tbl>
    <w:tbl>
      <w:tr><w:tc><w:p><w:r><w:t>Fluxo de Alternativo</w:t></w:r></w:p></w:tc><w:tc><w:p/></w:tc></w:tr>
      <w:tr><w:tc><w:p><w:r><w:t>FA01 Excluir Procedimento</w:t></w:r></w:p></w:tc></w:tr>
      <w:tr>
        <w:tc><w:p><w:r><w:t>ID</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>Passo</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>Fluxos</w:t></w:r></w:p></w:tc>
      </w:tr>
      <w:tr>
        <w:tc><w:p/></w:tc>
        <w:tc><w:p><w:r><w:t>No passo 3 do fluxo básico; O ator seleciona Excluir</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>-</w:t></w:r></w:p></w:tc>
      </w:tr>
      <w:tr>
        <w:tc><w:p/></w:tc>
        <w:tc><w:p><w:r><w:t>O fluxo retorna ao passo FB.2.</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>-</w:t></w:r></w:p></w:tc>
      </w:tr>
    </w:tbl>
    <w:tbl>
      <w:tr><w:tc><w:p><w:r><w:t>Fluxo de Exceção</w:t></w:r></w:p></w:tc><w:tc><w:p/></w:tc></w:tr>
      <w:tr><w:tc><w:p><w:r><w:t>FE01 Erro Inesperado</w:t></w:r></w:p></w:tc></w:tr>
      <w:tr>
        <w:tc><w:p><w:r><w:t>ID</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>Passo</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>Fluxos</w:t></w:r></w:p></w:tc>
      </w:tr>
      <w:tr>
        <w:tc><w:p/></w:tc>
        <w:tc><w:p><w:r><w:t>Nos passos 2 do fluxo básico, caso ocorra erro; O sistema exibe a mensagem;</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>-</w:t></w:r></w:p></w:tc>
      </w:tr>
      <w:tr>
        <w:tc><w:p/></w:tc>
        <w:tc><w:p><w:r><w:t>O caso de uso é finalizado.</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>-</w:t></w:r></w:p></w:tc>
      </w:tr>
    </w:tbl>
  </w:body>
</w:document>"""

        with tempfile.TemporaryDirectory() as base_dir, tempfile.TemporaryDirectory() as out_dir:
            base = Path(base_dir)
            docx_path = base / "SISREG-III_AMBULATORIAL_UC029_Manter_Procedimento_Ambulatorial.docx"
            with zipfile.ZipFile(docx_path, "w") as zf:
                zf.writestr("word/document.xml", doc_xml)

            translator = UCSToClaretTranslator(dirs=[base], output_dir=Path(out_dir))
            results = translator.translate_all(validate=False)
            self.assertEqual(len(results), 1)
            self.assertEqual(results[0].name, "SISREGIIIAmbulatorialUC029ManterProcedimentoAmbulatorial.claret")
            txt = results[0].read_text(encoding="utf-8")
            self.assertIn('systemName "SISREG"', txt)
            self.assertIn('alternative 1 "Excluir Procedimento"', txt)
            self.assertIn('exception 1 "Erro Inesperado"', txt)
            self.assertIn('af[1]', txt)
            self.assertIn('ef[1]', txt)
            self.assertIn('bs ', txt)

if __name__ == "__main__":
    unittest.main()

