# CyberRachadinha 2077

**O futuro chegou. Os candidatos acabaram. A solução? Transformá-los em ciborgues.**

Após ambos os partidos ficarem sem candidatos para a eleição de 2077, dois projetos foram colocados em prática: **Luladroid**, desenvolvido em parceria com a Positivo Labs System e a Multilaser Tech, e **BolsoTron**, um projeto de Bill Gates em parceria com a Microsoft.

O objetivo? Ressuscitar os antigos candidatos em corpos cibernéticos para disputar a presidência do Brasil. Afinal, desde a Constituição de 2072, a eleição deixou de ser uma votação e virou literalmente uma corrida.

Que vença o melhor. Ou quem tiver menos impostos no caminho.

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
