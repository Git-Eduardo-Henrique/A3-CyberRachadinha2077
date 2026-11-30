"""Identidade visual futurista: cores, fontes e estilos ttk.

Concentrar a paleta aqui (como sugere o PDF) facilita trocar a temática
inteira sem mexer na lógica do jogo.
"""
from tkinter import font as tkfont
from tkinter import ttk

COR = {
    "fundo": "#070B1A",
    "painel": "#0E1530",
    "painel2": "#16204A",
    "borda": "#2A3A7A",
    "texto": "#E8F0FF",
    "suave": "#8FA0D0",
    "ciano": "#00F0FF",
    "magenta": "#FF2BD6",
    "amarelo": "#FFE600",
    "verde": "#3DFF8A",
    "vermelho": "#FF4D6D",
    "azul": "#2D6BFF",
    "laranja": "#FF9A1F",
    "preto": "#02030A",
}

_TITULO = ["Orbitron", "Bahnschrift", "Eurostile", "Segoe UI", "DejaVu Sans", "Helvetica"]
_TEXTO = ["Segoe UI", "Helvetica", "DejaVu Sans", "Arial"]
_MONO = ["Consolas", "DejaVu Sans Mono", "Courier New", "Courier"]


def _escolher(disponiveis, preferidas, padrao):
    achadas = {f.lower(): f for f in disponiveis}
    for nome in preferidas:
        if nome.lower() in achadas:
            return achadas[nome.lower()]
    return padrao


def criar_fontes(root):
    """Escolhe as melhores fontes disponíveis no sistema. Devolve dict de tuplas."""
    try:
        disponiveis = tkfont.families(root)
    except Exception:  # pragma: no cover - ambiente sem fontes
        disponiveis = ()
    titulo = _escolher(disponiveis, _TITULO, "Helvetica")
    texto = _escolher(disponiveis, _TEXTO, "Helvetica")
    mono = _escolher(disponiveis, _MONO, "Courier")
    return {
        "titulo_gg": (titulo, 34, "bold"),
        "titulo_g": (titulo, 24, "bold"),
        "titulo": (titulo, 17, "bold"),
        "subtitulo": (titulo, 12, "bold"),
        "normal": (texto, 11),
        "negrito": (texto, 11, "bold"),
        "pequena": (texto, 9),
        "mono": (mono, 11),
        "mono_g": (mono, 15, "bold"),
        "hud_gg": (mono, 40, "bold"),
        "hud_g": (mono, 24, "bold"),
        "hud": (mono, 13, "bold"),
        "hud_p": (mono, 10, "bold"),
    }


def misturar(cor_a, cor_b, t):
    """Interpola duas cores '#RRGGBB' (t = 0 -> a, t = 1 -> b)."""
    t = max(0.0, min(1.0, t))
    a = [int(cor_a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(cor_b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02X%02X%02X" % tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))


def configurar_estilos(root, fontes):
    """Aplica o tema neon a todos os widgets ttk usados no jogo."""
    st = ttk.Style(root)
    try:
        st.theme_use("clam")
    except Exception:  # pragma: no cover
        pass
    c = COR
    root.configure(background=c["fundo"])
    st.configure(".", background=c["fundo"], foreground=c["texto"], font=fontes["normal"],
                 fieldbackground=c["painel2"], bordercolor=c["borda"],
                 lightcolor=c["painel2"], darkcolor=c["painel2"])
    st.configure("TFrame", background=c["fundo"])
    st.configure("Painel.TFrame", background=c["painel"])
    st.configure("Lateral.TFrame", background=c["preto"])
    st.configure("TLabel", background=c["fundo"], foreground=c["texto"])
    st.configure("Painel.TLabel", background=c["painel"], foreground=c["texto"])
    st.configure("Suave.TLabel", background=c["fundo"], foreground=c["suave"])
    st.configure("PainelSuave.TLabel", background=c["painel"], foreground=c["suave"])
    st.configure("Titulo.TLabel", background=c["fundo"], foreground=c["ciano"],
                 font=fontes["titulo_g"])
    st.configure("Sub.TLabel", background=c["fundo"], foreground=c["magenta"],
                 font=fontes["subtitulo"])
    st.configure("PainelTitulo.TLabel", background=c["painel"], foreground=c["ciano"],
                 font=fontes["titulo"])
    st.configure("Ouro.TLabel", background=c["preto"], foreground=c["amarelo"],
                 font=fontes["negrito"])
    st.configure("Lateral.TLabel", background=c["preto"], foreground=c["suave"],
                 font=fontes["pequena"])
    st.configure("Ok.TLabel", background=c["fundo"], foreground=c["verde"],
                 font=fontes["negrito"])
    st.configure("Erro.TLabel", background=c["fundo"], foreground=c["vermelho"],
                 font=fontes["negrito"])
    st.configure("Codigo.TLabel", background=c["preto"], foreground=c["verde"],
                 font=fontes["mono"], padding=10)

    st.configure("TButton", background=c["painel2"], foreground=c["texto"],
                 bordercolor=c["borda"], focuscolor=c["ciano"], focusthickness=1,
                 padding=(12, 7), font=fontes["negrito"], relief="flat")
    st.map("TButton",
           background=[("disabled", c["painel"]), ("pressed", c["azul"]), ("active", c["borda"])],
           foreground=[("disabled", c["suave"])])
    st.configure("Acao.TButton", background=c["magenta"], foreground=c["preto"],
                 padding=(16, 9), font=fontes["subtitulo"])
    st.map("Acao.TButton",
           background=[("disabled", c["borda"]), ("pressed", c["amarelo"]), ("active", c["laranja"])],
           foreground=[("disabled", c["suave"])])
    st.configure("Ciano.TButton", background=c["ciano"], foreground=c["preto"],
                 font=fontes["negrito"])
    st.map("Ciano.TButton",
           background=[("disabled", c["borda"]), ("pressed", c["verde"]), ("active", c["verde"])],
           foreground=[("disabled", c["suave"])])
    st.configure("Nav.TButton", background=c["preto"], foreground=c["texto"], anchor="w",
                 padding=(14, 9), borderwidth=0)
    st.map("Nav.TButton",
           background=[("disabled", c["preto"]), ("active", c["painel2"])],
           foreground=[("disabled", c["borda"]), ("active", c["ciano"])])
    st.configure("NavAtivo.TButton", background=c["painel2"], foreground=c["ciano"],
                 anchor="w", padding=(14, 9), borderwidth=0)
    st.map("NavAtivo.TButton", background=[("active", c["borda"])])
    st.configure("Alt.TButton", background=c["painel2"], foreground=c["texto"], anchor="w",
                 padding=(14, 10))
    st.map("Alt.TButton", background=[("disabled", c["painel"]), ("active", c["borda"])],
           foreground=[("disabled", c["suave"])])

    for nome, cor in (("Ciano", c["ciano"]), ("Magenta", c["magenta"]),
                      ("Amarelo", c["amarelo"]), ("Verde", c["verde"]),
                      ("Laranja", c["laranja"])):
        st.configure(nome + ".Horizontal.TProgressbar", troughcolor=c["painel2"],
                     background=cor, bordercolor=c["borda"], lightcolor=cor, darkcolor=cor)

    st.configure("Treeview", background=c["painel"], fieldbackground=c["painel"],
                 foreground=c["texto"], rowheight=26, borderwidth=0, font=fontes["normal"])
    st.configure("Treeview.Heading", background=c["painel2"], foreground=c["ciano"],
                 relief="flat", font=fontes["negrito"])
    st.map("Treeview", background=[("selected", c["azul"])],
           foreground=[("selected", "#FFFFFF")])
    st.configure("TCombobox", fieldbackground=c["painel2"], background=c["painel2"],
                 foreground=c["texto"], arrowcolor=c["ciano"], selectbackground=c["painel2"],
                 selectforeground=c["texto"])
    st.map("TCombobox", fieldbackground=[("readonly", c["painel2"])],
           foreground=[("readonly", c["texto"])])
    st.configure("TEntry", fieldbackground=c["painel2"], foreground=c["texto"],
                 insertcolor=c["ciano"], padding=5)
    st.configure("TRadiobutton", background=c["fundo"], foreground=c["texto"])
    st.map("TRadiobutton", background=[("active", c["fundo"])],
           foreground=[("active", c["ciano"])])
    st.configure("TCheckbutton", background=c["fundo"], foreground=c["texto"])
    st.map("TCheckbutton", background=[("active", c["fundo"])],
           foreground=[("active", c["ciano"])])
    st.configure("TScrollbar", background=c["painel2"], troughcolor=c["painel"],
                 bordercolor=c["borda"], arrowcolor=c["ciano"])
    st.configure("TSeparator", background=c["borda"])
    # lista suspensa do Combobox (widget Tk puro)
    root.option_add("*TCombobox*Listbox.background", c["painel2"])
    root.option_add("*TCombobox*Listbox.foreground", c["texto"])
    root.option_add("*TCombobox*Listbox.selectBackground", c["azul"])
    root.option_add("*TCombobox*Listbox.font", fontes["normal"])
    return st
