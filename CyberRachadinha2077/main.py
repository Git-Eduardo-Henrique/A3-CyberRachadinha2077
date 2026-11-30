"""Ponto de entrada do CyberRachadinha 2077.

Uso:  python main.py      (no Windows também: py main.py  ou  ABRIR-JOGO.cmd)
"""
import sys

if sys.version_info < (3, 9):
    sys.exit("CyberRachadinha 2077 precisa de Python 3.9 ou superior (recomendado: 3.11+).")

try:
    import tkinter as tk
except ImportError:  # Python sem suporte a Tcl/Tk
    sys.exit(
        "Não foi possível importar o Tkinter.\n"
        "Reinstale o Python marcando a opção 'tcl/tk and IDLE' (Windows/macOS) ou instale\n"
        "o pacote python3-tk (Linux: sudo apt install python3-tk).\n"
        "Teste com:  python -m tkinter"
    )

from src.interface import GameApp


def main():
    raiz = tk.Tk()
    GameApp(raiz)
    raiz.mainloop()


if __name__ == "__main__":
    main()
