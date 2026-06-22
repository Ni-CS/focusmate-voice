# FocusMate Voice

Assistente vocal local para sessões de estudo e produtividade acadêmica, com interface HAL 9000.

Converse por voz com um agente local e execute ações no computador:

- Iniciar sessão de estudo
- Criar nota Markdown da sessão
- Planejar tarefas de estudo
- Consultar tempo restante
- Registrar anotações por voz
- Abrir pesquisas no navegador
- Abrir Spotify e buscar playlists
- Finalizar sessão com resumo salvo

## Interface HAL 9000

O widget flutuante no canto da tela funciona em 3 estados:

| Estado | Cor do olho | Ação ao clicar |
|---|---|---|
| Desconectado | Vermelho pulsante | Conecta e liga o microfone |
| Gravando | Verde pulsante | Desliga o microfone (mantém conexão) |
| Conectado (mic off) | Vermelho suave | Religa o microfone na mesma sessão |

O botão **⚡ power** na toolbar desconecta tudo de verdade. O ícone de balão expande o chat dentro do widget.

Disponível como app desktop (Electron) ou pelo navegador em `http://localhost:8000`.

## Execução rápida

### Com Docker + Electron (recomendado)

```bash
# 1. Build
docker compose build

# 2. Subir backend
docker compose up -d

# 3. Puxar modelo LLM
docker compose exec ollama ollama pull qwen3:4b

# 4. Instalar Node.js e Electron (primeira vez)
#    Requer Node.js instalado (https://nodejs.org)
cd electron && npm install && cd ..

# 5. Iniciar tudo
./start-hal.sh        # Linux
start-hal.bat          # Windows
```

### Pelo navegador (sem Electron)

```bash
docker compose up -d
docker compose exec ollama ollama pull qwen3:4b
```

Acesse `http://localhost:8000` e autorize o microfone.

## Arquitetura multiagente

```
┌─────────────┐    WebSocket     ┌──────────────┐
│  HAL 9000    │ ◄──────────────► │  FastAPI      │
│  (Frontend)  │   áudio + JSON   │  (Backend)    │
└─────────────┘                   └──────┬───────┘
                                         │
                                    ┌────┴────┐
                                    │ Router   │
                                    └────┬────┘
                                         │
                            ┌────────────┼────────────┐
                            ▼            ▼            ▼
                      ┌──────────┐ ┌──────────┐ ┌──────────┐
                      │ Focus    │ │ Memória  │ │ Busca    │
                      │ Agent    │ │ Agent    │ │ Agent    │
                      └──────────┘ └──────────┘ └──────────┘
                            │
                   ┌────────┼────────┐
                   ▼        ▼        ▼
              ┌────────┐ ┌──────┐ ┌──────┐
              │ Planner │ │ Timer│ │ PC   │
              │ Agent   │ │ Agent│ │ Agent│
              └────────┘ └──────┘ └──────┘
```

- **Router**: direciona o comando para o agente correto
- **Orquestrador**: coordena a execução
- **Agente de foco**: música, timer, sessão
- **Agente de planejamento**: plano de estudo
- **Agente de memória**: consulta notas anteriores
- **Agente de busca**: pesquisas no navegador
- **Agente de controle do PC**: ações locais (PyAutoGUI)
- **Agente de resumo**: finaliza sessão com nota salva

## Estrutura do projeto

```
focusmate-voice/
├── code/                        # Backend Python
│   ├── server.py                # FastAPI + WebSocket
│   ├── static/                  # Frontend HAL 9000
│   │   ├── index.html           # Interface (CSS embutido)
│   │   ├── app.js               # Lógica do frontend
│   │   ├── pcmWorkletProcessor.js
│   │   └── ttsPlaybackProcessor.js
│   ├── focusmate_voice/         # Sistema multiagente
│   │   ├── agents/              # Router, orquestrador, foco, etc.
│   │   ├── config/
│   │   ├── schemas/
│   │   ├── state/
│   │   └── tools/               # Browser, Spotify, PyAutoGUI, etc.
│   ├── audio_module.py          # Engines TTS
│   ├── llm_module.py            # Providers LLM
│   └── transcribe.py            # STT (faster-whisper)
├── electron/                    # App desktop Electron
│   ├── main.js                  # BrowserWindow, tray, splash
│   ├── preload.js
│   ├── package.json
│   └── assets/                  # Ícones (tray + app)
├── docker-compose.yml
├── Dockerfile
├── entrypoint.sh
├── start-hal.sh                 # Inicialização (Linux)
├── start-hal.bat                # Inicialização (Windows)
└── requirements.txt
```

## Configuração

Edite os arquivos em `code/` **antes** de `docker compose build`:

| Arquivo | O que configurar |
|---|---|
| `server.py` | Modelo LLM (`LLM_START_MODEL`), engine TTS (`START_ENGINE`) |
| `system_prompt.txt` | Personalidade do agente |
| `transcribe.py` | Modelo Whisper, idioma, sensibilidade |

## Comandos úteis

```bash
docker compose logs -f app      # Logs do backend
docker compose logs -f ollama   # Logs do LLM
docker compose down              # Parar tudo
docker compose build && docker compose up -d   # Rebuild
```

## Exemplos de comandos por voz

```
Inicia uma sessão de estudo sobre redes neurais por 30 minutos.
Estudar sobre sistemas multiagentes com Spotify na playlist de vibes nyc.
Pesquise exemplos de comunicação entre agentes.
Anote que agentes podem cooperar ou competir.
Quanto tempo falta?
Finalizar sessão.
```

## Base do projeto

Deriva de [RealtimeVoiceChat](https://github.com/KoljaB/RealtimeVoiceChat), que fornece a base de conversa em tempo real por voz (FastAPI, WebSockets, RealtimeSTT, RealtimeTTS, LLM local via Ollama).