# 🎬 StudiosGUIB-Youtube-MCP

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![MCP Compatible](https://img.shields.io/badge/MCP-Model%20Context%20Protocol-blueviolet.svg)](https://modelcontextprotocol.io/)
[![YouTube Data API v3](https://img.shields.io/badge/YouTube-Data%20API%20v3-red.svg)](https://developers.google.com/youtube/v3)

> **Servidor MCP open-source e 100% gratuito desenvolvido pelo [StudiosGUIB](#)** para permitir que agentes de IA (**Antigravity, Claude Desktop, Cursor, VS Code**) publiquem e agendem vídeos e Shorts no YouTube diretamente pela **YouTube Data API v3** — sem mensalidades, sem intermediários e sem bloqueios de taxa compartilhada.

---

## ✨ O que este MCP faz

| Ferramenta MCP | O que automatiza no seu canal |
| :--- | :--- |
| **`youtube_upload_video`** | Sobe vídeos longos (`16:9`) ou **Shorts (`9:16`)**, agenda data/hora exata (`publish_at`), aplica **thumbnail `1280×720`** e injeta **títulos e descrições em múltiplos idiomas (`localizations`)** na mesma chamada. |
| **`youtube_set_thumbnail`** | Define ou substitui a miniatura customizada (`1280×720`, até 2 MB) de qualquer vídeo já enviado. |
| **`youtube_upload_captions`** | Envia arquivos de legenda `.srt` ou `.vtt` em vários idiomas (PT, EN, ES, etc.). |
| **`youtube_add_localization`** | Adiciona traduções de título e descrição em vídeos já publicados ou agendados. |
| **`youtube_post_comment`** | Publica automaticamente um comentário inicial do criador (CTA / pergunta-gatilho) logo após o vídeo ir ao ar. |
| **`youtube_list_my_videos`** | Lista os últimos vídeos do canal autenticado (públicos, privados e agendados). |

---

## 🚀 Instalação e Configuração em 5 Minutos (100% Grátis)

### 1. Clone o repositório e instale as dependências

```bash
git clone https://github.com/SEU-USUARIO/StudiosGUIB-Youtube-MCP.git
cd StudiosGUIB-Youtube-MCP
pip install -r requirements.txt
```

> **Requisito:** Python **3.10 ou superior**.

---

### 2. Crie suas credenciais gratuitas no Google Cloud

Cada criador usa sua própria chave OAuth do Google Cloud (o Google oferece **10.000 unidades grátis/dia**, suficiente para cerca de **6 uploads completos por dia**).

1. Acesse o [Google Cloud Console](https://console.cloud.google.com/) e crie um novo projeto (ex.: `MeuCanal-Youtube-MCP`).
2. No menu lateral, vá em **APIs e Serviços → Biblioteca**, pesquise **YouTube Data API v3** e clique em **Ativar**.
3. Vá em **Google Auth Platform / Tela de permissão OAuth → Público-alvo (Externo)** e adicione o **e-mail do seu canal do YouTube** em **Usuários de teste**.
4. Vá em **Clientes / Credenciais → Criar ID do cliente OAuth**:
   - **Tipo de aplicativo:** `App para computador` (*Desktop app*).
   - Dê um nome (ex.: `StudiosGUIB-Youtube-MCP`) e clique em **Criar**.
5. Baixe o arquivo JSON gerado e salve dentro da pasta do projeto com o nome exato:
   ```text
   client_secret.json
   ```
   *(Veja o formato esperado em [`client_secret.example.json`](client_secret.example.json).)*

---

### 3. Autentique seu canal uma única vez

Execute no terminal dentro da pasta do projeto:

```bash
python auth_setup.py
```

- Seu navegador abrirá automaticamente pedindo permissão para o seu canal do YouTube.
- Após aprovar, será salvo localmente o arquivo `token.json` (renovado automaticamente).
- Se aparecer `Autenticado com sucesso no canal: <Nome do Seu Canal>`, está pronto!

---

### 4. Conecte ao seu Agente de IA (Antigravity, Claude Desktop, Cursor ou VS Code)

Adicione o bloco abaixo no arquivo de configuração MCP do seu cliente (substituindo o caminho pelo local onde você clonou o repositório):

```json
{
  "mcpServers": {
    "studiosguib-youtube-mcp": {
      "command": "python",
      "args": ["C:/caminho/para/StudiosGUIB-Youtube-MCP/server.py"]
    }
  }
}
```

> **Dica:** Você também pode customizar os caminhos das credenciais via variáveis de ambiente `YOUTUBE_CLIENT_SECRET` e `YOUTUBE_TOKEN_PATH` (ou arquivo `.env`).

---

## 💬 Exemplos de comandos que você pode pedir para a sua IA

Depois de conectar o MCP, basta conversar normalmente com o seu agente:

- *"Suba o vídeo `C:/videos/ep01.mp4` como Short agendado para amanhã às 18:00 BRT, com título 'O que aconteceria se a gravidade sumisse por 5 segundos? #shorts'."*
- *"Agende o vídeo longo `C:/videos/doc.mp4` para sexta-feira às 10:00, aplique a thumbnail `C:/videos/thumb.png` e já adicione título e descrição traduzidos em inglês (`en`)."*
- *"Suba a legenda `C:/videos/doc_en.srt` em inglês no vídeo `ID_DO_VIDEO`."*
- *"Poste um comentário-gatilho no vídeo `ID_DO_VIDEO` perguntando qual parte a galera mais gostou."*
- *"Liste os 10 últimos vídeos e agendamentos do meu canal."*

---

## 📊 Cota gratuita do YouTube Data API v3 (dicas úteis)

O projeto gratuito no Google Cloud fornece **10.000 unidades por dia** (renovadas à meia-noite no horário do Pacífico — **05h00 no horário de Brasília**):

- **Upload de vídeo (`videos.insert`):** `1.600` unidades (~6 vídeos completos/dia)
- **Thumbnail customizada (`thumbnails.set`):** `50` unidades *(requer Recursos Intermediários ativados no YouTube Studio; não disponível para Shorts via API)*
- **Tradução de título/descrição (`localizations`):** inclusa no upload ou `50` unidades para editar depois
- **Comentário do criador (`commentThreads.insert`):** `50` unidades

---

## 🔒 Segurança (MUITO IMPORTANTE)

- **Nunca suba `client_secret.json` nem `token.json` para o GitHub** — ambos já estão bloqueados no [`.gitignore`](.gitignore).
- Todas as credenciais ficam **100% locais na sua máquina**. Nenhum dado passa por servidores de terceiros.

---

## 🌍 English Quick Summary

**StudiosGUIB-Youtube-MCP** is a 100% free, open-source **Model Context Protocol (MCP)** server built by **StudiosGUIB** that lets AI agents (Antigravity, Claude Desktop, Cursor, VS Code) upload & schedule YouTube videos/Shorts, set `1280×720` thumbnails, upload `.srt` captions, inject multi-language titles/descriptions (`localizations`), and post creator comments directly via the official **YouTube Data API v3**.

1. `pip install -r requirements.txt`
2. Enable **YouTube Data API v3** in Google Cloud Console, create a **Desktop App** OAuth Client, and save it as `client_secret.json`.
3. Run `python auth_setup.py` once to authorize your channel.
4. Register `server.py` in your MCP client config.

---

## 📄 Licença

Distribuído sob a licença **MIT** — veja [`LICENSE`](LICENSE).  
Feito com ☕ e automação por **StudiosGUIB**.
