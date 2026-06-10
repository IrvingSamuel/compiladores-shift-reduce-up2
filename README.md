# Simulador de Pilha Shift-Reduce

Projeto prático de Compiladores (UP2) — implementação de um simulador passo a passo do algoritmo de parsing **Shift-Reduce (LR)** para expressões aritméticas.

## Integrantes do grupo

- George Luis
- Irving Samuel
- João Gabryel

## Requisitos

- **Python 3.10** ou superior (sem dependências externas)
- `pytest` (opcional, apenas para os testes automatizados)

Verifique a versão instalada:

```bash
python --version
```

## Como executar

### Analisar uma expressão diretamente

```bash
python main.py "id + num"
python main.py "id + num * id"
python main.py "( id + num ) * id"
```

### Analisar um arquivo com várias entradas

```bash
python main.py --tokens-file tests/inputs.txt
```

### Exibir a gramática embutida

```bash
python main.py --grammar
```

### Testar entradas com erro

```bash
python main.py "id +"
python main.py "id @ num"
```

## Formato de entrada

Os tokens são separados por **espaço**. Tokens aceitos:

| Token | Significado |
|-------|-------------|
| `id`  | Identificador (variável) |
| `num` | Literal numérico |
| `+`   | Adição |
| `*`   | Multiplicação |
| `(`   | Abre parêntese |
| `)`   | Fecha parêntese |

O marcador de fim `$` é inserido automaticamente — não deve constar na entrada.

## Exemplo de saída

```
════════════════════════════════════════════════════════════
  Entrada: id + num
════════════════════════════════════════════════════════════
  Tokens : id + num $

 Passo │ Pilha           │ Entrada    │ Ação
───────┼─────────────────┼────────────┼─────────────────────────────
 1     │ 0               │ id + num $ │ SHIFT  'id'  -> estado 5
 2     │ 0 id 5          │ + num $    │ REDUCE F -> id  (prod 6)
 3     │ 0 F 3           │ + num $    │ REDUCE T -> F  (prod 4)
 4     │ 0 T 2           │ + num $    │ REDUCE E -> T  (prod 2)
 5     │ 0 E 1           │ + num $    │ SHIFT  '+'  -> estado 7
 6     │ 0 E 1 + 7       │ num $      │ SHIFT  'num'  -> estado 6
 7     │ 0 E 1 + 7 num 6 │ $          │ REDUCE F -> num  (prod 7)
 8     │ 0 E 1 + 7 F 3   │ $          │ REDUCE T -> F  (prod 4)
 9     │ 0 E 1 + 7 T 10  │ $          │ REDUCE E -> E + T  (prod 1)
 10    │ 0 E 1           │ $          │ ACEITAR

  Resultado: ACEITO
```

A coluna **Pilha** exibe estados e símbolos alternados (`estado símbolo estado ...`), seguindo a notação padrão de livros de compiladores. A coluna **Ação** indica se o passo foi um Shift (com o estado de destino), um Reduce (com a produção aplicada) ou o aceite final.

## Estrutura do projeto

```
UP2 Trabalho/
├── main.py           # Interface de linha de comando
├── lexer.py          # Tokenização da entrada
├── grammar.py        # Produções e operações sobre a gramática
├── parse_table.py    # Tabelas ACTION e GOTO (SLR, embutidas)
├── shift_reduce.py   # Motor do parser (pilha, shift, reduce, trace)
├── tests/
│   ├── test_parser.py  # 21 casos de teste automatizados
│   └── inputs.txt      # Entradas de exemplo em lote
└── relatorio/
    ├── relatorio.md    # Fonte do relatório técnico
    └── relatorio.pdf   # Relatório em PDF para entrega
```

## Executar testes automatizados (opcional)

```bash
pip install pytest          # se ainda não instalado
pytest tests/test_parser.py -v
```

## Gerar o PDF do relatório

```bash
# Opção A — pandoc (recomendado)
pandoc relatorio/relatorio.md -o relatorio/relatorio.pdf

# Opção B — abrir relatorio/relatorio.md no VS Code e usar
#           "Markdown PDF: Export (pdf)" (extensão yzane.markdown-pdf)

# Opção C — abrir no navegador (via extensão Markdown Preview) e
#           imprimir como PDF pelo menu do navegador
```
