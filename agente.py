"""Lógica do agente: tudo o que não depende da interface (Streamlit).

Separar a lógica da interface deixa o código mais fácil de testar e de reaproveitar:
o mesmo agente pode ser usado pelo app, por um script de terminal ou por testes.
"""

import os

from langchain_core.prompts import PromptTemplate
from langchain_ollama import OllamaLLM
from ollama import Client

# Modelo usado quando não for possível listar os modelos instalados.
# Pode ser trocado sem mexer no código com a variável de ambiente AGENTE_MODELO.
MODELO_PADRAO = os.getenv("AGENTE_MODELO", "llama3.2")

# Endereço do Ollama. None faz a biblioteca usar o padrão (http://localhost:11434)
# ou a variável de ambiente OLLAMA_HOST, se ela existir.
OLLAMA_HOST = os.getenv("OLLAMA_HOST") or None

# Prompt separado em uma constante, sem indentação, para a resposta sair limpa.
# A única variável é {texto}, preenchida com o que o usuário digitou ou enviou.
TEMPLATE_PROMPT = PromptTemplate.from_template("""Você é um assistente de produtividade de alta performance.
Sua função é analisar anotações e transformá-las em uma lista de tarefas priorizadas.

Analise o texto abaixo e responda em português, no formato:

1- Resumo: exatamente duas frases sobre o texto.

2- Tarefas: uma tabela Markdown com as colunas
| Tarefa | Responsável | Prazo | Prioridade |
- Prioridade deve ser Alta, Média ou Baixa.
- Se o responsável ou o prazo não estiver no texto, escreva "Não informado".

Texto:
{texto}
""")


class TextoVazioError(ValueError):
    """O usuário pediu para processar, mas não mandou texto."""


def ler_arquivo(conteudo: bytes) -> str:
    """Converte os bytes de um .txt enviado em texto.

    Tenta UTF-8 primeiro (o padrão atual). Se falhar, usa Latin-1, comum em
    arquivos antigos do Windows, para não aparecerem caracteres quebrados.
    """
    try:
        return conteudo.decode("utf-8")
    except UnicodeDecodeError:
        return conteudo.decode("latin-1")


def escolher_texto(texto_digitado: str | None, texto_arquivo: str | None) -> str:
    """Decide qual texto processar: o arquivo enviado tem prioridade."""
    if texto_arquivo is not None:
        return texto_arquivo
    return texto_digitado or ""


def montar_prompt(texto: str) -> str:
    """Preenche o template com o texto do usuário.

    Lança TextoVazioError se o texto estiver vazio ou só com espaços.
    """
    if not texto or not texto.strip():
        raise TextoVazioError("Insira um texto ou envie um arquivo para processar.")
    return TEMPLATE_PROMPT.format(texto=texto.strip())


def listar_modelos(cliente: Client | None = None) -> list[str]:
    """Lista os modelos instalados no Ollama. Devolve [] se o Ollama não responder."""
    try:
        cliente = cliente or Client(host=OLLAMA_HOST)
        return [m.model for m in cliente.list().models]
    except Exception:
        return []


def indice_modelo_padrao(modelos: list[str], padrao: str = MODELO_PADRAO) -> int:
    """Posição do modelo padrão na lista, para já vir selecionado na tela.

    O Ollama lista os nomes com a tag (ex.: "llama3.2:latest"), então
    "llama3.2" também precisa casar com "llama3.2:latest".
    """
    for i, nome in enumerate(modelos):
        if nome == padrao or nome == f"{padrao}:latest":
            return i
    return 0


def criar_llm(modelo: str) -> OllamaLLM:
    """Cria o objeto que conversa com o modelo local."""
    return OllamaLLM(model=modelo, base_url=OLLAMA_HOST)


def processar(texto: str, llm) -> str:
    """Executa o agente: monta o prompt, chama o modelo e devolve a resposta.

    `llm` é qualquer objeto com o método .invoke(prompt). No app é um OllamaLLM;
    nos testes é um modelo falso, assim os testes rodam sem o Ollama.
    """
    prompt = montar_prompt(texto)
    return llm.invoke(prompt).strip()
