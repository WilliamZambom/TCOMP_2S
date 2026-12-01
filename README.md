## Trabalho 2B - Teoria Da Computação 

**Disciplina:** Teoria da Computação
**Turma:** CC5M
**Professor:** Saulo
**Trabalho:** 2º bimestre

**Grupo:**
- Bernardo Effgen
- Felipe Sarandy
- Letícia Lessa
- William Zambom

---

## Organização dos arquivos

A pasta principal se chama `norma` e dentro dela ficou assim:

```
norma/
    norma.py
    gerar_macros.py
    macros/
        soma.txt
        multiplicacao.txt
        fatorial.txt
        menor.txt
        teste_mod.txt
        teste_primo.txt
    Prints/
        soma.jpeg
        multiplicacao.jpeg
        fatorial.jpeg
        testeprimo.jpeg
```

## O que cada coisa faz

### norma.py
Esse é o arquivo principal, a máquina Norma em si. Ele tem os 8 registradores (A, B, C, D, E, F, G e H) e as três únicas operações que o trabalho pede: `ADD` (soma 1), `SUB` (tira 1) e `ZER` (testa se o registrador é zero).

Ele lê um programa de um arquivo de texto, pede ou recebe os valores iniciais dos registradores e executa o programa instrução por instrução, mostrando na tela o valor dos registradores a cada passo, do jeito que o professor mostrou no enunciado. Quando o programa desvia para uma linha que não existe, ele para.

É esse arquivo que a gente roda, por exemplo:

```
python norma.py macros/soma.txt --regs A=2 B=3
```

### gerar_macros.py
Esse arquivo serve só pra criar os arquivos da pasta `macros`. Em vez de escrever à mão cada linha numerada (o que dá erro fácil), os programas estão escritos nele de um jeito mais fácil de entender e ele transforma tudo no formato numerado que a máquina lê. Se alguém quiser mudar uma macro, é só mexer nele e rodar de novo:

```
python gerar_macros.py
```

Ele recria a pasta `macros` inteira. Pra rodar o trabalho não é obrigatório ter ele, mas é bom deixar na entrega pra mostrar como os programas foram feitos.

### Pasta macros
Aqui ficam os programas monolíticos que o professor pediu, um em cada arquivo `.txt`. Cada linha segue o formato do enunciado, por exemplo `3: ZER A 4 1` (linha 3, testa o A, se for zero vai pra linha 4, senão vai pra linha 1).

| Arquivo | O que faz |
|---|---|
| `soma.txt` | Faz A + B usando o C. O resultado fica no C e o A e o B terminam zerados. |
| `multiplicacao.txt` | Faz A * B usando C e D. O produto fica no A, o B volta ao valor que tinha e C e D terminam zerados. |
| `fatorial.txt` | Calcula o fatorial do número que está no A. Usa B, C e D como auxiliares e o resultado fica no E. O A continua com o valor original. |
| `menor.txt` | Testa se A é menor que B, usando C, D e E. O A e o B não são alterados. |
| `teste_mod.txt` | Testa se o resto da divisão de A por B é zero (ou seja, se B divide A), usando C, D, E e mais F, G e H no lugar de C', D' e E'. Se B for zero o resultado é falso. |
| `teste_primo.txt` | Testa se o número que está no A é primo. Usa o B como divisor e o C até o H como auxiliares, e por dentro faz o mesmo teste de resto que o `teste_mod`. |

Nos três testes (`menor`, `teste_mod` e `teste_primo`) o resultado não fica em registrador. Combinamos que desviar para a linha **999** significa **VERDADEIRO** e desviar para a **998** significa **FALSO**. Como essas linhas não existem o programa para, e o `norma.py` escreve no final qual das duas foi.

### Pasta Prints
São os prints das execuções que rodamos no VS Code, pra anexar no trabalho como prova de que funcionou. Tem um de soma, um de multiplicação, um de fatorial e um de teste de primo. Não influenciam em nada no programa, são só pra entrega.

## Como usar

1. Abrir o terminal do VS Code dentro da pasta `norma`.
2. Rodar o `norma.py` passando o programa da pasta `macros` e os valores dos registradores:

```
python norma.py macros/soma.txt --regs A=2 B=3
python norma.py macros/multiplicacao.txt --regs A=3 B=4
python norma.py macros/fatorial.txt --regs A=5
python norma.py macros/menor.txt --regs A=2 B=5
python norma.py macros/teste_mod.txt --regs A=12 B=4
python norma.py macros/teste_primo.txt --regs A=7
```

3. Se quiser ver só o começo e o resultado final, e não todos os passos, colocar `--resumo` no final do comando.
4. Se quiser guardar a execução num arquivo, colocar `--saida nome.txt` no final.
5. Se rodar o `norma.py` sem dizer os valores (sem o `--regs`), ele pergunta o valor de cada registrador na hora.

## Resultado esperado de cada um

| Teste | Entrada | Resultado |
|---|---|---|
| soma | A=2, B=3 | C = 5 |
| multiplicação | A=3, B=4 | A = 12 |
| fatorial | A=5 | E = 120 |
| menor | A=2, B=5 | VERDADEIRO |
| teste_mod | A=12, B=4 | VERDADEIRO |
| teste_primo | A=7 | VERDADEIRO |
