import streamlit as st
from ollama import Client
from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate


# Modelo usado quando não for possível listar os modelos instalados.
MODELO_PADRAO = "llama3.2"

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


# Lista os modelos instalados no Ollama. O cache dura 30 segundos,
# assim a lista atualiza quando você baixa um modelo novo.
@st.cache_data(ttl=30)
def listar_modelos():
    try:
        return [m.model for m in Client().list().models]
    except Exception:
        return []


# @st.cache_resource cria o modelo uma vez para cada nome de modelo
# e reutiliza o objeto nos cliques seguintes.
@st.cache_resource
def carregar_llm(modelo):
    return OllamaLLM(model=modelo)


# Configura a página (deve ser o primeiro comando st.* do script)
st.set_page_config(page_title="Agente local de IA", page_icon="🤖", layout="wide")

# Barra lateral: configurações
with st.sidebar:
    st.header("⚙️ Configurações")
    modelos = listar_modelos()
    if modelos:
        indice = modelos.index(MODELO_PADRAO) if MODELO_PADRAO in modelos else 0
        modelo = st.selectbox("Modelo local", modelos, index=indice)
    else:
        st.warning("Não foi possível listar os modelos do Ollama. Usando o padrão.")
        modelo = MODELO_PADRAO
    st.caption("🔒 Tudo roda na sua máquina. Nenhum dado é enviado para fora.")

# Cabeçalho
st.title("🤖 Agente local de IA")
st.caption("Transforme anotações em um resumo e em uma lista de tarefas priorizadas.")

# Entrada: duas abas, uma para digitar e outra para enviar arquivo
aba_texto, aba_arquivo = st.tabs(["✍️ Digitar texto", "📄 Enviar arquivo .txt"])

with aba_texto:
    texto_digitado = st.text_area(
        "Anotações",
        height=220,
        placeholder="Cole aqui a transcrição ou as anotações...",
        label_visibility="collapsed",
    )

with aba_arquivo:
    arquivo = st.file_uploader("Arquivo .txt", type=["txt"])

# Se um arquivo foi enviado, ele tem prioridade sobre o texto digitado.
if arquivo is not None:
    texto_final = arquivo.getvalue().decode("utf-8", errors="replace")
else:
    texto_final = texto_digitado

# Botão de processamento
if st.button("▶ Processar com IA local", type="primary"):
    if not texto_final or not texto_final.strip():
        st.session_state["resposta"] = None
        st.session_state["erro"] = None
        st.warning("Por favor, insira um texto ou envie um arquivo para processar.")
    else:
        with st.spinner("O agente está pensando, aguarde..."):
            prompt = TEMPLATE_PROMPT.format(texto=texto_final)
            # Se o Ollama não estiver rodando, guardamos a mensagem em vez de quebrar a página.
            try:
                st.session_state["resposta"] = carregar_llm(modelo).invoke(prompt)
                st.session_state["erro"] = None
            except Exception as erro:
                st.session_state["resposta"] = None
                st.session_state["erro"] = str(erro)

# Exibição do erro (se houver)
if st.session_state.get("erro"):
    st.error(
        "Não foi possível falar com o modelo. Verifique se o Ollama está rodando "
        f"e se o modelo '{modelo}' está instalado.\n\nDetalhe: {st.session_state['erro']}"
    )

# Exibição do resultado, guardado em session_state para continuar na tela após cliques
resposta = st.session_state.get("resposta")
if resposta:
    with st.container(border=True):
        st.subheader("📋 Respostas")
        st.markdown(resposta)

    st.download_button(
        "⬇️ Baixar resultado (.md)",
        data=resposta,
        file_name="tarefas.md",
        mime="text/markdown",
    )
