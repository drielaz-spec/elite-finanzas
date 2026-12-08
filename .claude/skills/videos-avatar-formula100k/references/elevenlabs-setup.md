# ElevenLabs — Setup TTS (voz clonada)

La voz vive en ElevenLabs porque el clone de Hedra sonó robótico en pruebas (2026-05-21).
Hedra se queda solo para imagen (Nano Banana Pro I2I) + lip-sync (Omnia, default).

## Si ya tienes voz clonada 

Solo necesitas dos cosas en `.env`:

```bash
ELEVENLABS_API_KEY=sk_…
ELEVENLABS_VOICE_ID=…   # el voice_id de tu voz clonada
```

Para encontrar el voice_id:
1. Login en https://elevenlabs.io/app/voice-lab
2. Click en tu voz
3. El UUID está en la URL o se copia con el botón "Copy ID"

## Si nunca has clonado tu voz

1. **Plan**: Starter ($5/mes) o superior — el free no permite clone.
2. **Voice Lab** → "Add Voice" → "Instant Voice Cloning":
   - Subir 1-3 minutos de audio limpio de tu voz (sin música, sin ruido).
   - Nombre: el tuyo.
3. Una vez creada, copia el voice_id.

## Voice settings recomendados para reels en español neutro

```
ELEVENLABS_MODEL_ID=eleven_multilingual_v2
ELEVENLABS_STABILITY=0.40            # bajo = más expresivo
ELEVENLABS_SIMILARITY_BOOST=0.85     # alto = más fiel a tu voz original
ELEVENLABS_STYLE=0.50                # medio = energía natural
ELEVENLABS_USE_SPEAKER_BOOST=true
```

## Costos

Plan Creator ($22/mes) = 100k caracteres ≈ 90 minutos de audio.
Un reel de 60s ≈ 150 palabras ≈ 900 caracteres. ~110 reels al mes sin tocar el límite.

## Errores comunes

| Error | Solución |
|---|---|
| `401 Unauthorized` | Regenerar key en https://elevenlabs.io/app/settings/api-keys |
| `429 Too Many Requests` | Plan Starter permite 2 paralelos; Creator 5; Pro 10. Reducir paralelismo o subir plan. |
| Voz suena robótica | Bajar `stability` a 0.35, subir `style` a 0.55. Si persiste, re-clonar con audio más limpio. |
| Voz suena muy actuada | Subir `stability` a 0.50, bajar `style` a 0.40. |
