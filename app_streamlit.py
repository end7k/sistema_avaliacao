import streamlit as st
import hashlib
import datetime
import csv
import os
import io
import matplotlib.pyplot as plt

# ============================================================
# CONFIGURAÇÕES
# ============================================================
PASTA_DADOS = "dados"
ARQUIVO_RESULTADOS = os.path.join(PASTA_DADOS, "resultados.csv")

QUESTOES = [
    "Uso o celular logo ao acordar.",
    "Verifico notificações durante conversas presenciais.",
    "Sinto ansiedade quando fico sem internet.",
    "Perco noção do tempo navegando em redes sociais.",
    "Uso telas para evitar sentimentos desconfortáveis.",
    "Dificuldade em focar em tarefas longas sem checar o celular.",
    "Durmo com o celular ao lado da cabeça.",
    "Sinto que meu uso de telas prejudica meu sono."
]

ESCALA = ["Discordo totalmente", "Discordo", "Neutro", "Concordo", "Concordo totalmente"]

# ============================================================
# FUNÇÕES AUXILIARES
# ============================================================
def gerar_id_anonimo():
    base = datetime.datetime.now().isoformat().encode()
    return hashlib.sha256(base).hexdigest()[:8].upper()

def classificar(escore):
    if escore <= 13:
        return "Baixo"
    elif escore <= 26:
        return "Moderado"
    return "Elevado"

def inicializar_estado():
    if "etapa" not in st.session_state:
        st.session_state.etapa = "tcle"
    if "id_anonimo" not in st.session_state:
        st.session_state.id_anonimo = gerar_id_anonimo()
    if "indice_atual" not in st.session_state:
        st.session_state.indice_atual = 0
    if "respostas" not in st.session_state:
        st.session_state.respostas = [None] * len(QUESTOES)
    if "tempos_itens" not in st.session_state:
        st.session_state.tempos_itens = [0] * len(QUESTOES)
    if "inicio_item" not in st.session_state:
        st.session_state.inicio_item = datetime.datetime.now()
    if "respostas_finais" not in st.session_state:
        st.session_state.respostas_finais = None
    if "tempos_finais" not in st.session_state:
        st.session_state.tempos_finais = None

# ============================================================
# TELA 1 — TCLE
# ============================================================
def tela_tcle():
    st.title("Sistema de Avaliação — TCLE")
    st.markdown("""
    **TERMO DE CONSENTIMENTO LIVRE E ESCLARECIDO**

    Esta avaliação simula a aplicação informatizada de um questionário sobre hábitos digitais.

    • Seus dados pessoais NÃO serão vinculados às respostas.
    • Um ID anônimo será gerado automaticamente (LGPD / sigilo profissional).
    • O tempo de resposta por item será registrado para controle de qualidade.
    • Os resultados servem apenas para fins educacionais/demonstração.
    • A interpretação clínica final cabe exclusivamente ao psicólogo (CFP/ITC).

    Ao marcar abaixo, você concorda em participar voluntariamente.
    """)

    aceite = st.checkbox("Li e aceito os termos acima")

    if st.button("ACEITO E CONTINUAR", type="primary", disabled=not aceite):
        st.session_state.etapa = "questionario"
        st.session_state.inicio_item = datetime.datetime.now()
        st.rerun()

# ============================================================
# TELA 2 — QUESTIONÁRIO
# ============================================================
def tela_questionario():
    st.title("Avaliação de Hábitos Digitais")

    indice = st.session_state.indice_atual
    total = len(QUESTOES)

    st.progress(indice / total)
    st.write(f"Questão {indice + 1} de {total}")

    pergunta = QUESTOES[indice]
    st.write(f"**{pergunta}**")

    resposta = st.radio(
        "Selecione uma opção:",
        options=list(range(len(ESCALA))),
        format_func=lambda i: ESCALA[i],
        key=f"radio_{indice}",
        index=None
    )

    if st.button("PRÓXIMA", type="primary"):
        if resposta is None:
            st.warning("Selecione uma opção antes de continuar.")
        else:
            agora = datetime.datetime.now()
            delta = (agora - st.session_state.inicio_item).total_seconds()

            st.session_state.respostas[indice] = resposta
            st.session_state.tempos_itens[indice] = round(delta, 2)

            if indice < total - 1:
                st.session_state.indice_atual += 1
                st.session_state.inicio_item = datetime.datetime.now()
                st.rerun()
            else:
                st.session_state.respostas_finais = list(st.session_state.respostas)
                st.session_state.tempos_finais = list(st.session_state.tempos_itens)
                st.session_state.etapa = "laudo"
                st.rerun()

# ============================================================
# TELA 3 — LAUDO
# ============================================================
def tela_laudo():
    st.title("Laudo Técnico — Resultado")

    id_anonimo = st.session_state.id_anonimo
    respostas = st.session_state.respostas_finais
    tempos_itens = st.session_state.tempos_finais

    escore_bruto = sum(r + 1 for r in respostas)
    classificacao = classificar(escore_bruto)
    tempo_total = round(sum(tempos_itens), 2)
    tempo_medio = round(tempo_total / len(tempos_itens), 2)

    # Identificação e Resultados lado a lado
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Identificação")
        st.text(f"ID Anônimo: {id_anonimo}")
        st.text(f"Data/Hora: {datetime.datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    with col2:
        st.subheader("Resultados")
        st.text(f"Escore Total: {escore_bruto} / 40")
        cor = "🔴" if classificacao == "Elevado" else ("🟠" if classificacao == "Moderado" else "🟢")
        st.text(f"Classificação: {cor} {classificacao}")
        st.text(f"Tempo Total: {tempo_total}s  |  Médio/Item: {tempo_medio}s")

    st.divider()

    # Gráficos
    st.subheader("Visualizações")

    questoes_labels = [f"Q{i+1}" for i in range(len(QUESTOES))]
    escores_itens = [r + 1 for r in respostas]

    col_g1, col_g2 = st.columns(2)

    with col_g1:
        fig1, ax1 = plt.subplots(figsize=(5, 3))
        bars = ax1.bar(questoes_labels, escores_itens, color="#1976D2", edgecolor="white", width=0.6)
        ax1.set_title("Escore por Questão", fontweight="bold")
        ax1.set_ylabel("Pontuação (1-5)")
        ax1.set_ylim(0, 5.5)
        ax1.tick_params(axis='x', labelsize=8)
        ax1.tick_params(axis='y', labelsize=8)
        for bar, val in zip(bars, escores_itens):
            ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, str(val),
                     ha='center', va='bottom', fontsize=8)
        fig1.tight_layout()
        st.pyplot(fig1)

    with col_g2:
        fig2, ax2 = plt.subplots(figsize=(5, 3))
        ax2.plot(questoes_labels, tempos_itens, marker='o', color="#D32F2F", linewidth=2, markersize=5)
        ax2.set_title("Tempo de Resposta por Item", fontweight="bold")
        ax2.set_ylabel("Tempo (s)")
        ax2.set_xlabel("Questão")
        ax2.tick_params(axis='x', labelsize=8)
        ax2.tick_params(axis='y', labelsize=8)
        ax2.grid(True, alpha=0.3)
        fig2.tight_layout()
        st.pyplot(fig2)

    st.divider()

    # Detalhamento
    st.subheader("Detalhamento por Questão")
    for i, (resp, tempo) in enumerate(zip(respostas, tempos_itens)):
        st.write(f"Q{i+1}: {ESCALA[resp]}  |  Tempo: {tempo}s")

    st.divider()

    # Aviso ético
    st.error("""
    ⚠ **AVISO ÉTICO (ITC/CFP)**

    Este sistema realiza processamento automatizado de dados e apoia a triagem.

    **A INTERPRETAÇÃO CLÍNICA FINAL E A DEVOLUTIVA SÃO ATRIBUIÇÃO EXCLUSIVA DO PSICÓLOGO.**
    """)

    # Salvar CSV local (com tratamento de erro)
    try:
        os.makedirs(PASTA_DADOS, exist_ok=True)
        registro = [
            id_anonimo,
            datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            tempo_total,
            escore_bruto,
            classificacao,
            tempo_medio
        ] + [r + 1 for r in respostas] + tempos_itens

        existe = os.path.exists(ARQUIVO_RESULTADOS)
        with open(ARQUIVO_RESULTADOS, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, delimiter=";")
            if not existe:
                writer.writerow([
                    "ID_ANONIMO", "DATA_HORA", "TEMPO_TOTAL_SEG",
                    "ESCORO_TOTAL", "CLASSIFICACAO", "TEMPO_MEDIO_ITEM"
                ] + [f"Q{i+1}" for i in range(len(QUESTOES))] + [f"TEMPO_Q{i+1}" for i in range(len(QUESTOES))])
            writer.writerow(registro)

        # Download do CSV
        output = io.StringIO()
        writer = csv.writer(output, delimiter=";")
        writer.writerow([
            "ID_ANONIMO", "DATA_HORA", "TEMPO_TOTAL_SEG",
            "ESCORO_TOTAL", "CLASSIFICACAO", "TEMPO_MEDIO_ITEM"
        ] + [f"Q{i+1}" for i in range(len(QUESTOES))] + [f"TEMPO_Q{i+1}" for i in range(len(QUESTOES))])
        writer.writerow(registro)

        st.download_button(
            label="BAIXAR RESULTADO (CSV)",
            data=output.getvalue(),
            file_name=f"resultado_{id_anonimo}.csv",
            mime="text/csv",
            type="primary"
        )
        st.success("Resultado salvo com sucesso!")

    except PermissionError:
        st.error("""
        ❌ **Não foi possível salvar o CSV localmente.**

        Provavelmente o arquivo `dados/resultados.csv` está aberto no Excel ou em outro programa.
        Feche o arquivo e tente novamente, ou clique em **BAIXAR RESULTADO (CSV)** para salvar manualmente.
        """)
    except Exception as e:
        st.error(f"Erro ao salvar: {e}")

    st.divider()

    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("NOVA AVALIAÇÃO"):
            st.session_state.etapa = "tcle"
            st.session_state.id_anonimo = gerar_id_anonimo()
            st.session_state.indice_atual = 0
            st.session_state.respostas = [None] * len(QUESTOES)
            st.session_state.tempos_itens = [0] * len(QUESTOES)
            st.session_state.inicio_item = datetime.datetime.now()
            st.session_state.respostas_finais = None
            st.session_state.tempos_finais = None
            st.rerun()
    with col_b:
        if st.button("SAIR"):
            st.stop()

# ============================================================
# FLUXO PRINCIPAL
# ============================================================
def main():
    inicializar_estado()

    if st.session_state.etapa == "tcle":
        tela_tcle()
    elif st.session_state.etapa == "questionario":
        tela_questionario()
    elif st.session_state.etapa == "laudo":
        tela_laudo()

if __name__ == "__main__":
    main()