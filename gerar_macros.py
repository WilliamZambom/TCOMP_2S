#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera os arquivos .txt das macros (programas monolíticos da Máquina Norma).
Os programas são escritos com rótulos simbólicos e depois numerados.
    python gerar_macros.py        -> cria a pasta macros/ com os .txt

Saídas dos testes:  'V' = rótulo 999 (verdadeiro),  'F' = rótulo 998 (falso),
                    'FIM' = rótulo 0 (fim do programa).
"""
import os

ESPECIAIS = {"V": 999, "F": 998, "FIM": 0}


class Prog:
    def __init__(self):
        self.ins, self.rot, self.n = [], {}, 0

    def novo(self):
        self.n += 1
        return f"_r{self.n}"

    def L(self, nome):                 # o próximo comando recebe este rótulo
        self.rot[nome] = len(self.ins) + 1

    def ADD(self, r, vai=None): self.ins.append(("ADD", r, [vai]))
    def SUB(self, r, vai=None): self.ins.append(("SUB", r, [vai]))
    def ZER(self, r, se_zero, se_nao=None): self.ins.append(("ZER", r, [se_zero, se_nao]))

    def _dest(self, alvo, i):
        if alvo is None:
            return i + 2               # próxima instrução
        if alvo in ESPECIAIS:
            return ESPECIAIS[alvo]
        return self.rot[alvo]

    def texto(self):
        linhas = []
        for i, (op, r, alvos) in enumerate(self.ins):
            ds = " ".join(str(self._dest(a, i)) for a in alvos)
            linhas.append(f"{i + 1}: {op} {r} {ds}")
        return "\n".join(linhas) + "\n"


# ---------- blocos reutilizáveis ----------
def zerar(p, r):
    a, b = p.novo(), p.novo()
    p.L(a); p.ZER(r, b); p.SUB(r, a); p.L(b)


def mover(p, src, dsts, saida=None):
    """enquanto src<>0: (cada dst += 1; src -= 1)"""
    a = p.novo()
    b = saida or p.novo()
    p.L(a); p.ZER(src, b)
    for d in dsts:
        p.ADD(d)
    p.SUB(src, a)
    if saida is None:
        p.L(b)


def copiar(p, dst, src, tmp):
    """dst := src usando tmp (src é preservado, tmp termina zerado)"""
    zerar(p, dst); zerar(p, tmp)
    mover(p, src, [dst, tmp])
    mover(p, tmp, [src])


def mod_inline(p, A, B, C, D, E, F, G, H, se_verd, se_falso):
    """teste_mod(A,B) usando C,D,E,C',D',E' (=F,G,H). Preserva A e B."""
    p.ZER(B, se_falso)                  # B = 0 -> falso
    p.ZER(A, se_verd)                   # A = 0 -> verdadeiro
    zerar(p, D)
    copiar(p, C, A, E)                  # C := A
    laco, cmp_, chk, menor, nao = (p.novo() for _ in range(5))
    p.L(laco)
    copiar(p, F, C, H)                  # C' := C
    copiar(p, G, B, H)                  # D' := B       (teste C < B)
    p.L(cmp_)
    p.ZER(F, chk)
    p.ZER(G, nao)                       # C > B
    p.SUB(F); p.SUB(G, cmp_)
    p.L(chk)
    p.ZER(G, nao)                       # C = B
    p.L(menor)                          # C < B : acabou, C = resto
    p.ZER(C, se_verd, se_falso)
    p.L(nao)                            # C := C - B  (usando D)
    mover_sub(p, C, B, D, laco)


def mover_sub(p, X, Y, T, depois):
    """X := X - Y usando T (Y preservado), depois desvia para 'depois'"""
    a, b = p.novo(), p.novo()
    p.L(a); p.ZER(Y, b); p.SUB(X); p.ADD(T); p.SUB(Y, a)
    p.L(b)
    mover(p, T, [Y], saida=depois)


# ---------- macros pedidas no trabalho ----------
def soma():
    """A := A + B usando C. C guarda a soma; A e B terminam zerados."""
    p = Prog()
    zerar(p, "C")
    mover(p, "A", ["C"])
    mover(p, "B", ["C"], saida="FIM")
    return p


def multiplicacao():
    """A := A * B usando C, D. A guarda o produto, B é restaurado, C e D ficam zerados."""
    p = Prog()
    zerar(p, "C"); zerar(p, "D")
    mover(p, "A", ["C"])                # C := A ; A := 0
    o = p.novo()
    p.L(o); p.ZER("C", "FIM")
    mover(p, "B", ["A", "D"])           # A := A + B (D guarda cópia de B)
    mover(p, "D", ["B"])                # restaura B
    p.SUB("C", o)
    return p


def fatorial():
    """E := A! usando B, C, D. A é preservado."""
    p = Prog()
    copiar(p, "B", "A", "D")            # B := A  (contador)
    zerar(p, "E"); p.ADD("E")           # E := 1
    zerar(p, "C")
    o, c, fm = p.novo(), p.novo(), p.novo()
    p.L(o); p.ZER("B", "FIM")
    mover(p, "E", ["C"])                # C := E ; E := 0
    p.L(c); p.ZER("C", fm)
    mover(p, "B", ["E", "D"])           # E := E + B
    mover(p, "D", ["B"])
    p.SUB("C", c)
    p.L(fm); p.SUB("B", o)              # próximo fator
    return p


def menor():
    """Teste A < B usando C, D, E.  999 = verdadeiro, 998 = falso. A e B preservados."""
    p = Prog()
    copiar(p, "C", "A", "E")
    copiar(p, "D", "B", "E")
    laco, apos = p.novo(), p.novo()
    p.L(laco)
    p.ZER("C", apos)
    p.ZER("D", "F")                     # C>0 e D=0 -> A > B
    p.SUB("C"); p.SUB("D", laco)
    p.L(apos)
    p.ZER("D", "F", "V")                # D=0 -> A = B (falso); senão A < B
    return p


def teste_mod():
    """Teste_mod(A,B) usando C,D,E,F,G,H (C',D',E' = F,G,H). 999 = B divide A."""
    p = Prog()
    mod_inline(p, "A", "B", "C", "D", "E", "F", "G", "H", "V", "F")
    return p


def teste_primo():
    """teste_primo(A) usando B (divisor), C..H. 999 = primo, 998 = não primo."""
    p = Prog()
    p.ZER("A", "F")                     # 0 não é primo
    zerar(p, "B"); zerar(p, "C")
    copiar(p, "B", "A", "C")            # B := A
    p.SUB("B")                          # B := A - 1
    p.ZER("B", "F")                     # A = 1 não é primo
    laco, achou, dec = p.novo(), p.novo(), p.novo()
    p.L(laco)
    mod_inline(p, "A", "B", "C", "D", "E", "F", "G", "H", achou, dec)
    p.L(dec); p.SUB("B", laco)          # B := B - 1 e tenta de novo
    p.L(achou); p.SUB("B")              # maior divisor próprio - 1
    p.ZER("B", "V", "F")                # =0 -> o maior divisor próprio é 1 -> primo
    return p


MACROS = {
    "soma.txt": soma,
    "multiplicacao.txt": multiplicacao,
    "fatorial.txt": fatorial,
    "menor.txt": menor,
    "teste_mod.txt": teste_mod,
    "teste_primo.txt": teste_primo,
}

if __name__ == "__main__":
    os.makedirs("macros", exist_ok=True)
    for nome, f in MACROS.items():
        with open(os.path.join("macros", nome), "w", encoding="utf-8") as arq:
            arq.write(f"# {f.__doc__}\n" + f().texto())
        print("gerado macros/" + nome)
