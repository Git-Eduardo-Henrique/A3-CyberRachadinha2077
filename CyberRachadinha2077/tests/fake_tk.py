"""Tkinter SIMULADO para testar a interface sem monitor (ou sem Tcl/Tk instalado).

Ele NÃO desenha janelas de verdade, mas é rígido como o Tk real em vários pontos
que costumam dar erro:
  - opções inválidas em widgets (ex.: `bg` em ttk.Label, `font` em ttk.Button);
  - opções inválidas em itens do Canvas;
  - tamanho de fonte não inteiro;
  - misturar pack() e grid() no mesmo contêiner;
  - métodos que não existem.

Uso:   import fake_tk; fake_tk.instalar()   (antes de importar src.interface)
Os testes usam o tkinter REAL quando disponível (veja test_interface.py).
"""
import sys
import types


class TclError(Exception):
    pass


# --------------------------------------------------------------- opções válidas
_COMUM_TK = {"bg", "background", "bd", "borderwidth", "cursor", "highlightbackground",
             "highlightcolor", "highlightthickness", "relief", "takefocus", "width", "height",
             "padx", "pady", "name", "class_"}
_TEXTO_TK = {"text", "textvariable", "fg", "foreground", "font", "anchor", "justify",
             "wraplength", "image", "compound", "state", "underline", "activebackground",
             "activeforeground", "command"}

OPCOES = {
    "Tk": _COMUM_TK | {"menu"},
    "Frame": _COMUM_TK | {"container"},
    "Toplevel": _COMUM_TK | {"menu"},
    "Canvas": _COMUM_TK | {"closeenough", "confine", "scrollregion", "insertbackground",
                           "xscrollcommand", "yscrollcommand", "selectbackground"},
    "Label": _COMUM_TK | _TEXTO_TK,
    "TtkFrame": {"class_", "cursor", "padding", "relief", "borderwidth", "style", "takefocus",
                 "width", "height"},
    "TtkLabel": {"anchor", "background", "class_", "compound", "cursor", "font", "foreground",
                 "image", "justify", "padding", "relief", "state", "style", "takefocus", "text",
                 "textvariable", "underline", "width", "wraplength", "borderwidth"},
    "TtkButton": {"class_", "command", "compound", "cursor", "default", "image", "padding",
                  "state", "style", "takefocus", "text", "textvariable", "underline", "width"},
    "TtkEntry": {"class_", "cursor", "exportselection", "font", "invalidcommand", "justify",
                 "show", "state", "style", "takefocus", "textvariable", "validate",
                 "validatecommand", "width", "xscrollcommand", "foreground", "background"},
    "TtkCombobox": {"class_", "cursor", "exportselection", "font", "height", "justify",
                    "postcommand", "state", "style", "takefocus", "textvariable", "values",
                    "width", "validate", "validatecommand", "invalidcommand", "foreground",
                    "background", "xscrollcommand"},
    "TtkProgressbar": {"class_", "cursor", "length", "maximum", "mode", "orient", "phase",
                       "style", "takefocus", "value", "variable"},
    "TtkRadiobutton": {"class_", "command", "compound", "cursor", "image", "padding", "state",
                       "style", "takefocus", "text", "textvariable", "underline", "value",
                       "variable", "width"},
    "TtkCheckbutton": {"class_", "command", "compound", "cursor", "image", "padding", "state",
                       "style", "takefocus", "text", "textvariable", "underline", "variable",
                       "onvalue", "offvalue", "width"},
    "TtkTreeview": {"class_", "columns", "cursor", "displaycolumns", "height", "padding",
                    "selectmode", "show", "style", "takefocus", "xscrollcommand",
                    "yscrollcommand"},
    "TtkScrollbar": {"class_", "command", "cursor", "orient", "style", "takefocus"},
    "TtkSeparator": {"class_", "cursor", "orient", "style", "takefocus"},
}

OPCOES_ITEM = {
    "rectangle": {"fill", "outline", "width", "tags", "dash", "stipple", "state"},
    "oval": {"fill", "outline", "width", "tags", "dash", "stipple", "state"},
    "polygon": {"fill", "outline", "width", "tags", "dash", "stipple", "state", "smooth",
                "splinesteps", "joinstyle"},
    "line": {"fill", "width", "tags", "dash", "smooth", "arrow", "capstyle", "joinstyle",
             "state", "splinesteps", "arrowshape"},
    "text": {"text", "fill", "font", "anchor", "justify", "width", "tags", "angle", "state"},
}

PACK = {"side", "fill", "expand", "padx", "pady", "ipadx", "ipady", "anchor", "before",
        "after", "in_"}
GRID = {"row", "column", "rowspan", "columnspan", "sticky", "padx", "pady", "ipadx", "ipady",
        "in_"}
PLACE = {"x", "y", "relx", "rely", "relwidth", "relheight", "width", "height", "anchor",
         "in_", "bordermode"}


def _validar_fonte(valor):
    if isinstance(valor, tuple):
        if len(valor) >= 2 and not isinstance(valor[1], int):
            raise TclError(f"expected integer but got \"{valor[1]}\" (fonte {valor})")
        if len(valor) >= 1 and not isinstance(valor[0], str):
            raise TclError(f"família de fonte inválida: {valor}")


# ------------------------------------------------------------------- variáveis
class Variable:
    _padrao = ""

    def __init__(self, master=None, value=None, name=None):
        self._v = self._padrao if value is None else value
        self._tracos = []

    def get(self):
        return self._v

    def set(self, v):
        self._v = v
        for f in self._tracos:
            f()

    def trace_add(self, modo, func):
        self._tracos.append(lambda: func("", "", ""))
        return "trace"


class StringVar(Variable):
    _padrao = ""


class IntVar(Variable):
    _padrao = 0


class DoubleVar(Variable):
    _padrao = 0.0


class BooleanVar(Variable):
    _padrao = False


class PhotoImage:
    """PhotoImage simulado: lê largura/altura do cabeçalho do PNG."""

    def __init__(self, master=None, file=None, **kw):
        import struct
        if file is None:
            raise TclError("PhotoImage sem arquivo")
        try:
            with open(file, "rb") as f:
                cab = f.read(24)
        except OSError:
            raise TclError(f'couldn\'t open "{file}": no such file or directory')
        if cab[:8] != b"\x89PNG\r\n\x1a\n":
            raise TclError(f'couldn\'t recognize data in image file "{file}"')
        self._l, self._a = struct.unpack(">II", cab[16:24])
        self.arquivo = file

    def width(self):
        return self._l

    def height(self):
        return self._a


# ---------------------------------------------------------------------- widgets
class Evento:
    def __init__(self, **kw):
        self.keysym = kw.get("keysym", "")
        self.char = kw.get("char", "")
        self.widget = kw.get("widget")
        self.x = kw.get("x", 0)
        self.y = kw.get("y", 0)
        self.width = kw.get("width", 0)
        self.height = kw.get("height", 0)


class Misc:
    _tipo = "Frame"

    def __init__(self, master=None, **kw):
        self.master = master
        self.filhos = []
        self.opts = {}
        self.binds = {}
        self.destruido = False
        self.gerente = None          # "pack", "grid" ou "place"
        self.gerentes_filhos = set()
        self._checar(kw)
        self.opts.update(kw)
        if master is not None and hasattr(master, "filhos"):
            master.filhos.append(self)

    def _checar(self, kw):
        validas = OPCOES.get(self._tipo, set())
        for k, v in kw.items():
            if k not in validas:
                raise TclError(f'unknown option "-{k}" para {self._tipo}')
            if k == "font":
                _validar_fonte(v)
            if k == "image" and v != "" and not isinstance(v, PhotoImage):
                raise TclError(f'image "{v}" doesn\'t exist')

    # configuração
    def configure(self, cnf=None, **kw):
        if cnf:
            kw.update(cnf)
        self._checar(kw)
        self.opts.update(kw)

    config = configure

    def cget(self, chave):
        return self.opts.get(chave)

    def __getitem__(self, chave):
        return self.cget(chave)

    def __setitem__(self, chave, valor):
        self.configure(**{chave: valor})

    def keys(self):
        return list(OPCOES.get(self._tipo, []))

    # geometria
    def _geometria(self, tipo, permitidas, kw):
        for k in kw:
            if k not in permitidas:
                raise TclError(f'bad option "-{k}" em {tipo}()')
        pai = self.master
        if pai is not None and hasattr(pai, "gerentes_filhos"):
            outros = pai.gerentes_filhos - {tipo}
            if outros and tipo in ("pack", "grid") and (outros & {"pack", "grid"}):
                raise TclError(f"cannot use geometry manager {tipo} inside {pai._tipo} "
                               f"which already has slaves managed by {sorted(outros)[0]}")
            pai.gerentes_filhos.add(tipo)
        self.gerente = tipo

    def pack(self, cnf=None, **kw):
        self._geometria("pack", PACK, kw)

    pack_configure = pack

    def grid(self, cnf=None, **kw):
        self._geometria("grid", GRID, kw)

    grid_configure = grid

    def place(self, cnf=None, **kw):
        self._geometria("place", PLACE, kw)

    place_configure = place

    def pack_forget(self):
        self.gerente = None

    grid_forget = pack_forget
    place_forget = pack_forget

    def pack_propagate(self, flag=None):
        pass

    grid_propagate = pack_propagate
    propagate = pack_propagate

    def columnconfigure(self, i, **kw):
        pass

    rowconfigure = columnconfigure
    grid_columnconfigure = columnconfigure
    grid_rowconfigure = columnconfigure

    # eventos e agendamento
    def bind(self, seq, func=None, add=None):
        self.binds[seq] = func
        return "bind"

    def bind_all(self, seq, func=None, add=None):
        self.raiz().binds_all[seq] = func

    def unbind(self, seq, funcid=None):
        self.binds.pop(seq, None)

    def raiz(self):
        w = self
        while w.master is not None:
            w = w.master
        return w

    def after(self, ms, func=None, *args):
        return self.raiz()._agendar(ms, func, args)

    def after_idle(self, func, *args):
        return self.raiz()._agendar(0, func, args)

    def after_cancel(self, ident):
        self.raiz()._cancelar(ident)

    def destroy(self):
        self.destruido = True
        for f in list(self.filhos):
            f.destroy()
        if self.master is not None and self in self.master.filhos:
            self.master.filhos.remove(self)

    def winfo_children(self):
        return list(self.filhos)

    def winfo_exists(self):
        return 0 if self.destruido else 1

    def winfo_width(self):
        return int(self.opts.get("width", 1) or 1) if self._tipo == "Canvas" else 900

    def winfo_height(self):
        return int(self.opts.get("height", 1) or 1) if self._tipo == "Canvas" else 600

    winfo_reqwidth = winfo_width
    winfo_reqheight = winfo_height

    def winfo_toplevel(self):
        return self.raiz()

    def winfo_screenwidth(self):
        return 1920

    def winfo_screenheight(self):
        return 1080

    def focus_set(self):
        pass

    focus = focus_set

    def focus_force(self):
        pass

    def lift(self, *a):
        pass

    tkraise = lift

    def lower(self, *a):
        pass

    def update_idletasks(self):
        pass

    update = update_idletasks

    def option_add(self, *a):
        pass

    def bell(self):
        pass


class Tk(Misc):
    _tipo = "Tk"

    def __init__(self, *a, **kw):
        super().__init__(None, **kw)
        self.binds_all = {}
        self._fila = []
        self._proximo = 1
        self.agora = 0
        self.titulo = ""
        self.protocolos = {}
        self.largura, self.altura = 1200, 760

    def _agendar(self, ms, func, args):
        ident = f"after#{self._proximo}"
        self._proximo += 1
        self._fila.append((self.agora + max(0, ms), ident, func, args))
        return ident

    def _cancelar(self, ident):
        self._fila = [t for t in self._fila if t[1] != ident]

    def rodar(self, ms, passo=1):
        """Executa os after() pendentes durante `ms` milissegundos simulados."""
        fim = self.agora + ms
        while True:
            vencidos = sorted([t for t in self._fila if t[0] <= fim])
            if not vencidos:
                break
            t = vencidos[0]
            self._fila.remove(t)
            self.agora = max(self.agora, t[0])
            if t[2]:
                t[2](*t[3])
        self.agora = fim

    def evento(self, seq, **kw):
        """Dispara um evento nos binds do root (e bind_all)."""
        ev = Evento(widget=self, **kw)
        for tabela in (self.binds, self.binds_all):
            f = tabela.get(seq)
            if f:
                f(ev)

    def title(self, t=None):
        if t is not None:
            self.titulo = t
        return self.titulo

    def geometry(self, g=None):
        return "%dx%d" % (self.largura, self.altura)

    def minsize(self, w=None, h=None):
        pass

    def maxsize(self, w=None, h=None):
        pass

    def resizable(self, *a):
        pass

    def protocol(self, nome, func=None):
        self.protocolos[nome] = func

    def mainloop(self, n=0):
        pass

    def quit(self):
        pass

    def attributes(self, *a):
        pass

    def state(self, *a):
        pass

    def iconbitmap(self, *a, **k):
        pass


class Toplevel(Tk):
    _tipo = "Toplevel"


class Frame(Misc):
    _tipo = "Frame"


class Label(Misc):
    _tipo = "Label"


class Canvas(Misc):
    _tipo = "Canvas"

    def __init__(self, master=None, **kw):
        super().__init__(master, **kw)
        self.itens = []
        self.cont = 0

    def _novo(self, tipo, coords, kw):
        validas = OPCOES_ITEM[tipo]
        for k, v in kw.items():
            if k not in validas:
                raise TclError(f'unknown option "-{k}" em create_{tipo}')
            if k == "font":
                _validar_fonte(v)
        for n in coords:
            if not isinstance(n, (int, float)):
                raise TclError(f"coordenada inválida em create_{tipo}: {n!r}")
        if tipo in ("rectangle", "oval") and len(coords) != 4:
            raise TclError(f"create_{tipo} exige 4 coordenadas, recebeu {len(coords)}")
        if tipo == "polygon" and (len(coords) < 6 or len(coords) % 2):
            raise TclError(f"polygon com {len(coords)} coordenadas")
        if tipo == "line" and (len(coords) < 4 or len(coords) % 2):
            raise TclError(f"line com {len(coords)} coordenadas")
        if tipo == "text":
            if len(coords) != 2:
                raise TclError("create_text exige x, y")
            if "text" in kw and not isinstance(kw["text"], str):
                raise TclError("text deve ser str")
        self.cont += 1
        self.itens.append({"id": self.cont, "tipo": tipo, "coords": list(coords), **kw})
        return self.cont

    def create_rectangle(self, *c, **kw):
        return self._novo("rectangle", c, kw)

    def create_oval(self, *c, **kw):
        return self._novo("oval", c, kw)

    def create_polygon(self, *c, **kw):
        return self._novo("polygon", c, kw)

    def create_line(self, *c, **kw):
        return self._novo("line", c, kw)

    def create_text(self, *c, **kw):
        return self._novo("text", c, kw)

    def delete(self, *a):
        if a and a[0] == "all":
            self.itens = []
        else:
            ids = set(a)
            self.itens = [i for i in self.itens if i["id"] not in ids]

    def coords(self, i, *novas):
        pass

    def itemconfigure(self, i, **kw):
        for it in self.itens:
            if it["id"] == i:
                it.update(kw)

    itemconfig = itemconfigure

    def move(self, *a):
        pass

    def tag_raise(self, *a):
        pass

    def find_all(self):
        return tuple(i["id"] for i in self.itens)


# ------------------------------------------------------------------------- ttk
class TtkWidget(Misc):
    def state(self, *a):
        self.opts["_state"] = a

    def instate(self, *a):
        return False


class TtkFrame(TtkWidget):
    _tipo = "TtkFrame"


class TtkLabel(TtkWidget):
    _tipo = "TtkLabel"


class TtkButton(TtkWidget):
    _tipo = "TtkButton"

    def invoke(self):
        cmd = self.opts.get("command")
        if cmd:
            cmd()


class TtkEntry(TtkWidget):
    _tipo = "TtkEntry"

    def get(self):
        v = self.opts.get("textvariable")
        return v.get() if v is not None else self.opts.get("_texto", "")

    def delete(self, a, b=None):
        self.opts["_texto"] = ""

    def insert(self, i, texto):
        self.opts["_texto"] = self.opts.get("_texto", "") + texto

    def icursor(self, i):
        pass

    def selection_range(self, a, b):
        pass


class TtkCombobox(TtkEntry):
    _tipo = "TtkCombobox"

    def current(self, i=None):
        vals = list(self.opts.get("values", ()))
        if i is None:
            try:
                return vals.index(self.get())
            except ValueError:
                return -1
        self.set(vals[i])

    def set(self, v):
        var = self.opts.get("textvariable")
        if var is not None:
            var.set(v)
        self.opts["_texto"] = v


class TtkProgressbar(TtkWidget):
    _tipo = "TtkProgressbar"


class TtkRadiobutton(TtkButton):
    _tipo = "TtkRadiobutton"


class TtkCheckbutton(TtkButton):
    _tipo = "TtkCheckbutton"


class TtkScrollbar(TtkWidget):
    _tipo = "TtkScrollbar"

    def set(self, *a):
        pass


class TtkSeparator(TtkWidget):
    _tipo = "TtkSeparator"


class TtkTreeview(TtkWidget):
    _tipo = "TtkTreeview"

    def __init__(self, master=None, **kw):
        super().__init__(master, **kw)
        self.linhas = []
        self.cabecalhos = {}

    def insert(self, parent, index, iid=None, **kw):
        for k in kw:
            if k not in {"text", "values", "tags", "open", "image"}:
                raise TclError(f'unknown option "-{k}" em Treeview.insert')
        self.linhas.append(kw.get("values", ()))
        return f"I{len(self.linhas)}"

    def get_children(self, item=None):
        return tuple(f"I{i + 1}" for i in range(len(self.linhas)))

    def delete(self, *itens):
        self.linhas = []

    def heading(self, col, **kw):
        for k in kw:
            if k not in {"text", "anchor", "command", "image"}:
                raise TclError(f'unknown option "-{k}" em heading')
        self.cabecalhos[col] = kw.get("text", "")

    def column(self, col, **kw):
        for k in kw:
            if k not in {"width", "minwidth", "anchor", "stretch", "id"}:
                raise TclError(f'unknown option "-{k}" em column')

    def selection(self):
        return ()

    def yview(self, *a):
        pass


class Style:
    def __init__(self, master=None):
        self.estilos = {}

    def theme_use(self, nome=None):
        return nome

    def configure(self, estilo, **kw):
        self.estilos.setdefault(estilo, {}).update(kw)

    def map(self, estilo, **kw):
        for k, v in kw.items():
            if not isinstance(v, list) or not all(isinstance(t, tuple) for t in v):
                raise TclError("style.map exige listas de tuplas")
        self.estilos.setdefault(estilo, {}).setdefault("_map", {}).update(kw)

    def lookup(self, estilo, opcao, *a):
        return self.estilos.get(estilo, {}).get(opcao, "")


# -------------------------------------------------------------- font e messagebox
def families(root=None, displayof=None):
    return ("Segoe UI", "Consolas", "Bahnschrift", "DejaVu Sans")


class _Messagebox:
    respostas = {"askyesno": True, "askokcancel": True}
    chamadas = []

    def _reg(self, nome, args):
        self.chamadas.append((nome, args))
        return self.respostas.get(nome, "ok")

    def showinfo(self, *a, **k):
        return self._reg("showinfo", a)

    def showwarning(self, *a, **k):
        return self._reg("showwarning", a)

    def showerror(self, *a, **k):
        return self._reg("showerror", a)

    def askyesno(self, *a, **k):
        return self._reg("askyesno", a)

    def askokcancel(self, *a, **k):
        return self._reg("askokcancel", a)


def instalar():
    """Registra os módulos falsos tkinter, tkinter.ttk, .font e .messagebox."""
    tk = types.ModuleType("tkinter")
    ttk = types.ModuleType("tkinter.ttk")
    font = types.ModuleType("tkinter.font")
    mb = types.ModuleType("tkinter.messagebox")
    for nome in ("Tk", "Toplevel", "Frame", "Label", "Canvas", "StringVar", "IntVar",
                 "DoubleVar", "BooleanVar", "TclError", "Variable", "Evento", "PhotoImage"):
        setattr(tk, nome, globals()[nome])
    for nome, cls in (("Frame", TtkFrame), ("Label", TtkLabel), ("Button", TtkButton),
                      ("Entry", TtkEntry), ("Combobox", TtkCombobox),
                      ("Progressbar", TtkProgressbar), ("Radiobutton", TtkRadiobutton),
                      ("Checkbutton", TtkCheckbutton), ("Treeview", TtkTreeview),
                      ("Scrollbar", TtkScrollbar), ("Separator", TtkSeparator), ("Style", Style)):
        setattr(ttk, nome, cls)
    font.families = families
    mb_obj = _Messagebox()
    for nome in ("showinfo", "showwarning", "showerror", "askyesno", "askokcancel"):
        setattr(mb, nome, getattr(mb_obj, nome))
    mb.estado = mb_obj
    tk.ttk, tk.font, tk.messagebox = ttk, font, mb
    sys.modules.update({"tkinter": tk, "tkinter.ttk": ttk, "tkinter.font": font,
                        "tkinter.messagebox": mb})
    return tk
