# Design

## Context

¿Dónde estoy? (`f2-donde`, 09/12) saca 3 puntos de una foto con GeoCLIP y duda si alguno cae a más de 25 km del primero. Ver proposal.md, «Why».

## Goals / Non-Goals

**Goals:**
- Que un vídeo corto dé un solo sitio, o una duda, con la misma regla de los 25 km.
- Que cada paso se pueda explicar en la defensa y se pruebe sin GPU.

**Non-Goals:**
- Tocar el umbral de 25 km, el modelo o lo que dice Unlost con una foto.

## Decisions

Propuesta de Claude (12/12):

1. **Un fotograma por segundo, como mucho 10.** Un vídeo de gafas de unos segundos cambia de ángulo cada segundo, y GeoCLIP tarda poco por fotograma. Con más de 10 se reparten por todo el vídeo, para no gastar cupo de GPU con vídeos largos. Los fotogramas los saca OpenCV, que ya viene en Colab.
2. **Se junta por votación con el punto más probable de cada fotograma.** Para cada fotograma se cuenta cuántos caen a 25 km o menos de él (él incluido). El que tiene más es el centro, y con empate gana el de más probabilidad. Descartado hacer la media de las coordenadas, porque la media de dos ciudades lejanas puede caer en el mar. Descartado juntar los vectores de GeoCLIP, porque no se puede contar en una frase ni probar sin el modelo.
3. **Duda si no coinciden más de la mitad.** Es la misma idea que con la foto (los puntos tienen que caer juntos), pero entre fotogramas. Con 2 fotogramas tienen que coincidir los dos.
4. **Un vídeo de un solo fotograma se lee como una foto**, con sus 3 puntos, porque no hay con quién votar.
5. **Si no se puede leer ningún fotograma**, Unlost lo dice y pide una foto, sin nombrar ningún sitio.
6. **El mapa enseña un punto por fotograma**, el centro en rojo, para que se vea si coinciden. `pintar_mapa` pasa a aceptar cualquier número de puntos.
7. **Los fotogramas se guardan en `salidas/`**, en una carpeta con el nombre del vídeo, para poder enseñarlos en el cuaderno.

## Risks / Trade-offs

- Si el vídeo es todo del mismo sitio genérico, los fotogramas pueden coincidir en un sitio equivocado, como Brașov con la foto. → Se apunta como límite, igual que con la foto.
- Los vídeos de móvil pueden venir girados (metadato de rotación). OpenCV 4.5+ lo aplica al leer. → Se mira en Colab.

## Supuestos

1. Colab trae `opencv-python` instalado (`import cv2`).
2. Un vídeo de unos 10 s cabe en `ejemplos/` sin pasar de unos pocos MB.
