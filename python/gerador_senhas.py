"""
Gerador de Senhas Seguras (versão completa)
--------------------------------------------
Recursos:
- Senha aleatória com critérios configuráveis (maiúsculas, minúsculas, números, símbolos)
- Garante pelo menos um caractere de cada tipo selecionado
- Opção de remover caracteres ambíguos (l, 1, I, O, 0, etc.)
- Modo "passphrase" (ex: cavalo-nuvem-jardim-42), mais fácil de memorizar
- Cálculo de força da senha (entropia em bits)
- Geração de várias senhas de uma vez
- Salvar senhas geradas em arquivo .txt com data/hora
- Copia automaticamente a última senha para a área de transferência
- Utilizável via perguntas interativas OU por linha de comando (argparse)

Módulos: string, secrets, math, argparse, datetime, pyperclip (opcional)
"""

import string
import secrets
import math
import argparse
from datetime import datetime

try:
    import pyperclip
    CLIPBOARD_DISPONIVEL = True
except ImportError:
    CLIPBOARD_DISPONIVEL = False

# Caracteres considerados ambíguos / fáceis de confundir na leitura
AMBIGUOS = "l1IO0|"

# Pequena lista de palavras em português para o modo passphrase
PALAVRAS = [
    "abelha", "amora", "arvore", "azul", "barco", "cachoeira", "cavalo",
    "cebola", "chuva", "cidade", "coral", "cristal", "diamante", "dourado",
    "estrela", "fenix", "floresta", "foguete", "girassol", "gruta",
    "guitarra", "jardim", "lagoa", "leao", "lobo", "lua", "montanha",
    "neblina", "neve", "nuvem", "oceano", "orvalho", "pantera", "papagaio",
    "pedra", "pinguim", "planeta", "praia", "raposa", "relampago", "rio",
    "sol", "tempestade", "tigre", "trovao", "vale", "vento", "vulcao",
    "zebra", "aurora"
]


def montar_conjunto_caracteres(usar_maiusculas, usar_minusculas, usar_numeros,
                                usar_simbolos, sem_ambiguos=False):
    """Monta o conjunto de caracteres disponíveis, separado por categoria."""
    categorias = {}
    if usar_maiusculas:
        categorias["maiusculas"] = string.ascii_uppercase
    if usar_minusculas:
        categorias["minusculas"] = string.ascii_lowercase
    if usar_numeros:
        categorias["numeros"] = string.digits
    if usar_simbolos:
        categorias["simbolos"] = string.punctuation

    if sem_ambiguos:
        categorias = {
            nome: "".join(c for c in chars if c not in AMBIGUOS)
            for nome, chars in categorias.items()
        }

    return categorias


def gerar_senha(tamanho, categorias):
    """
    Gera uma senha aleatória garantindo pelo menos um caractere de cada
    categoria selecionada, usando o módulo 'secrets' (seguro para senhas).
    """
    if not categorias:
        raise ValueError("Selecione pelo menos um tipo de caractere.")

    if tamanho < len(categorias):
        raise ValueError(
            f"O tamanho ({tamanho}) é menor que o número de categorias "
            f"selecionadas ({len(categorias)}). Aumente o tamanho da senha."
        )

    # Garante ao menos 1 caractere de cada categoria escolhida
    senha_chars = [secrets.choice(chars) for chars in categorias.values()]

    # Preenche o restante com caracteres de todas as categorias combinadas
    conjunto_completo = "".join(categorias.values())
    senha_chars += [
        secrets.choice(conjunto_completo)
        for _ in range(tamanho - len(senha_chars))
    ]

    # Embaralha para que os caracteres "garantidos" não fiquem sempre no início
    for i in range(len(senha_chars) - 1, 0, -1):
        j = secrets.randbelow(i + 1)
        senha_chars[i], senha_chars[j] = senha_chars[j], senha_chars[i]

    return "".join(senha_chars)


def gerar_passphrase(numero_palavras=4, incluir_numero=True, separador="-"):
    """Gera uma senha estilo 'passphrase' (ex: cavalo-nuvem-jardim-42)."""
    palavras_escolhidas = [secrets.choice(PALAVRAS) for _ in range(numero_palavras)]
    if incluir_numero:
        palavras_escolhidas.append(str(secrets.randbelow(90) + 10))  # 10-99
    return separador.join(palavras_escolhidas)


def calcular_entropia(tamanho, categorias):
    """Calcula a entropia aproximada da senha em bits: log2(tamanho_alfabeto^tamanho)."""
    tamanho_alfabeto = len("".join(categorias.values()))
    if tamanho_alfabeto == 0:
        return 0
    return tamanho * math.log2(tamanho_alfabeto)


def calcular_entropia_passphrase(numero_palavras, incluiu_numero):
    """Calcula a entropia aproximada de uma passphrase em bits."""
    entropia = numero_palavras * math.log2(len(PALAVRAS))
    if incluiu_numero:
        entropia += math.log2(90)  # 10 a 99
    return entropia


def classificar_forca(bits):
    """Classifica a força da senha com base na entropia em bits."""
    if bits < 40:
        return "Fraca"
    if bits < 60:
        return "Razoável"
    if bits < 80:
        return "Forte"
    return "Muito forte"


def copiar_para_area_de_transferencia(texto):
    """Tenta copiar o texto para a área de transferência. Retorna True se conseguir."""
    if not CLIPBOARD_DISPONIVEL:
        return False
    try:
        pyperclip.copy(texto)
        return True
    except Exception:
        return False


def salvar_em_arquivo(senhas, caminho="senhas_geradas.txt"):
    """Anexa as senhas geradas a um arquivo de texto, com data e hora."""
    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(caminho, "a", encoding="utf-8") as arquivo:
        arquivo.write(f"\n--- Geradas em {agora} ---\n")
        for senha in senhas:
            arquivo.write(senha + "\n")
    return caminho


# --------------------------------------------------------------------------
# Modo interativo (perguntas no terminal)
# --------------------------------------------------------------------------

def perguntar_sim_ou_nao(pergunta, padrao_sim=False):
    sufixo = "(S/n)" if padrao_sim else "(s/n)"
    while True:
        resposta = input(f"{pergunta} {sufixo}: ").strip().lower()
        if resposta == "":
            return padrao_sim
        if resposta in ("s", "sim"):
            return True
        if resposta in ("n", "nao", "não"):
            return False
        print("Resposta inválida. Digite 's' para sim ou 'n' para não.")


def perguntar_inteiro(pergunta, minimo=1, padrao=None):
    while True:
        texto = f"{pergunta}"
        if padrao is not None:
            texto += f" [Enter = {padrao}]"
        valor = input(texto + ": ").strip()
        if valor == "" and padrao is not None:
            return padrao
        if valor.isdigit() and int(valor) >= minimo:
            return int(valor)
        print(f"Digite um número inteiro maior ou igual a {minimo}.")


def modo_interativo():
    print("=== Gerador de Senhas Seguras ===\n")

    usar_passphrase = perguntar_sim_ou_nao(
        "Deseja gerar uma passphrase (ex: cavalo-nuvem-jardim-42) em vez de uma senha aleatória?"
    )

    quantidade = perguntar_inteiro("Quantas senhas você quer gerar?", minimo=1, padrao=1)

    senhas_geradas = []

    if usar_passphrase:
        numero_palavras = perguntar_inteiro("Quantas palavras na passphrase?", minimo=2, padrao=4)
        incluir_numero = perguntar_sim_ou_nao("Incluir um número no final?", padrao_sim=True)

        for _ in range(quantidade):
            senhas_geradas.append(gerar_passphrase(numero_palavras, incluir_numero))

        bits = calcular_entropia_passphrase(numero_palavras, incluir_numero)

    else:
        tamanho = perguntar_inteiro("Qual o tamanho da senha?", minimo=1, padrao=16)
        if tamanho < 12:
            print("Aviso: senhas com menos de 12 caracteres são mais fáceis de quebrar.")

        print("\nEscolha os tipos de caractere que deseja incluir:")
        usar_maiusculas = perguntar_sim_ou_nao("Incluir letras maiúsculas?", padrao_sim=True)
        usar_minusculas = perguntar_sim_ou_nao("Incluir letras minúsculas?", padrao_sim=True)
        usar_numeros = perguntar_sim_ou_nao("Incluir números?", padrao_sim=True)
        usar_simbolos = perguntar_sim_ou_nao("Incluir símbolos especiais?", padrao_sim=True)
        sem_ambiguos = perguntar_sim_ou_nao(
            "Remover caracteres ambíguos (l, 1, I, O, 0)?", padrao_sim=False
        )

        categorias = montar_conjunto_caracteres(
            usar_maiusculas, usar_minusculas, usar_numeros, usar_simbolos, sem_ambiguos
        )

        if not categorias:
            print("\nErro: selecione pelo menos um tipo de caractere para gerar a senha.")
            return

        try:
            for _ in range(quantidade):
                senhas_geradas.append(gerar_senha(tamanho, categorias))
        except ValueError as erro:
            print(f"\nErro: {erro}")
            return

        bits = calcular_entropia(tamanho, categorias)

    print("\nSenhas geradas:")
    for senha in senhas_geradas:
        print(f"  {senha}")

    print(f"\nForça estimada: {classificar_forca(bits)} (~{bits:.1f} bits de entropia)")

    if copiar_para_area_de_transferencia(senhas_geradas[-1]):
        print("A última senha foi copiada para a área de transferência!")
    else:
        print(
            "Não foi possível copiar automaticamente "
            "(instale 'pyperclip' com 'pip install pyperclip')."
        )

    if perguntar_sim_ou_nao("Deseja salvar as senhas em um arquivo .txt?", padrao_sim=False):
        caminho = salvar_em_arquivo(senhas_geradas)
        print(f"Senhas salvas em: {caminho}")


# --------------------------------------------------------------------------
# Modo linha de comando (argparse)
# --------------------------------------------------------------------------

def construir_parser():
    parser = argparse.ArgumentParser(
        description="Gerador de Senhas Seguras — modo linha de comando."
    )
    parser.add_argument("--tamanho", type=int, default=16, help="Tamanho da senha (padrão: 16)")
    parser.add_argument("--quantidade", type=int, default=1, help="Quantas senhas gerar (padrão: 1)")
    parser.add_argument("--sem-maiusculas", action="store_true", help="Não incluir letras maiúsculas")
    parser.add_argument("--sem-minusculas", action="store_true", help="Não incluir letras minúsculas")
    parser.add_argument("--sem-numeros", action="store_true", help="Não incluir números")
    parser.add_argument("--sem-simbolos", action="store_true", help="Não incluir símbolos")
    parser.add_argument("--sem-ambiguos", action="store_true", help="Remover caracteres ambíguos (l,1,I,O,0)")
    parser.add_argument("--passphrase", action="store_true", help="Gerar passphrase em vez de senha aleatória")
    parser.add_argument("--palavras", type=int, default=4, help="Número de palavras na passphrase (padrão: 4)")
    parser.add_argument("--sem-numero-passphrase", action="store_true", help="Não incluir número na passphrase")
    parser.add_argument("--salvar", action="store_true", help="Salvar as senhas geradas em senhas_geradas.txt")
    parser.add_argument("--sem-copiar", action="store_true", help="Não copiar para a área de transferência")
    return parser


def modo_linha_de_comando(args):
    senhas_geradas = []

    if args.passphrase:
        incluir_numero = not args.sem_numero_passphrase
        for _ in range(args.quantidade):
            senhas_geradas.append(gerar_passphrase(args.palavras, incluir_numero))
        bits = calcular_entropia_passphrase(args.palavras, incluir_numero)
    else:
        categorias = montar_conjunto_caracteres(
            usar_maiusculas=not args.sem_maiusculas,
            usar_minusculas=not args.sem_minusculas,
            usar_numeros=not args.sem_numeros,
            usar_simbolos=not args.sem_simbolos,
            sem_ambiguos=args.sem_ambiguos,
        )
        if not categorias:
            print("Erro: todos os tipos de caractere foram desativados.")
            return
        try:
            for _ in range(args.quantidade):
                senhas_geradas.append(gerar_senha(args.tamanho, categorias))
        except ValueError as erro:
            print(f"Erro: {erro}")
            return
        bits = calcular_entropia(args.tamanho, categorias)

    for senha in senhas_geradas:
        print(senha)
    print(f"\nForça estimada: {classificar_forca(bits)} (~{bits:.1f} bits de entropia)")

    if not args.sem_copiar:
        if copiar_para_area_de_transferencia(senhas_geradas[-1]):
            print("Última senha copiada para a área de transferência.")

    if args.salvar:
        caminho = salvar_em_arquivo(senhas_geradas)
        print(f"Senhas salvas em: {caminho}")


def main():
    import sys

    try:
        if len(sys.argv) > 1:
            parser = construir_parser()
            args = parser.parse_args()
            modo_linha_de_comando(args)
        else:
            modo_interativo()
    except KeyboardInterrupt:
        print("\n\nOperação cancelada pelo usuário. Até mais!")


if __name__ == "__main__":
    main()
