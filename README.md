# 🤖 CyberRachadinha 2077

**O futuro chegou. Os problemas continuam. E agora até os robôs querem uma rachadinha.**

Um jogo de corrida de robôs desenvolvido em Python, ambientado em um Brasil futurista de 2077. Aqui, dois grandes representantes da política nacional, **Luladroid** e **BolsoTron**, disputam corridas cheias de obstáculos, eventos aleatórios, impostos e promessas que talvez nunca sejam cumpridas.

O projeto começou como uma corrida simples no terminal e evoluiu para um jogo completo com interface gráfica, sistemas de progressão e muito humor brasileiro.

## 🕹️ Sobre o projeto

O desenvolvimento foi dividido em duas etapas:

### 1. RoboXrace — Versão de terminal

A primeira versão do projeto, desenvolvida inteiramente no terminal.

- Escolha entre três robôs: azul, vermelho e verde.
- Corridas com movimentação aleatória.
- Eventos como turbo, superturbo, pane, óleo e buracos.
- Sistema de créditos.
- Loja com turbo e escudo.

Simples, direto e sem gráficos. Afinal, naquela época o orçamento ainda não tinha sido aprovado.

### 2. CyberRachadinha 2077 — Versão completa

A evolução do projeto, agora com interface gráfica desenvolvida em **Python + Tkinter**.

- Corridas em tempo real com três faixas.
- Personagens com atributos e habilidades próprias.
- Cinco pistas inspiradas em lugares brasileiros.
- Obstáculos, itens e eventos aleatórios.
- Sistema de loja com melhorias e consumíveis.
- Desafios de programação em Python.
- Perfil, estatísticas e ranking.
- Sistema de pontuação e créditos.
- Efeitos sonoros e imagens dos personagens.
- Salvamento de progresso em arquivos JSON.

Tudo isso acompanhado de uma boa dose de sátira política e burocracia nacional.

## 🛠️ Tecnologias utilizadas

- **Python** — Linguagem principal.
- **Tkinter / ttk** — Interface gráfica.
- **Canvas** — Desenho e animação das corridas.
- **JSON** — Armazenamento de dados e progresso.
- **Unittest** — Testes automatizados.

## ▶️ Como executar

É necessário ter o Python instalado (recomendado: versão 3.11 ou superior).

Entre na pasta `CyberRachadinha2077` e execute:

```bash
python main.py
```

No Windows, também é possível utilizar o arquivo `ABRIR-JOGO.cmd`.

Não precisa instalar dependências adicionais: o projeto utiliza a biblioteca padrão do Python.

## 🎮 Controles

| Ação | Teclas |
|---|---|
| Acelerar | ESPAÇO / ↑ / W |
| Mudar de faixa | ← / → / A / D |
| Frear | ↓ / S |
| Nitro | N |
| Turbo | T |
| Pausar | P / ESC |
| Reiniciar | R |

## 📁 Estrutura do projeto

```text
├── RoboXrace/             # Primeira versão (terminal)
│   ├── main.py
│   └── src/
│
├── CyberRachadinha2077/   # Versão completa (interface gráfica)
│   ├── main.py
│   ├── src/               # Sistemas e lógica do jogo
│   ├── assets/            # Imagens e áudios
│   ├── dados/             # Dados e configurações
│   ├── tests/             # Testes automatizados
│   └── docs/              # Documentação
│
└── README.md
```

## ⚠️ Aviso importante

Este projeto é uma obra de ficção e sátira. Os personagens, acontecimentos e situações são fictícios e fazem parte do humor do jogo.

**Nenhum robô foi prejudicado durante o desenvolvimento...**

---

Desenvolvido como projeto acadêmico.  
**Bem-vindo ao Brasil de 2077. Boa sorte na corrida!** 🏁
