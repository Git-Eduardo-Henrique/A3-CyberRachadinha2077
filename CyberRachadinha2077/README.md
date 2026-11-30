# CyberRachadinha 2077

Corrida futurista e cômica no **Brasil de 2077**, feita em **Python + Tkinter + ttk + Canvas**.
Dois robôs-paródia, **Luladroid** e **BolsoTron**, disputam pistas inspiradas em lugares e
situações brasileiras, com promessas eleitorais, imposto, CPI, rachadinha, Pix, burocracia e
obras intermináveis no caminho.

> Obra de ficção e sátira. Luladroid e BolsoTron são personagens-paródia; as falas e situações
> são piadas criadas para o jogo, e elas miram os dois lados com a mesma pontaria.

## Como executar (Windows + VS Code)

1. Instale o **Python 3.11+** (marque *tcl/tk and IDLE*). Teste: `python -m tkinter`.
2. Extraia o ZIP e, no VS Code, **Arquivo → Abrir Pasta → CyberRachadinha2077** (abra a pasta inteira).
3. **Terminal → Novo Terminal** e rode:

```
python main.py
```

Alternativas: `py main.py` ou dar duplo clique em `ABRIR-JOGO.cmd` (Linux/macOS: `./ABRIR-JOGO.sh`).
Não precisa de internet nem de `pip install`: só a biblioteca padrão.

## Como jogar

| Ação | Teclas |
|---|---|
| Acelerar | `ESPAÇO`, `↑` ou `W` (segure) |
| Trocar de faixa | `←` `→` ou `A` `D` |
| Freio | `↓` ou `S` |
| Nitro / Turbo | `N` / `T` |
| Pausar / Reiniciar | `P` ou `ESC` / `R` |

- A pista tem **3 faixas**. Desvie dos obstáculos, pegue itens bons e cruze a linha de chegada primeiro.
- Segure o acelerador **só depois do verde**: largada falsa afoga o motor por 0,8 s.
- Em *Configurações* há **aceleração automática** (você só troca de faixa e usa nitro/turbo).
- Todos os pontos, créditos e recordes são salvos em `dados/*.json`.
- **Som:** quando a corrida termina, toca o áudio de quem ganhou (`assets/audio/bolsotron.mp3` ou
  `luladroid.mp3`), mesmo que quem ganhou seja o rival (CPU). Empate não toca nada. Em
  *Configurações* dá para desligar e para **Testar som**. No Windows usa o MCI (sem instalar nada);
  no macOS usa `afplay`; no Linux usa `ffplay`, `mpg123`, `mpv` ou `cvlc`, se algum estiver instalado.
- **Seleção de personagem:** mostra a arte de cada robô (`assets/img`). A imagem é responsiva: o jogo
  escolhe um tamanho responsivo (112 a 176 px) para deixar os atributos e o botão visíveis.

### Obstáculos e itens (humor brasileiro)
Buraco Histórico, Petróleo do Pré-Sal, **Obra Inacabada** ("previsão: 2093"), Fila do Protocolo
(burocracia), **Pedágio Fiscal** (imposto: -1 crédito), **CPI Ambulante**, **Rachadinha no Tanque**,
Marginal Engarrafada, Ressaca no Calçadão, Tora Holográfica e Mandacaru Quântico.
Itens: **PIX Instantâneo** (+1 crédito), **Promessa Eleitoral** (só cumpre 55% das vezes), Emenda
Turbinada (turbo), SUPERTURBO Pré-Sal, **Foro Privilegiado** (escudo) e Auxílio-Nitro.
Eventos aleatórios: Reajuste do Combustível, Apagão, Live do Candidato, Delação Premiada, Debate,
Chuva de Fake News e PIX da Sorte.

### Pistas
Marginal Tietê 2077 (SP) • Esplanada das Obras Eternas (Brasília) • Orla de Copacabana Neon (RJ) •
Transamazônica Quântica (Amazônia) • Sertão 2077.

### Loja
Consumíveis: Nitro Pré-Sal, Turbo Emenda e Escudo Foro Privilegiado. Melhorias permanentes (níveis 1 a 3):
Motor, Pneus e Tanque de Nitro. Créditos vêm de vitórias, PIX na pista e da **Sabatina Python**.

### Sabatina Python
37 perguntas (Iniciante, Intermediário, Avançado) em `dados/desafios.json`. Acertar rende
créditos **uma vez por pergunta**; depois de concluir todas vira modo prática (sem créditos).

## O que foi aproveitado do projeto original (CyberRachadinha)

| Original (terminal) | Agora |
|---|---|
| Corrida de robôs com eventos sorteados: turbo, pane, óleo, buraco, superturbo | Mesmos eventos viraram obstáculos e itens reais na pista, em tempo real |
| Loja: turbo e escudo | Loja com turbo, nitro, escudos e upgrades permanentes |
| 12 perguntas de Python, +1 crédito por acerto | As **mesmas 12** (S01 a S12) + 25 novas, créditos por nível |
| Créditos e acertos | Perfil completo salvo em JSON, estatísticas e ranking |
| `if posicao > 30` (ignorava empate) | Meta em metros, interpolação do instante de chegada e **empate por fotofinish** |

Os arquivos antigos (`menus.py`, `partida.py`, `robos.py`) foram substituídos por módulos separados.
O PDF original ficou em `docs/`.

## Estrutura

```
main.py                 ponto de entrada
src/
  configuracoes.py      constantes, dificuldades, controles, economia
  personagens.py        os 2 personagens (atributos, passivas, falas)
  pistas.py             5 pistas + geração de obstáculos
  eventos.py            obstáculos, itens e eventos aleatórios
  corrida.py            MOTOR da corrida (lógica pura, sem Tkinter)
  entrada.py            teclado (KeyPress/KeyRelease com anti auto-repeat)
  perfil.py loja.py desafios.py pontuacao.py persistencia.py
  imagens.py audio.py           PNGs responsivos e som de vitória (só biblioteca padrão)
  tema.py arte.py cena.py       visual: estilos ttk, desenhos e cena de corrida (Canvas)
  interface.py          GameApp (janela, menu lateral, navegação)
  tela_base.py telas_menu.py tela_corrida.py telas_progresso.py   as telas
assets/img/             arte dos personagens em 5 tamanhos (<id>_<lado>.png)
assets/audio/           áudio de vitória de cada personagem (<id>.mp3)
dados/desafios.json     banco de perguntas (perfil.json, ranking.json e configuracoes.json são criados ao jogar)
tests/                  128 testes unittest
docs/                   PDF do projeto original
```

Princípio do PDF: **a lógica calcula, a interface desenha**. `corrida.py` trabalha em metros e
segundos (`atualizar(dt)`); `cena.py` converte para pixels com perspectiva; `root.after()` move o loop.

## Testes

```
python -m unittest discover -s tests -p "test_*.py" -v
```

Cobrem motor da corrida (largada, física, obstáculos, escudo, nitro/turbo, empate), IA da CPU,
pistas, loja, pontuação, ranking, perfil, imagens, áudio, JSON (inclui arquivo corrompido), Sabatina (executa o
código das perguntas para conferir o gabarito) e a interface (navegação, corrida completa, loja, etc.).
Se houver monitor, os testes de interface usam o **Tkinter real**.

## Personalizando
- Cores e fontes: `src/tema.py`. Números de jogo: `configuracoes.py`, `personagens.py`, `pistas.py`.
- Novas perguntas: edite `dados/desafios.json` (4 alternativas, `resposta` = índice da certa).
- Resetar tudo: *Configurações → Zerar progresso* (guarda `perfil.json.bak`).
