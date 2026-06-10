"""
Simulador de Pilha Shift-Reduce
================================
Exibe passo a passo as ações Shift e Reduce do algoritmo de parsing LR
para expressões aritméticas simples.

Uso:
    python main.py "id + num * id"
    python main.py --tokens-file tests/inputs.txt
    python main.py --grammar          # exibe a gramática embutida
"""

import argparse
import sys

from lexer import LexError, tokenize
from shift_reduce import ParseError, ShiftReduceParser
from grammar import PRODUCTIONS


def run_input(source: str, label: str | None = None) -> bool:
    """
    Tokeniza *source*, executa o parser e imprime o trace.
    Retorna True se a análise foi aceita, False se houve erro.
    """
    if label:
        print(f"\n{'═' * 60}")
        print(f"  Entrada: {label}")
        print(f"{'═' * 60}")
    else:
        print(f"\n{'═' * 60}")
        print(f"  Entrada: {source}")
        print(f"{'═' * 60}")

    try:
        tokens = tokenize(source)
    except LexError as exc:
        print(f"[ERRO LÉXICO] {exc}")
        return False

    print(f"  Tokens : {' '.join(tokens)}\n")

    sr_parser = ShiftReduceParser(tokens)
    try:
        sr_parser.parse()
        sr_parser.print_trace()
        print("\n  Resultado: ACEITO\n")
        return True, sr_parser
    except ParseError as exc:
        print(f"[ERRO DE SINTAXE]\n{exc}")
        print("\n  Resultado: REJEITADO\n")
        return False, sr_parser


def print_grammar() -> None:
    print("\nGramática embutida:")
    for i, (l, r) in enumerate(PRODUCTIONS):
        print(f"  {i}: {l} -> {' '.join(r)}")
    print()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Simulador de pilha Shift-Reduce para expressões aritméticas.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Tokens válidos: id  num  +  *  (  )

Exemplos:
  python main.py "id + num"
  python main.py "id + num * id"
  python main.py "( id + num ) * id"
  python main.py --tokens-file tests/inputs.txt
""",
    )
    parser.add_argument(
        "expression",
        nargs="?",
        help="String de tokens separados por espaço (ex: 'id + num * id').",
    )
    parser.add_argument(
        "--tokens-file", "-f",
        metavar="ARQUIVO",
        help="Arquivo com uma expressão por linha; linhas com '#' são comentários.",
    )
    parser.add_argument(
        "--grammar", "-g",
        action="store_true",
        help="Exibe a gramática embutida e sai.",
    )
    parser.add_argument(
        "--export-csv",
        metavar="ARQUIVO.csv",
        help="Exporta o trace da última expressão para um arquivo CSV.",
    )

    args = parser.parse_args()

    if args.grammar:
        print_grammar()
        return

    if not args.expression and not args.tokens_file:
        parser.print_help()
        sys.exit(1)

    if args.tokens_file:
        try:
            with open(args.tokens_file, encoding="utf-8") as fh:
                lines = [
                    ln.strip()
                    for ln in fh
                    if ln.strip() and not ln.strip().startswith("#")
                ]
        except FileNotFoundError:
            print(f"Arquivo não encontrado: {args.tokens_file}", file=sys.stderr)
            sys.exit(1)

        all_ok = True
        for expr in lines:
            ok, _ = run_input(expr)
            all_ok = all_ok and ok
        sys.exit(0 if all_ok else 1)

    ok, sr_parser = run_input(args.expression)

    if args.export_csv and sr_parser.steps:
        sr_parser.export_csv(args.export_csv)
        print(f"  Trace exportado para: {args.export_csv}")


if __name__ == "__main__":
    main()
