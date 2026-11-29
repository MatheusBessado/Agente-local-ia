"""Testes da lógica do agente. Rodam sem o Ollama, usando um modelo falso.

Para rodar: python -m pytest
"""

import pytest

import agente


class ModeloFalso:
    """Imita o OllamaLLM: guarda o prompt recebido e devolve uma resposta fixa."""

    def __init__(self, resposta="  Resumo: ok.  "):
        self.resposta = resposta
        self.prompt_recebido = None

    def invoke(self, prompt):
        self.prompt_recebido = prompt
        return self.resposta


class ClienteFalso:
    """Imita o ollama.Client para testar listar_modelos sem o Ollama."""

    def __init__(self, nomes=None, falhar=False):
        self.nomes = nomes or []
        self.falhar = falhar

    def list(self):
        if self.falhar:
            raise ConnectionError("Ollama desligado")

        class Modelo:
            def __init__(self, model):
                self.model = model

        class Resposta:
            models = [Modelo(n) for n in self.nomes]

        return Resposta()


def test_prompt_inclui_texto_do_usuario():
    prompt = agente.montar_prompt("Ana entrega o relatório na sexta.")
    assert "Ana entrega o relatório na sexta." in prompt
    assert "| Tarefa | Responsável | Prazo | Prioridade |" in prompt


@pytest.mark.parametrize("texto", ["", "   ", "\n\t", None])
def test_texto_vazio_e_recusado(texto):
    with pytest.raises(agente.TextoVazioError):
        agente.montar_prompt(texto)


def test_processar_envia_prompt_e_limpa_resposta():
    modelo = ModeloFalso()
    resposta = agente.processar("Reunião rápida.", modelo)
    assert resposta == "Resumo: ok."
    assert "Reunião rápida." in modelo.prompt_recebido


def test_processar_texto_vazio_nao_chama_modelo():
    modelo = ModeloFalso()
    with pytest.raises(agente.TextoVazioError):
        agente.processar("  ", modelo)
    assert modelo.prompt_recebido is None


def test_arquivo_tem_prioridade_sobre_texto_digitado():
    assert agente.escolher_texto("digitado", "do arquivo") == "do arquivo"
    assert agente.escolher_texto("digitado", None) == "digitado"
    assert agente.escolher_texto(None, None) == ""


def test_ler_arquivo_utf8_e_latin1():
    assert agente.ler_arquivo("reunião".encode("utf-8")) == "reunião"
    assert agente.ler_arquivo("reunião".encode("latin-1")) == "reunião"


def test_listar_modelos():
    assert agente.listar_modelos(ClienteFalso(["llama3.2:latest"])) == ["llama3.2:latest"]
    assert agente.listar_modelos(ClienteFalso(falhar=True)) == []


def test_indice_modelo_padrao_aceita_tag_latest():
    modelos = ["qwen2.5:3b", "llama3.2:latest"]
    assert agente.indice_modelo_padrao(modelos, "llama3.2") == 1
    assert agente.indice_modelo_padrao(modelos, "nao-existe") == 0
