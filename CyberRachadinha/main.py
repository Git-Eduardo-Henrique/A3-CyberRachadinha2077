"""Inicializador do CyberRachadinha."""

import tkinter as tk

from src.interface import GameApp


def main():
    janela = tk.Tk()
    GameApp(janela)
    janela.mainloop()


if __name__ == "__main__":
    main()
