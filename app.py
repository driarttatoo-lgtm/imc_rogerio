import streamlit as st
import math
from datetime import date

# Configuração da página
st.set_page_config(page_title="Calculadora de IMC e BF", layout="centered")

# --- ADICIONAR IMAGEM DE FUNDO (URL) ---
url_da_imagem = "https://images.unsplash.com/photo-1517838277536-f5f99be501cd" # Exemplo: foto de academia

css_background = f"""
<style>
.stApp {{
    background-image: linear-gradient(rgba(255, 255, 255, 0.50), rgba(255, 255, 255, 0.50)), url("{url_da_imagem}");
    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
    background-attachment: fixed;
}}
</style>
"""
st.markdown(css_background, unsafe_allow_html=True)
#Fim de código HTML

# --- FUNÇÕES DE CÁLCULO ---
def calcular_bf(genero, cintura, pescoco, altura_cm, quadril=0.0):
    """
    Calcula o percentual de gordura corporal (BF%) usando a fórmula da Marinha Americana.
    Medidas esperadas em centímetros (cm).
    """
    try:
        if altura_cm <= 0 or pescoco <= 0 or cintura <= 0:
            return 0.0
        
        if genero == "Masculino":
            # Fórmula da Marinha para Homens
            termo = cintura - pescoco
            if termo <= 0:
                return 0.0
            bf = 86.010 * math.log10(termo) - 70.041 * math.log10(altura_cm) + 36.76
        else:
            # Fórmula da Marinha para Mulheres
            if quadril <= 0:
                return 0.0
            termo = cintura + quadril - pescoco
            if termo <= 0:
                return 0.0
            bf = 161.278 * math.log10(termo) - 138.394 * math.log10(altura_cm) + 36.76
            
        return max(0.0, bf)  # Garante que não retorne valores negativos
    except ValueError:
        return 0.0

# --- Título e Estilização ---
st.markdown("<h1 style='text-align: center;'>🏋️ Rogerio Moraes</h1>", unsafe_allow_html=True)
st.markdown("<h2 style='text-align: center;'>Acompanhamento Físico</h2>", unsafe_allow_html=True)
st.markdown("---")

# --- Lógica da Data ---
data_atual = date.today()
data_formatada = data_atual.strftime("%d/%m/%y")
st.info(f"📅 **Data da Consulta:** {data_formatada}")

# --- Entrada de Dados ---
col1, col2, col3 = st.columns(3)

with col1:
    nome_completo = st.text_input("Nome do Paciente:", value="Paciente")
    idade = st.number_input("Idade:", min_value=0, max_value=120, value=25)
    genero = st.selectbox("Gênero:", ["Feminino", "Masculino"])

with col2:
    peso = st.number_input("Peso (kg):", min_value=0.0, max_value=300.0, value=70.0, step=0.1)
    altura = st.number_input("Altura (m):", min_value=0.0, max_value=2.50, value=1.70, step=0.01)

with col3:
    circ_pesc = st.number_input("Circ. do pescoço (cm):", min_value=0.0, max_value=100.0, value=35.0, step=0.1)
    circ_cint = st.number_input("Circ. da cintura (cm):", min_value=0.0, max_value=200.0, value=80.0, step=0.1)    
    
    # O quadril só é obrigatório/exibido se for do gênero feminino
    if genero == "Feminino":
        circ_quad = st.number_input("Circ. do quadril (cm):", min_value=0.0, max_value=200.0, value=100.0, step=0.1)
    else:
        circ_quad = 0.0

# --- Botão de Calcular ---
if st.button("Calcular Diagnóstico", type="primary"):
    st.markdown("### Resultado da Análise")
    
    # Validação de Idade
    if idade < 20:
        st.warning(f"⚠️ {nome_completo}, o cálculo de IMC para menores de 20 anos pode ser inconclusivo pelos parâmetros padrão da OMS.")
    
    # Conversão da altura para centímetros
    altura_cm = altura * 100

    # Cálculos principais
    imc = peso / (altura ** 2) if altura > 0 else 0
    bf_porcentagem = calcular_bf(genero, circ_cint, circ_pesc, altura_cm, circ_quad)
    mg = peso * (bf_porcentagem / 100)
    mm = peso - mg
    
    # Exibição dos Resultados Básicos
    st.write(f"**Paciente:** {nome_completo} ({genero})")
    
    col_res1, col_res2 = st.columns(2)
    with col_res1:
        st.metric(label="IMC", value=f"{imc:.2f}")
        st.metric(label="Massa Magra", value=f"{mm:.2f} kg")
    with col_res2:
        st.metric(label="BF % (Gordura)", value=f"{bf_porcentagem:.2f}%")
        st.metric(label="Massa Gorda", value=f"{mg:.2f} kg")

    st.markdown("---")
    st.markdown("#### Classificações:")

    # --- Lógica de Classificação IMC ---
    if 18.5 <= imc <= 24.9:
        st.success(f"✅ **IMC ({imc:.1f}):** Parabéns {nome_completo}, está na faixa de Peso Normal!")
    elif imc < 18.5:
        st.warning(f"🟡 **IMC ({imc:.1f}):** Atenção! Abaixo do peso ideal.")
    else:
        st.error(f"🔴 **IMC ({imc:.1f}):** Atenção! Acima do peso ideal(Sobrepeso/Obesidade).")

        # --- Lógica de Classificação BF% Dinâmica ---
        # Define os limites baseados no gênero
    if genero == "Feminino":
        limite_baixo, limite_alto = 14.0, 31.0
    else:
        limite_baixo, limite_alto = 6.0, 24.0

    # Validação do BF
    if limite_baixo <= bf_porcentagem <= limite_alto:
        st.success(f"✅ **Gordura Corporal ({bf_porcentagem:.1f}%):** Dentro da faixa saudável para o gênero {genero}.")
    elif bf_porcentagem < limite_baixo:
        st.warning(f"🟡 **Gordura Corporal ({bf_porcentagem:.1f}%):** Percentual de gordura excessivamente baixo.")
    else:
        st.error(f"🔴 **Gordura Corporal ({bf_porcentagem:.1f}%):** Percentual de gordura elevado (Acima de {limite_alto}%).")

# --- Rodapé ---
st.markdown("---")
st.caption("Desenvolvido para acompanhamento físico — Rogerio Moraes")

# Para rodar o código no navegador:
# streamlit run importstreamlit3.st.py
# streamlit run calculo_imc_st.py