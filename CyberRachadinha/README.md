# CyberRachadinha — Brasil 2077

Uma corrida futurista e cômica com dois personagens, pistas brasileiras e burocracia em velocidade máxima.

## Requisitos

- Windows com Python 3.11 ou superior e suporte a Tcl/Tk.
- Não há dependências externas. Tkinter, JSON e unittest fazem parte da biblioteca padrão do Python.

## Executar

Abra esta pasta no VS Code e execute no terminal:

```powershell
python main.py
```

Se o inicializador do Python estiver configurado, `py -3 main.py` também funciona. Também é possível iniciar com duplo clique em `ABRIR-JOGO.cmd`.

## Jogar

1. Escolha Luladroid ou BolsoTron; o outro será seu único rival controlado pela CPU.
2. Selecione uma pista e corra 400 metros.
3. Segure **Espaço** para acelerar, use **Shift** para trocar marcha, **N** para nitro e **P** para pausar ou retomar. **Esc** também pausa; **R** reinicia após confirmação.
4. Ao encontrar um evento, escolha desviar, atravessar ou gastar um escudo.
5. Ganhe créditos em corridas e desafios de Python e compre melhorias na oficina.

O humor político é ficcional. Os nomes e acontecimentos são tratados como sátira do universo do jogo.

## Dados e módulos

- `src/partida.py`: física, eventos, controle do veículo, chegada e pontuação.
- `src/interface.py`: janelas, telas, Canvas, teclado e animação com `after()`.
- `src/robos.py` e `src/pistas.py`: os dois personagens e os circuitos.
- `src/desafios.py` e `dados/perguntas.json`: perguntas, correção e recompensa.
- `src/loja.py`: preços, limites e compras.
- `src/persistencia.py`: perfil e ranking local em JSON.
- `dados/perfil.json` e `dados/historico.json`: progresso persistente. Os arquivos são atualizados durante o uso.
- `docs/Guia_RoboRace_Original.pdf`: guia antigo do projeto-base, mantido como referência histórica.

## Testes

```powershell
py -3 -m unittest discover -s tests -p "test_*.py" -v
```

O motor da corrida pode ser testado sem abrir uma janela. Para validar a experiência completa, também confira seleção, teclado, eventos, oficina e gravação do ranking com a janela aberta.
