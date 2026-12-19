# Ronda 5: lo que hacen los profesionales, y la única vía con efecto diario publicado (rebalanceo)
(19-dic-2026, 17:25 Madrid, escrito ANTES de calcular nada)

Mario: «qué opciones hay para mejorar la moneda; busca gente pro que diga cómo, con multiagentes». Seis agentes buscaron en
internet (flujos sistemáticos, gamma de dealers, liquidez, mesas de macro, forex, datos alternativos y aprendizaje
automático). La lista corta está en LISTA_CORTA.md. Solo una vía tiene efecto diario publicado, es nueva frente a las
~135 pruebas y se puede hacer con datos que ya están en el repo: la presión de rebalanceo de las carteras 60/40
(Harvey, Mazzoleni y Melone 2025, «The unintended consequences of rebalancing», NBER w33554). No es el «fin de mes» ya
probado: es el signo y el tamaño de lo que los fondos tienen que vender o comprar.

## Datos (ya en estudio-base)
Bolsa: NASDAQCOM (rendimiento diario). Bono: DGS10, rendimiento ≈ −8,5·Δy + y/252. El paper usa futuros del S&P y del
10 años; aquí índice al contado y bono sintético (se dice como límite).

## H1. Rebalanceo por umbral (cada día)
- Cartera 60/40 simulada: el peso de la bolsa deriva con los rendimientos y vuelve al 60 % cuando se aleja más de δ.
  Señal = media de (peso − 60 %) al cierre de t para δ = 0,1 %, 0,2 %, …, 2,5 % (25 carteras), estandarizada con su pasado
  (expansiva, mínimo 500 días).
- Hipótesis (signo fijado): señal alta (bolsa sobreponderada, los fondos tienen que vender) → menos on en t+1 a t+3.
- Objetivo principal: signo de la suma de la nota v2.1 de t+1 a t+3 (swing). Secundario: el día t+1 con los pesos del PR 9,
  y la pata de bolsa sola (columna rv), porque el efecto publicado es de bolsa.

## H2. Rebalanceo de fin de mes con signo (4 días al mes)
- Días objetivo: los 4 últimos días hábiles de cada mes. Señal al cierre de la víspera: ventaja de la bolsa sobre el
  bono en lo que va de mes (puntos porcentuales).
- Hipótesis: bolsa por delante → menos on ese día; por detrás → más on. Umbral descriptivo fijado: ±3 puntos.

## Método y criterio
Logística de una variable hacia delante por años (entrenamiento desde 2007, prueba 2012–2026), con el signo impuesto
(si el coeficiente sale al revés se usa la constante). Referencia: la constante del entrenamiento (la base), no la moneda.
α = 0,05/2 = 0,025 por hipótesis (el objetivo principal de cada una); bootstrap por bloques de 4 semanas (H1) y por meses
(H2), 2000 réplicas. Aprueba con mejora de Brier > 0, p < 0,025 y mejora en 2012–19 y en 2020–26.
Efecto esperado (del agente, a partir del paper): 1,5–3 puntos en la cesta entera para H1; 5–8 puntos en esos 4 días
para H2. Potencia: H1 detecta ≥ 4–5 puntos; H2 (unos 700 días) ≥ 7–8. Es decir: si el efecto es el publicado, H1
probablemente NO se verá aunque exista; H2 está en el límite. Se dirá así.
Lo que apruebe va en sombra, sin tocar el informe sin el «sí» de Mario.
