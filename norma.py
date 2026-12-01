#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Máquina Norma - Teoria da Computação (Trabalho 2º bimestre)

Registradores: A, B, C, D, E, F, G, H (números naturais).
Instruções (únicas operações da máquina):
    ADD r        incrementa r em uma unidade
    SUB r        decrementa r em uma unidade (se r já é 0, continua 0)
    ZER r        testa se r vale zero

Formato do arquivo de programa (uma instrução por linha):
    1: ADD C 2          -> rótulo 1: faz C := C+1 e vai para o rótulo 2
    2: SUB A 1          -> rótulo 2: faz A := A-1 e vai para o rótulo 1
    3: ZER A 4 1        -> rótulo 3: se A=0 vai para 4, senão vai para 1
Desvio para um rótulo que não existe encerra o programa.
Linhas em branco e comentários (após '#' ou ';') são ignorados.

Convenção usada nas macros de TESTE (arquivos .txt):
    desvio para o rótulo 999 = VERDADEIRO  (encerra)
    desvio para o rótulo 998 = FALSO       (encerra)

Uso:
    python norma.py programa.txt                      (pergunta os valores)
    python norma.py programa.txt --regs A=2 B=3       (já inicializa)
    python norma.py programa.txt --regs A=2 B=3 --saida trace.txt
"""
import argparse
import re
import sys

REGISTRADORES = "ABCDEFGH"
ROTULO_VERDADEIRO = 999
ROTULO_FALSO = 998

_LINHA = re.compile(
    r"^\s*(\d+)\s*:\s*(ADD|SUB|ZER)\s*([A-H])\s*([\d\s]*?)\s*$", re.IGNORECASE
)


class ErroPrograma(Exception):
    pass


class MaquinaNorma:
    def __init__(self):
        self.reg = {r: 0 for r in REGISTRADORES}

    # --- as três únicas operações da máquina -----------------------------
    def add(self, r):
        self.reg[r] += 1

    def sub(self, r):
        if self.reg[r] > 0:
            self.reg[r] -= 1

    def zer(self, r):
        return self.reg[r] == 0

    # ---------------------------------------------------------------------
    def inicializar(self, valores):
        self.reg = {r: 0 for r in REGISTRADORES}
        for r, v in valores.items():
            if r not in self.reg:
                raise ErroPrograma(f"Registrador inválido: {r}")
            if v < 0:
                raise ErroPrograma("Os registradores só guardam números naturais")
            self.reg[r] = v

    def estado(self):
        return "(" + ",".join(str(self.reg[r]) for r in REGISTRADORES) + ")"


def ler_programa(caminho):
    """Lê o arquivo e devolve {rotulo: (op, registrador, destino1, destino2)}."""
    programa = {}
    with open(caminho, encoding="utf-8") as f:
        for n, linha in enumerate(f, 1):
            linha = re.split(r"[#;]", linha, maxsplit=1)[0].strip()
            if not linha:
                continue
            m = _LINHA.match(linha)
            if not m:
                raise ErroPrograma(f"Linha {n} inválida: {linha!r}")
            rotulo, op, r, resto = int(m.group(1)), m.group(2).upper(), m.group(3).upper(), m.group(4)
            nums = resto.split()
            if op in ("ADD", "SUB"):
                # aceita também a forma compacta "1: ADDC2"
                if len(nums) != 1:
                    raise ErroPrograma(f"Linha {n}: {op} precisa de 1 desvio")
                destinos = (int(nums[0]), None)
            else:
                if len(nums) == 1 and len(nums[0]) == 2:      # "3: ZERA41" -> 4 e 1
                    nums = [nums[0][0], nums[0][1]]
                if len(nums) != 2:
                    raise ErroPrograma(f"Linha {n}: ZER precisa de 2 desvios (separe por espaço)")
                destinos = (int(nums[0]), int(nums[1]))
            if rotulo in programa:
                raise ErroPrograma(f"Rótulo {rotulo} repetido (linha {n})")
            programa[rotulo] = (op, r, destinos[0], destinos[1])
    if not programa:
        raise ErroPrograma("Programa vazio")
    return programa


def descricao(rotulo, instr):
    op, r, d1, d2 = instr
    if op == "ZER":
        return f"{rotulo}) SE ZER ({r}) ENTAO VA_PARA {d1} SENAO VA_PARA {d2}"
    return f"{rotulo}) FACA {op} ({r}) VA_PARA {d1}"


def executar(programa, valores, max_passos=1_000_000, imprimir=print, mostrar_passos=True):
    """Executa o programa e devolve (maquina, numero_de_passos, motivo_do_fim)."""
    m = MaquinaNorma()
    m.inicializar(valores)
    imprimir(f"{m.estado()} , M) Entrada de Dados")
    atual = 1 if 1 in programa else min(programa)
    passos = 0
    while atual in programa:
        if passos >= max_passos:
            motivo = f"limite de {max_passos} passos atingido (possível laço infinito)"
            imprimir(f"{m.estado()} , FIM) {motivo}")
            return m, passos, motivo
        instr = programa[atual]
        if mostrar_passos:
            imprimir(f"{m.estado()} , {descricao(atual, instr)}")
        op, r, d1, d2 = instr
        if op == "ADD":
            m.add(r)
            atual = d1
        elif op == "SUB":
            m.sub(r)
            atual = d1
        else:
            atual = d1 if m.zer(r) else d2
        passos += 1
    motivo = f"desvio para o rótulo inexistente {atual}"
    if atual == ROTULO_VERDADEIRO:
        motivo += "  ==> resultado do teste: VERDADEIRO"
    elif atual == ROTULO_FALSO:
        motivo += "  ==> resultado do teste: FALSO"
    imprimir(f"{m.estado()} , FIM) {motivo}")
    imprimir(f"Registradores finais: " + ", ".join(f"{r}={m.reg[r]}" for r in REGISTRADORES))
    imprimir(f"Instruções executadas: {passos}")
    return m, passos, motivo


def _ler_valores_interativo():
    valores = {}
    print("Informe o valor inicial de cada registrador (Enter = 0):")
    for r in REGISTRADORES:
        while True:
            s = input(f"  {r} = ").strip()
            if s == "":
                break
            if s.isdigit():
                valores[r] = int(s)
                break
            print("  digite um número natural")
    return valores


def _ler_valores_args(lista):
    valores = {}
    for item in lista:
        for par in item.replace(",", " ").split():
            nome, _, v = par.partition("=")
            if not v.isdigit():
                raise ErroPrograma(f"Valor inválido em {par!r}; use, por exemplo, A=2")
            valores[nome.upper()] = int(v)
    return valores


def main():
    ap = argparse.ArgumentParser(description="Simulador da Máquina Norma (8 registradores)")
    ap.add_argument("programa", nargs="?", help="arquivo com o programa monolítico")
    ap.add_argument("--regs", nargs="*", help="valores iniciais, ex.: --regs A=2 B=3")
    ap.add_argument("--saida", help="grava também a execução neste arquivo")
    ap.add_argument("--max-passos", type=int, default=1_000_000)
    ap.add_argument("--resumo", action="store_true", help="não mostra cada instrução, só o início e o fim")
    args = ap.parse_args()

    caminho = args.programa or input("Arquivo do programa: ").strip()
    try:
        programa = ler_programa(caminho)
        valores = _ler_valores_args(args.regs) if args.regs is not None else _ler_valores_interativo()
    except (ErroPrograma, OSError) as e:
        sys.exit(f"Erro: {e}")

    saida = open(args.saida, "w", encoding="utf-8") if args.saida else None

    def imprimir(txt):
        print(txt)
        if saida:
            saida.write(txt + "\n")

    try:
        executar(programa, valores, args.max_passos, imprimir, not args.resumo)
    except ErroPrograma as e:
        sys.exit(f"Erro: {e}")
    finally:
        if saida:
            saida.close()


if __name__ == "__main__":
    main()
