import speech_recognition as sr
import asyncio
import edge_tts
import pygame
import wikipedia
from datetime import datetime
import os

# ==========================================
# CONFIGURAÇÕES DO SISTEMA
# ==========================================

VOZ = "pt-BR-AntonioNeural"  # Voz masculina em português do Brasil
ARQUIVO_HISTORICO = "historico_chatbot.txt"  # Arquivo para salvar conversas

pygame.init()
pygame.mixer.init()
recognizer = sr.Recognizer()  # Inicializa o reconhecedor de voz uma vez só

# ==========================================
# FUNÇÃO: SALVAR HISTÓRICO EM ARQUIVO
# ==========================================

def salvar_historico(pergunta, resposta):
    """Salva cada interação em um arquivo de texto para consulta futura"""
    try:
        data_hora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        with open(ARQUIVO_HISTORICO, "a", encoding="utf-8") as arquivo:
            arquivo.write(f"[{data_hora}]\n")
            arquivo.write(f"Usuário: {pergunta}\n")
            arquivo.write(f"Chatbot: {resposta}\n")
            arquivo.write("-" * 50 + "\n")
    except Exception as e:
        print(f"⚠️ Aviso: Não foi possível salvar o histórico. Erro: {e}")

# ==========================================
# FUNÇÃO: FALAR (Texto → Áudio)
# ==========================================

async def falar(texto):
    """Converte texto em fala, reproduz e limpa os arquivos temporários"""
    print(f"\n🤖 Chatbot: {texto}")
    resposta_para_salvar = texto
    arquivo = "voz_temp.mp3"

    try:
        # Gera o áudio com voz neural de alta qualidade
        communicate = edge_tts.Communicate(texto, voice=VOZ)
        await communicate.save(arquivo)

        # Reproduz o áudio
        pygame.mixer.music.load(arquivo)
        pygame.mixer.music.play()

        # Aguarda a fala terminar antes de continuar
        while pygame.mixer.music.get_busy():
            await asyncio.sleep(0.1)

        # Libera recursos e remove arquivo temporário
        pygame.mixer.music.unload()
        await asyncio.sleep(0.5)
        if os.path.exists(arquivo):
            os.remove(arquivo)

    except Exception as erro:
        print(f"⚠️ Aviso: Sistema de áudio indisponível. Mensagem: {texto}")

    return resposta_para_salvar

# ==========================================
# FUNÇÃO: OUVIR / ENTRADA DE DADOS
# ==========================================

def ouvir():
    """
    Tenta capturar áudio do microfone.
    Se NÃO houver microfone disponível (como na faculdade),
    muda automaticamente para entrada por TECLADO.
    """
    # Tenta usar o Microfone primeiro
    try:
        with sr.Microphone() as source:
            print("\n🎤 Modo voz ativado - Ouvindo... (Fale agora ou aguarde para digitar)")
            recognizer.adjust_for_ambient_noise(source, duration=0.5)  # Ajusta para ruído do ambiente
            audio = recognizer.listen(source, timeout=3, phrase_time_limit=5)

        texto = recognizer.recognize_google(audio, language="pt-BR")
        print(f"👤 Você disse: {texto}")
        return texto.lower()

    # Se der erro (não tem microfone ou não entendeu), usa o TECLADO
    except:
        print("\n⌨️ Modo texto ativado - Digite sua pergunta:")
        texto_digitado = input(">>> ")
        return texto_digitado.lower()

# ==========================================
# INTELIGÊNCIA ARTIFICIAL - LÓGICA DE RESPOSTAS
# ==========================================

async def responder(pergunta):
    """Processa a entrada e retorna a resposta adequada"""
    resposta_texto = ""

    # 🟢 COMANDO DE AJUDA
    if "ajuda" in pergunta or "o que você sabe fazer" in pergunta or "funções" in pergunta:
        resposta_texto = "Eu sou o assistente inteligente. Sei: cumprimentar, dizer horas e data, explicar sobre Python, Inteligência Artificial e Redes, responder sobre o Brasil, sobre a Unipiaget e o Professor, fazer contas, pesquisar na Wikipédia e salvar nosso histórico."

    # 🎓 SOBRE A FACULDADE (COLOCADO ANTES PARA TER PRIORIDADE)
    elif "unipiaget" in pergunta or "faculdade" in pergunta or "universidade piaget" in pergunta:
        resposta_texto = "A Unipiaget é uma instituição de ensino superior comprometida com a qualidade acadêmica e a formação de profissionais capacitados para o mercado de trabalho e a pesquisa."

    # 👨‍🏫 SOBRE O PROFESSOR
    elif "professor" in pergunta or "antonio zena" in pergunta or "orientador" in pergunta:
        resposta_texto = "O Professor Doutor Antonio C. Zena é especialista em tecnologia e inteligência artificial, responsável por guiar nossos estudos e projetos na área de computação."

    # 🟢 SAUDAÇÕES
    elif "oi" in pergunta or "olá" in pergunta or "bom dia" in pergunta or "boa tarde" in pergunta:
        resposta_texto = "Olá! Tudo bem? Sou o seu assistente virtual. Como posso ajudar hoje?"

    # 🕒 HORÁRIO ATUAL
    elif "horas" in pergunta or "hora" in pergunta or "horário" in pergunta:
        agora = datetime.now().strftime("%H:%M")
        resposta_texto = f"Agora são exatamente {agora} horas."

    # 📅 DATA ATUAL
    elif "data" in pergunta or "dia é hoje" in pergunta or "qual a data" in pergunta:
        hoje = datetime.now().strftime("%d de %B de %Y")
        resposta_texto = f"Hoje é dia {hoje}."

    # 🐍 SOBRE PYTHON
    elif "python" in pergunta or "linguagem de programação" in pergunta:
        resposta_texto = "Python é uma linguagem de programação interpretada, de alto nível e muito versátil. É a mais usada no mundo para Inteligência Artificial, Ciência de Dados, Automação e Desenvolvimento Web."

    # 🧠 SOBRE INTELIGÊNCIA ARTIFICIAL
    elif "inteligência artificial" in pergunta or "ia" in pergunta:
        resposta_texto = "Inteligência Artificial é a área da computação que cria sistemas capazes de simular o raciocínio humano, aprender com dados, reconhecer padrões e tomar decisões."

    # 🌐 SOBRE REDES DE COMPUTADORES
    elif "rede" in pergunta or "internet" in pergunta:
        resposta_texto = "Redes de computadores são conjuntos de dispositivos conectados entre si para trocar dados e compartilhar recursos, como arquivos e internet."

    # 🇧🇷 HISTÓRIA DO BRASIL
    elif "descobriu o brasil" in pergunta or "quem descobriu o brasil" in pergunta:
        resposta_texto = "O território brasileiro foi descoberto por Pedro Álvares Cabral no dia 22 de abril de 1500, durante uma expedição portuguesa que chegou ao litoral sul da atual Bahia."

    # 🧮 CALCULADORA INTELIGENTE
    elif "quanto é" in pergunta or "calcule" in pergunta or "calculadora" in pergunta:
        try:
            conta = pergunta.replace("quanto é", "").replace("calcule", "").strip()
            resultado = eval(conta)  # Executa o cálculo matemático
            resposta_texto = f"O resultado de {conta} é igual a {resultado}."
        except:
            resposta_texto = "Desculpe, não entendi a operação matemática. Tente usar números e símbolos como + - * / ."

    # 🔎 PESQUISA AVANÇADA NA WIKIPÉDIA
    elif "pesquise" in pergunta or "pesquisar" in pergunta or "busque" in pergunta:
        try:
            tema = pergunta.replace("pesquise", "").replace("pesquisar", "").replace("busque", "").strip()

            if tema == "":
                resposta_texto = "Por favor, diga qual assunto você quer que eu pesquise."
            else:
                wikipedia.set_lang("pt")  # Define idioma português
                resumo = wikipedia.summary(tema, sentences=3)  # Pega 3 frases (mais completo)
                resposta_texto = f"Aqui está o que encontrei sobre {tema}: {resumo}"
        except Exception:
            resposta_texto = "Não encontrei informações detalhadas sobre esse tema na Wikipédia. Tente pesquisar outro assunto."

    # ❌ ENCERRAMENTO
    elif "encerrar" in pergunta or "sair" in pergunta or "tchau" in pergunta:
        resposta_texto = "Encerrando o sistema. Foi um prazer ajudar! Até a próxima."
        # Salva a despedida e encerra
        salvar_historico(pergunta, resposta_texto)
        await falar(resposta_texto)
        return False  # Sinaliza para parar o loop

    # ❓ RESPOSTA PADRÃO (quando não sabe responder)
    else:
        resposta_texto = "Ainda não aprendi sobre esse assunto, mas estou sempre evoluindo. Peça ajuda para ver o que eu já sei fazer."

    # 💾 Salva tudo no histórico antes de falar
    salvar_historico(pergunta, resposta_texto)

    # 🗣️ Fala ou mostra a resposta
    await falar(resposta_texto)

    return True  # Continua o programa rodando

# ==========================================
# LOOP PRINCIPAL DO PROGRAMA
# ==========================================

async def main():
    # Mensagem de boas-vindas
    await falar("Sistema iniciado com sucesso! Assistente virtual da Unipiaget pronto para interagir.")
    print("📝 Dica: Digite 'ajuda' para ver todas as minhas funções.")

    ativo = True
    while ativo:
        pergunta = ouvir()
        if pergunta != "":
            ativo = await responder(pergunta)

# ==========================================
# EXECUTAR O SISTEMA
# ==========================================

if __name__ == "__main__":
    asyncio.run(main())

#david