# EI Controle

Assistente de voz em português (pt-BR) para Windows, feito com Python. Escuta comandos por voz e executa ações no sistema: apagar/restaurar tela (blackout multi-monitor), bloquear a estação de trabalho, abrir o Digifort, abrir o Outlook, abrir sites pré-configurados e disparar atalhos de teclado (minimizar, print screen).

## Funcionalidades

- **Blackout de tela**: apaga todos os monitores conectados ("apagar tela", "modo escuro") e restaura ("acender", "restaurar").
- **Bloqueio de estação**: bloqueia o Windows ("bloquear").
- **Digifort**: traz a janela do Digifort para frente ou abre o executável se não estiver rodando.
- **Outlook**: abre o Outlook via comando de voz.
- **Atalhos de sites**: abre URLs pré-definidas (configuráveis no dicionário `SITES`).
- **Atalhos de teclado**: minimizar janelas (Win+D) e print screen (Win+Shift+S).
- **Interface gráfica**: janela simples em Tkinter com log de comandos reconhecidos e status (aguardando/processando).

## Requisitos

- Windows (usa APIs específicas do Windows: `ctypes.windll`, `os.startfile`)
- Python 3.9+
- Microfone funcional

Instale as dependências:

```bash
pip install -r requirements.txt
```

> **Nota:** `PyAudio` pode exigir passos extras no Windows. Se `pip install pyaudio` falhar, use:
> ```bash
> pip install pipwin
> pipwin install pyaudio
> ```

## Como usar

```bash
python alexa2.py
```

Uma janela será aberta mostrando o status de escuta. Fale um dos comandos configurados para executar a ação correspondente.

## Configuração

As configurações sensíveis (URLs internas, caminho do Digifort etc.) **não** ficam hardcoded no código — assim o repositório pode ser público com segurança. Existem duas formas de configurar:

**1. Arquivo `config_local.py` (recomendado)**

```bash
cp config_local.example.py config_local.py
```

Edite `config_local.py` com seus dados reais (URLs internas da empresa, caminho do Digifort etc.). Esse arquivo está no `.gitignore` e nunca será commitado.

**2. Variáveis de ambiente**

```bash
set EI_CAMINHO_DIGIFORT=C:\Caminho\Para\Surveillance.exe
set EI_URL_INTRANET=http://seu-ip-interno/pagina
```

Se nenhuma das duas formas for usada, o script cai em valores genéricos de exemplo (`SITES` com YouTube, WhatsApp, Gmail e placeholders `https://*.example.com`).

Outras constantes editáveis no topo do `alexa2.py`:

- `IDIOMA`: idioma do reconhecimento de voz (padrão `pt-BR`).

## Licença

Defina a licença de sua preferência (ex.: MIT) ou remova esta seção se o projeto for privado.
