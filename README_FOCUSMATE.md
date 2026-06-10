# FocusMate Voice

FocusMate Voice é um assistente vocal local para sessões de estudo e produtividade acadêmica, desenvolvido a partir do projeto RealtimeVoiceChat.

O sistema permite conversar por voz com um agente local e executar ações simples no computador, como:

- iniciar uma sessão de estudo;
- criar uma nota Markdown da sessão;
- planejar tarefas de estudo;
- consultar o tempo restante;
- registrar anotações por voz;
- abrir pesquisas no navegador;
- abrir o Spotify Desktop e buscar playlists;
- finalizar a sessão com resumo salvo.

## Arquitetura

O projeto é estruturado como um sistema multiagente:

- Router: identifica se o comando deve ser tratado pelo FocusMate ou pelo LLM comum.
- Orquestrador: coordena a execução dos agentes.
- Agente de planejamento: cria plano de estudo conforme tema e duração.
- Agente de memória: consulta notas anteriores.
- Agente de busca: abre pesquisas no navegador e registra na nota.
- Agente de foco: controla música/timer.
- Agente de controle do PC: executa ações locais com ferramentas Python/PyAutoGUI.
- Agente de resumo: finaliza a sessão com base na nota real.

## Base do projeto

Este projeto deriva de RealtimeVoiceChat, que fornece a base de conversa em tempo real por voz usando FastAPI, WebSockets, RealtimeSTT, RealtimeTTS e LLM local via Ollama.

## Execução em desenvolvimento

```bash
cd code
source ../.venv/bin/activate
PYTHONPATH=. python test_focusmate_session.py
```

Para rodar com voz:

```bash
cd code
source ../.venv/bin/activate
python server.py
```

Acesse:

`http://localhost:8000`

## Exemplos de comandos

```
Inicia uma sessão de estudo sobre redes neurais por 30 minutos.
Estudar sobre sistemas multiagentes com Spotify na playlist de vibes nyc.
Pesquise exemplos de comunicação entre agentes.
Anote que agentes podem cooperar ou competir.
Quanto tempo falta?
Finalizar sessão.
```

