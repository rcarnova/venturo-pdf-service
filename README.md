# Venturo PDF Service

Microservizio Flask per generare PDF carosello con Space Grotesk e branding Venturo.

## Struttura

```
venturo-pdf-service/
├── app.py
├── requirements.txt
├── Procfile
├── railway.toml
├── fonts/
│   ├── SpaceGrotesk-Bold.woff2
│   ├── SpaceGrotesk-Regular.woff2
│   ├── SpaceGrotesk-Medium.woff2
│   └── SpaceGrotesk-Light.woff2
└── assets/
    └── logo-venturo.webp
```

## Setup

1. Copia i font nella cartella `fonts/`
2. Copia il logo in `assets/logo-venturo.webp`
3. Deploy su Railway

## Deploy su Railway

1. Vai su railway.app → New Project → Deploy from GitHub
2. Seleziona questo repo
3. Railway fa tutto automaticamente

## API

### GET /health
Verifica che il servizio sia attivo.

### POST /generate-pdf
Genera il PDF del carosello.

Body:
```json
{
  "slides": [
    { "slide": 1, "titolo": "Titolo slide", "testo": "Testo della slide" },
    { "slide": 2, "titolo": "Titolo slide", "testo": "Testo della slide" },
    ...
  ]
}
```

Risponde con il file PDF binario.
