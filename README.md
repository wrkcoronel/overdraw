<div align="center">

# Overdraw

**Desenhe por cima da tela com um atalho.**

Aperte `F8` em qualquer programa do Windows, aponte, circule, escreva e grave a tela com a sua voz.

[Baixar para Windows](https://github.com/wrkcoronel/overdraw/releases/latest) · [Como usar](#como-usar) · [Gravar a tela](#gravar-a-tela) · [Atalhos](#atalhos)

![Overdraw: desenhe por cima da sua tela](docs/img/banner-v3.png)

</div>

---

## Por que usar

Quem compartilha a tela conhece a cena: "olha aqui... não, mais pra baixo... essa linha aí". Com o Overdraw, você aperta `F8`, circula o que importa e todo mundo olha para o mesmo lugar, sem trocar de programa.

![Onde usar: reuniões, aulas, suporte e dados sensíveis](docs/img/usos-v3.png)

## Instalar

Baixe o `Overdraw-Setup.exe` na [última versão](https://github.com/wrkcoronel/overdraw/releases/latest) e abra. É grátis e não pede administrador. O Overdraw fica na bandeja, perto do relógio, esperando o `F8`, e avisa quando sai versão nova.

## Como usar

1. Aperte `F8`. A imagem da tela congela e o Overdraw abre no **laser**, um traço que some sozinho.
2. Para um desenho que fica, escolha outra ferramenta na caixa ou pela tecla dela.
3. Aperte `Ctrl+C` para copiar a tela com os desenhos ou `Ctrl+S` para salvar em PNG.
4. Aperte `F8` de novo, ou `Esc`, para fechar.

**A caixa está na frente?** Arraste pelos pontinhos do topo. Para esconder, aperte `Tab` ou clique no `–`. Ela volta com `Tab` ou no próximo `F8`.

## Gravar a tela

![Gravador de tela com som do computador e microfone](docs/img/gravador-v3.png)

1. Clique no botão de gravar da caixa ou em **Gravar tela**, no ícone da bandeja.
2. Marque o som do computador, o microfone, os dois ou nenhum, e clique em **Começar**.
3. Para desenhar durante a gravação, aperte `F8`.
4. Clique em **Parar**. O vídeo MP4 vai para `Vídeos\Overdraw`.

A janelinha com o tempo não aparece no vídeo. Se for gravar o som e a voz juntos, use fone: sem ele, o microfone capta a caixa de som e dá eco.

## Atalhos

| Ferramenta | Tecla | Para que serve |
| --- | --- | --- |
| Laser | `K` | Apontar sem precisar apagar depois |
| Caneta | `P` | Circular e riscar à mão livre |
| Marca-texto | `M` | Destacar um trecho |
| Seta e linha | `A` e `L` | Ligar uma coisa a outra |
| Retângulo, elipse, losango e triângulo | `R`, `O`, `D` e `G` | Marcar uma área |
| Texto | `T` | Escrever na tela |
| Embaçar | `B` | Esconder e-mail, valor ou nome |
| Print de área | `S` | Copiar um pedaço da tela ou o texto que está nele |
| Conta-gotas | `I` | Pegar uma cor da tela |
| Selecionar | `V` | Mover, girar e mudar o tamanho |
| Borracha | `E` | Apagar um desenho |

`Ctrl+scroll` muda a espessura e `Ctrl+Z` desfaz.

<details>
<summary><b>Todos os outros atalhos</b></summary>

| Tecla | Ação |
| --- | --- |
| `F8` | Abrir ou fechar o Overdraw. Abre sempre no laser |
| `Esc` | Tirar a seleção; sem seleção, fecha o Overdraw |
| `Tab` | Esconder ou mostrar a barra lateral. O `–` no topo dela também esconde. Ela volta com `Tab` ou no próximo `F8`. Para mover, arraste pelos pontinhos do topo |
| `Shift` ao desenhar | Manter proporção (quadrado, círculo, ângulos de 45°) |
| `Alt` ao desenhar | Desenhar a partir do centro |
| `Ctrl+Z` / `Ctrl+Shift+Z` (ou `Ctrl+Y`) | Desfazer / refazer |
| `Ctrl+T` | Mostrar/esconder o cronômetro. Clique pausa ou retoma, botão direito zera, arraste para mover |
| `Ctrl+C`, `Ctrl+X`, `Ctrl+V`, `Ctrl+D` | Copiar, recortar, colar e duplicar a forma selecionada |
| Setas (`Shift`: 10 px) | Mover a forma selecionada |
| `Del` | Apagar a seleção |
| `Ctrl+Shift+C` | Copiar a tela inteira, com os desenhos, como imagem (sem seleção, `Ctrl+C` faz o mesmo) |
| `S` | Print de uma área: selecione, e a imagem vai para a área de transferência (sem salvar arquivo) com uma miniatura no canto. **Copiar texto**, na miniatura, lê o que está escrito no print com o OCR do próprio Windows, sem internet |
| `Ctrl+S` | Salvar PNG |
| `Ctrl+L` ou `Ctrl+Delete` | Limpar o desenho |
| `Ctrl+Q` | Sair do Overdraw (também pelo ícone da bandeja) |
| `Ctrl+scroll` | Mudar a espessura/tamanho da ferramenta ou da seleção |
| `Shift+scroll` | Girar a forma selecionada de 15° em 15° |
| Bolinha da seleção | Arraste para girar a forma (com `Shift`, de 15° em 15°) |
| Quadrados da seleção | Arraste para mudar a largura e a altura da forma |
| Clicar numa cor | Com uma forma selecionada, muda a cor dela |

</details>

## Para desenvolver

Feito em Python com Tkinter, só para Windows.

```powershell
pip install -r requirements.txt
python main.py --show
python -m unittest discover tests
```

O atalho e as pastas de saída ficam em [`overdraw/config.py`](overdraw/config.py).

<details>
<summary><b>Gerar o instalador e publicar uma versão</b></summary>

1. Mude `VERSION` em [`overdraw/__init__.py`](overdraw/__init__.py) e `AppVersion` em [`scripts/overdraw.iss`](scripts/overdraw.iss).
2. Rode `scripts\build.bat`, que precisa do [Inno Setup 6](https://jrsoftware.org/isdl.php) e gera `installer\Overdraw-Setup.exe`.
3. Publique a release com a tag `vX.Y.Z` e o `Overdraw-Setup.exe` anexado. Quem já usa recebe o aviso em até 24 horas.

Para abrir junto com o Windows sem usar o instalador, rode `scripts\install.bat`. Para desfazer, `scripts\uninstall.bat`.

</details>

<details>
<summary><b>Mapa do projeto</b></summary>

```text
overdraw/
├── main.py                           Abre o programa
├── overdraw/                         O programa, uma pasta por assunto
│   ├── app.py                        Liga as partes
│   ├── drawing/                      Ferramentas, formas, seleção e desfazer
│   ├── capture/                      Print da tela, miniatura e área de transferência
│   ├── recording/                    Gravação da tela com o som do computador e a voz
│   ├── reading/                      Leitura do texto do print
│   ├── timer/                        Cronômetro e temporizador
│   ├── updates/                      Aviso e instalação de versão nova
│   ├── interface/                    Barra lateral, teclado, atalho global e bandeja
│   └── shared/                       Visual e apoio usados por todas
├── tests/                            Testes das regras
├── requirements.txt                  Pillow, PyAV (vídeo), pystray e winrt (leitura de texto)
├── scripts/                          Abrir, instalar e gerar o executável
│   ├── start.bat                     Abrir em segundo plano
│   ├── install.bat                   Abrir ao entrar na sessão
│   ├── uninstall.bat                 Desfaz a instalação
│   ├── build.bat                     Gera dist/Overdraw.exe e o instalador
│   └── overdraw.iss                  Script do instalador (Inno Setup)
├── assets/                           Ícones
│   └── app/                          Ícone do programa (SVG de origem, .ico e .png)
├── docs/img/                         Imagens deste README
└── README.md                         Apresentação e guia
```

</details>
