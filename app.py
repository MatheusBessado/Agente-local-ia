"""Interface web (Streamlit). A lógica do agente fica em agente.py."""

import streamlit as st

import agente


# O cache dura 30 segundos, assim a lista atualiza quando você baixa um modelo novo.
@st.cache_data(ttl=30)
def listar_modelos():
    return agente.listar_modelos()


# @st.cache_resource cria o modelo uma vez para cada nome de modelo
# e reutiliza o objeto nos cliques seguintes.
@st.cache_resource
def carregar_llm(modelo):
    return agente.criar_llm(modelo)


# Configura a página (deve ser o primeiro comando st.* do script)
st.set_page_config(page_title="Agente local de IA", page_icon="🤖", layout="wide")

# Barra lateral: configurações
with st.sidebar:
    st.header("⚙️ Configurações")
    modelos = listar_modelos()
    if modelos:
        modelo = st.selectbox(
            "Modelo local", modelos, index=agente.indice_modelo_padrao(modelos)
        )
    else:
        st.warning("Não foi possível listar os modelos do Ollama. Usando o padrão.")
        modelo = agente.MODELO_PADRAO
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

texto_arquivo = agente.ler_arquivo(arquivo.getvalue()) if arquivo is not None else None
texto_final = agente.escolher_texto(texto_digitado, texto_arquivo)

# Botão de processamento
if st.button("▶ Processar com IA local", type="primary"):
    st.session_state["resposta"] = None
    st.session_state["erro"] = None
    try:
        with st.spinner("O agente está pensando, aguarde..."):
            st.session_state["resposta"] = agente.processar(texto_final, carregar_llm(modelo))
    except agente.TextoVazioError as erro:
        st.warning(str(erro))
    except Exception as erro:
        # Se o Ollama não estiver rodando, guardamos a mensagem em vez de quebrar a página.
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
