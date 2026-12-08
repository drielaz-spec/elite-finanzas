---
name: munequitos-3d-sin-creditos
description: "Hace shorts y reels verticales (1080x1920) de MUÑEQUITOS 2D (cabeza de frijol, palitos, caras que cambian, ropa de época) dentro de un MUNDO 3D con tinta negra, colores saturados, fondo desenfocado y una toma continua donde la cámara se desliza. Todo se dibuja con código (three.js + Remotion) en tu computadora: 0 créditos, sin generadores de video con IA y sin cara. Activar con 'muñequitos en 3D', 'short animado sin cara', 'hazlo sin créditos', 'cartoon 3D', 'personajes 2D en mundo 3D', 'historia animada con muñequitos', o cuando se pida un video animado de una historia sin gastar créditos. NO sirve para 3D realista ni para editar un video donde alguien habla a cámara."
argument-hint: "[guion o historia]"
---

# Muñequitos 2D en mundo 3D, sin créditos

Todo se dibuja con código en la computadora de quien usa la skill. No se usa ningún generador de video ni de imágenes: el costo es 0 créditos.

Basada en la skill gratuita «Claude Animated Shorts» de Mr omi (licencia MIT, ver `LICENSE` y `LEEME.md`). El motor del look es suyo; esta versión trae el proyecto listo para usar, 5 escenas de muñequitos listas para copiar y la guía en español.

## Qué trae esta carpeta
- `proyecto-base/`: el proyecto de Remotion que se copia UNA vez a la carpeta de trabajo de la persona.
  - `src/motor/`: el motor del look. No se toca sin razón: `ink.ts` (tinta), `shade.ts` (dos tonos), `cardshade.ts` y `toon.ts` (personajes), `lensblur.ts` (desenfoque), `grade.ts` (color), `lights.ts`, `paint.ts` (texturas pintadas), `build.ts` (Batch, boxGeo, lam, quad), `cast.ts` (Actor, Fx, Pool), `story.ts` (ayudas de tiempo que usa el motor), `world.ts` (el mundo del puente).
  - `src/escenas/`: **5 escenas de muñequitos listas para copiar**, cada una en su carpeta con su `mundo.ts` (set, personajes, cámara) y su componente (la cadena de efectos):
    1. `puente/` (composición `Puente`): soldados que marchan sobre un puente colgante junto al río. Es el corto completo de Mr omi (67 s) y usa `motor/world.ts` y `motor/story.ts`.
    2. `fonda/` (`Fonda`): un puesto de hamburguesas de 1954 con 8 batidoras; la cámara entra por la ventana (9,5 s). Es la escena de prueba de la instalación.
    3. `jurado/` (`Jurado`): una sala con el botón LANZAR, el chat que a todo dice sí, un jurado de clientas y la jueza con el mazo. La cámara viaja con la voz: `t.json` trae un guion de ejemplo con el segundo de cada palabra; cámbialo por los tiempos de tu voz.
    4. `comisaria/` (`Comisaria`): muñecos de palito en bucle de 3 s: el policía, el vecino con el periódico y la floristería. El último cuadro empalma con el primero. Trae un subtítulo de una palabra de ejemplo (`WORDS` en `Comisaria.tsx`): cámbialo por tu guion o apágalo con `PROPS='{"nosub":true}'`.
    5. `calle/` (`Calle`): una muñequita y un robot de cajas en sets cortos. Por defecto sale la calle de colores (`fuera`); trae además bus, cartel, sofa, celular, lupa, bolsa, levanta, mostrador, remate y trato. Se elige el set con `PROPS='{"shot":{"s":"bus","n":90,"talk":"","who":"t","cue":[]}}'` delante del comando de render.
  - `src/Root.tsx`: donde se registra cada escena.
  - `scripts/stills.mjs` (fotos fijas) y `scripts/clip.sh` (video).
- `INSTALAR.md`: la guía de instalación paso a paso. Síguela si el proyecto todavía no está instalado.
- `referencias/`: la biblia de estilo y los reportes medidos de Mr omi (movimiento, profundidad, texturas, personajes, luz, contornos y color), más su guía original en inglés.

## Antes de empezar: ¿ya está instalado?
Busca la carpeta de trabajo (por defecto `~/munequitos-3d`). Si no existe o no tiene `node_modules`, sigue `INSTALAR.md` y renderiza la escena de prueba (`Fonda`) ANTES de hacer una escena nueva. Si la prueba no sale, no sigas: arregla eso primero.

## Versiones OBLIGATORIAS
Con versiones nuevas la cadena de efectos sale en blanco (solo se ve el cielo). `package.json` ya las trae fijas: remotion y @remotion/* 4.0.290, three 0.175.0, @react-three/fiber 9.1.2, @react-three/postprocessing 3.0.4, postprocessing 6.37.2, react y react-dom 19.1.0. **No actualices nada**, aunque npm lo sugiera.

## Render
Siempre desde la carpeta de trabajo:
- Fotos fijas para revisar: `node scripts/stills.mjs <Escena> out/foto_ 0,100,200 0.5` (1 a 3 s por foto).
- Video: `bash scripts/clip.sh <Escena> <desde> <hasta> out/video.mp4 [escala]`. Escala 1 = 1080x1920; 0.5 para revisar rápido.
- No uses `npx remotion render`: con este motor es mucho más lento. El clip va cuadro por cuadro.

## Cómo se hace un video
1. **Historia y datos con fuente.** Una historia real con causa y efecto que se pueda ver. Escribe los datos con su fuente arriba del guion. Nada de cifras inventadas: si un número no tiene fuente, se pregunta o se saca.
2. **Guion simple.** Gancho con el dato más fuerte en la primera frase, 2 a 4 momentos que suben, el giro y el cierre. Frases cortas que se puedan narrar. Si la persona tiene una palabra para pedir comentarios, el cierre la pide.
3. **Biblia de la escena:** época, lugar, paleta, utilería que se nombra, quién aparece y con qué cara. Muéstrasela a la persona antes de programar.
4. **Mundo**: elige de las 5 escenas la que más se parezca a tu historia, copia su carpeta con otro nombre, renombra el componente y regístralo en `src/Root.tsx`. Después cambia el set, los personajes y la cámara:
   - El set se arma con cajas, cilindros y quads.
   - Las texturas se pintan en canvas con `ctex`: madera con veta, azulejos, asfalto, letreros con texto real de la época.
   - Lo que se nombra en la voz tiene que verse. Si la voz dice ocho batidoras, en pantalla hay 8.
   - Los interiores van en un Batch con `build(R, false)`, sin sombra, para que se lean.
   - El cielorraso y el techo van en `MeshBasicMaterial` crema; si no, salen grises.
5. **Personajes** (`toon.ts`, Outfit):
   - Sombreros: `fedora`, `paper`, `cap`, `hair`, `melena`, `tophat`, `bonnet`, `shako`.
   - Traje con camisa y corbata: `tie: "#c8312a"`.
   - Caras: neutral, stern, grin, laugh, whistle, nervous, shock, relief, dazed…
   - La reacción cae de 0 a 3 cuadros antes de la palabra que la provoca.
   - Las tarjetas miran a la cámara y llevan sombra de contacto (`fxContact`).
6. **Cámara** (`KEYS` en `mundo.ts`):
   - Una toma continua con llaves suavizadas de 18 a 40 cuadros y una deriva mínima: nunca queda quieta.
   - La cámara puede atravesar ventanas: los parantes van lejos del eje.
   - `cInf` define el desenfoque: primeros planos 12 a 14, planos medios 10, planos generales 0 a 6.
7. **Primer plano desenfocado** en más o menos 1 de cada 3 planos: un objeto cerca del lente (en `fonda`, la bandeja de malteadas).
8. **Bucle de calidad, OBLIGATORIO antes del video entero:**
   - Primero fotos fijas, después un clip de 3 s a escala 0.5.
   - Míralos tú (abre las fotos) y compáralos con lo que pide la biblia: textura, color, utilería, vestuario, desenfoque y ritmo de cámara. Corrige tema por tema.
   - Muéstrale el clip a la persona y produce el resto solo con su OK.
9. **Video final:** `bash scripts/clip.sh <Escena> 0 <último cuadro> out/final.mp4 1`.
10. **Voz, subtítulos y música:** esta skill entrega el video animado sin sonido. Si la persona te pasa su voz grabada (mp3 o m4a), ajusta la duración de la escena a la voz (30 cuadros = 1 s) y únelos con ffmpeg. Si no, que lo arme en su editor de siempre. Gancho en pantalla de 2 a 5 palabras durante los primeros 2 s; sonidos graves (golpe sordo, swish), nada agudo.

## Reglas que no se rompen
- Cero créditos: nada de generadores de video o imagen.
- No toques `src/motor/` para arreglar una escena: arregla la escena.
- Antes de decir «listo», abre tú mismo las fotos fijas y el clip. Si sale todo blanco o solo el cielo, revisa las versiones de `package.json`.
- Historia, personajes y voz son siempre propios de la persona. Las referencias de Mr omi son para estudiar el look, no para copiar contenido.

## Lo que todavía no hace
Los personajes no sostienen objetos con la mano, y no hay voz ni música automáticas (ver paso 10). El puente busca unos adornos opcionales en `public/bridge/kenney/` (paquetes gratuitos de Kenney); si no están, avisa en la consola y sale igual. Probado en Mac con chip Apple; en Windows no se ha probado.
