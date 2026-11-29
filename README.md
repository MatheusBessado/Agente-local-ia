# Agente local de IA

Aplicação web que transforma anotações e transcrições de reuniões em um resumo e em uma lista de tarefas priorizadas. Tudo roda na sua máquina, usando o modelo de linguagem **Llama 3.2** através do **Ollama**. Nenhum texto é enviado para serviços externos.

## Tecnologias

- [Streamlit](https://streamlit.io): interface web em Python
- [Ollama](https://ollama.com): executa modelos de linguagem localmente
- [LangChain](https://www.langchain.com): integra o app ao modelo e organiza o prompt

## Pré-requisitos

- Python 3.10 ou superior
- [Ollama](https://ollama.com/download) instalado e em execução
- Cerca de 2 GB de espaço livre para o modelo `llama3.2`

## Instalação

**1. Baixe o modelo no Ollama** (faça isso uma vez):

```bash
ollama pull llama3.2
```

Para confirmar que o modelo está disponível, rode `ollama list`.

**2. Clone o repositório:**

```bash
git clone https://github.com/MatheusBessado/Agente-local-ia.git
cd Agente-local-ia
```

**3. Crie e ative um ambiente virtual:**

No Windows (PowerShell ou Prompt de Comando):
```bash
python -m venv .venv
.venv\Scripts\activate
```

No Linux ou macOS:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**4. Instale as dependências:**

```bash
pip install -r requirements.txt
```

## Como usar

**1. Inicie o app:**

```bash
streamlit run app.py
```

O navegador abre em `http://localhost:8501`. Se a porta estiver ocupada, o Streamlit mostra outra porta no terminal.

**2. Escolha o modelo** na barra lateral, em **Modelo local**.

**3. Forneça o texto**, de um destes jeitos:
- Na aba **Digitar texto**, cole as anotações ou a transcrição.
- Na aba **Enviar arquivo .txt**, envie um arquivo de texto. Se houver arquivo enviado, ele tem prioridade sobre o texto digitado.

**4. Clique em "Processar com IA local".** O app mostra:
- um **resumo** de duas frases;
- uma **tabela de tarefas** com as colunas Tarefa, Responsável, Prazo e Prioridade.

Quando o texto não informa responsável ou prazo, a tabela mostra "Não informado".

**5. Baixe o resultado** com o botão **Baixar resultado (.md)**.

Para testar, use o arquivo `transcricao_exemplo.txt`, que já vem no repositório.

## Estrutura do projeto

```
Agente-local-ia/
├── app.py                  # Interface Streamlit (só a parte visual)
├── agente.py               # Lógica do agente: prompt, chamada ao modelo, leitura de arquivo
├── tests/
│   └── test_agente.py      # Testes automáticos (rodam sem o Ollama)
├── requirements.txt        # Dependências do app
├── requirements-dev.txt    # Dependências extras para desenvolvimento (pytest)
├── pytest.ini              # Configuração dos testes
├── .streamlit/
│   └── config.toml         # Tema visual (cores e fonte)
├── transcricao_exemplo.txt # Texto de exemplo para testes
└── README.md
```

## Testes

Os testes verificam a lógica do agente usando um modelo falso, então não precisam do Ollama ligado:

```bash
pip install -r requirements-dev.txt
python -m pytest
```

## Personalização

- **Modelo padrão:** defina a variável de ambiente `AGENTE_MODELO` (ex.: `AGENTE_MODELO=qwen2.5:3b`) ou altere `MODELO_PADRAO` no `agente.py`.
- **Endereço do Ollama:** se ele não estiver em `http://localhost:11434`, defina `OLLAMA_HOST`.
- **Prompt:** o texto enviado ao modelo fica em `TEMPLATE_PROMPT`, no `agente.py`.
- **Cores:** edite `.streamlit/config.toml`.

## Solução de problemas

| Sintoma | Causa provável | Solução |
|---|---|---|
| `ModuleNotFoundError: No module named 'streamlit'` (ou outro pacote) | O app está rodando com um Python sem as dependências | Ative a `.venv` antes de rodar, ou use `.venv\Scripts\python.exe -m streamlit run app.py` |
| "Não foi possível listar os modelos do Ollama" | O Ollama não está em execução | Abra o Ollama e confira se `http://localhost:11434` responde |
| Erro informando que o modelo não está instalado | O `llama3.2` não foi baixado | Rode `ollama pull llama3.2` |
| "Port 8501 is not available" | Outro processo usa a porta | Use `streamlit run app.py --server.port 8502` |

## Privacidade

O processamento é feito localmente pelo Ollama. O app não faz chamadas a APIs externas. Mesmo assim, não versione textos sensíveis: substitua por exemplos fictícios antes de publicar qualquer transcrição real.
