# Product

> Diseño institucional elegido el 6-dic-2026: `output/diseno/v2/exploracion-ihc.html`, con mapa refinado. Falta el diseño del usuario final; su acceso está desactivado. Las alternativas generadas fueron eliminadas. El resto del documento conserva el contexto funcional, sin certificar implementación ni aprobación del diseño rural.

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack
Static HTML/CSS/JS, no build step, for the prototype phase (user's choice on 5-dic-2026). Later phases plan a FastAPI backend serving the same pages as a PWA (`docs/producto/plan.md` §7).

## Users
- **Primary end user:** smallholder farmer or herder in Marcará (Carhuaz) or Yungay, Áncash, Peru, 2 500–3 500 m. Burns stubble or pasture in July–October to prepare land. Uses WhatsApp on an Android phone (often shared with family) [SUPUESTO]. Speaks Spanish and Áncash Quechua; some read little. Job: decide whether and when to burn tomorrow.
- **Paying client:** the disaster-risk officer of the Municipalidad Provincial de Carhuaz [POR VERIFICAR exact office name]. Works on a laptop at the office and on a phone in the field. Job: each afternoon in the dry season, decide which districts get a warning, perifoneo and brigade, and keep proof of having warned.
- **Evaluator audience:** hackathon jury, COER Áncash, press: must see why the 3 km model matters versus the free 27 km forecast.

## Product Purpose
Nina Willay ("aviso del fuego", Quechua [POR VERIFICAR]) tells people the afternoon before which districts will have an afternoon where an agricultural fire escapes easily, and prepares the municipality's warning ready to approve and send. Success: fewer escaped burns in pilot districts; warnings issued only where and when needed.

## Positioning
Runs the team's own Kaggle model, which turns the free GFS forecast (27 km) into humidity, temperature and wind at 3 km every hour, then into a fire-danger signal (FFWI). In the pilot zones the free forecast never flags danger (0 %); the model detects 65–86 % of dangerous hours (June 2024 vs WRF, `experiments/logs/p2_zonas_piloto.txt`). Peru has detection (heat spots) but no "when the fire escapes" warning.

## Operating Context
- Dry season July–October; burns usually at midday; message goes out at 18:00 the day before, only if tomorrow has danger.
- Farmer: rural sun, small screen, intermittent signal, hands busy. Municipality: office laptop, approves on phone.
- Pilot: provincia de Carhuaz (Marcará) + Yungay. Huaraz only as problem context.

## Capabilities and Constraints
- Model gives RH, T and wind U/V hourly at 3 km over a fixed Áncash domain only. No rain, gusts, fuel moisture.
- Farmer sees **2 levels** (tarde peligrosa / sin peligro). Municipality sees 3 colors + per-district confidence.
- Model trained on Feb–Jun; outside the dry season show an "out of season" notice.
- Prototype data: real model output from 2024 (`prototipo/datos/semaforo.json`), labeled as validation data, never as live forecast.

## Brand Commitments
- Name: Nina Willay (Quechua to be validated by speakers).
- Voice: risk language, never permission ("el fuego se escapa fácil", never "puedes quemar"); always offer an alternative action.

## Evidence on Hand
- `experiments/logs/p2_zonas_piloto.txt` (per-zone detection), `experiments/logs/p1_decision_quema_f_t3c.txt` (domain).
- Economic figures with sources: `docs/producto/analisis/producto_analisis_economico.md`.
- No real user interviews, testimonials, customers or prices exist: do not fabricate them.

## Product Principles
1. One decision per screen for the farmer.
2. The model sets the numbers; text and AI only explain and translate.
3. Honesty visible: data origin, freshness and confidence always shown.
4. Zero install, zero registration for rural users.

## Accessibility & Inclusion
Color plus word plus icon (never color alone); touch targets ≥ 48 px; body text ≥ 16 px; Spanish/Quechua switch and audio; usable in strong sunlight.
