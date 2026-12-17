# DeutschBuddy Nieuws: drie edities per dag

Nieuwe versie zonder microfoon, met tabs **ochtend, middag, avond** en tot vijf unieke nieuwsberichten per editie.

## Installeren op bestaande GitHub Pages
1. Pak dit ZIP-bestand uit.
2. Upload/vervang in je repository `npaicreaties/DeutschBuddy` deze bestanden op hun bestaande paden: `index.html`, `update_news.py`, `data/daily-news.json`, `.github/workflows/morning-news.yml`.
3. Let op: `data/daily-news.json` bevat aanvankelijk geen artikelen. Bewaar de mapstructuur, upload niet alleen de ZIP.
4. Ga naar **Settings > Secrets and variables > Actions > New repository secret**. Naam: `OPENAI_API_KEY`. Waarde: je eigen OpenAI API-sleutel. Deze kost geld bij gebruik. Zet hem nooit in `index.html` of openbare bestanden.
5. Ga naar **Settings > Actions > General > Workflow permissions** en geef `Read and write permissions` als dat nodig is om het JSON-bestand bij te werken.
6. Ga naar **Actions > DeutschBuddy nieuws per dagdeel > Run workflow**. Handmatig starten werkt vanaf 07.00 uur Nederlandse tijd. Controleer de log en daarna de nieuwssectie.

## Schema en grenzen
- Automatische runs rond **07:15, 12:15, 18:15 Nederlandse tijd**, met zomertijdcorrectie. GitHub Actions kan vertraging hebben.
- Ochtend: berichten gepubliceerd vanaf 00:00; middag: vanaf 07:00; avond: vanaf 12:00. Een artikel wordt niet opnieuw gebruikt in een andere editie van dezelfde dag.
- Selectie: nieuws van Duitse RSS-bronnen met aantoonbare Duitse of internationale relevantie. AI maakt drie korte A1-zinnen, Nederlandse vertaling, woorden en quiz. Links verwijzen naar de bron.
- Bij minder dan vijf passende berichten toont de app het werkelijke aantal. De app verzint geen nieuws. Als een bron of AI faalt, blijft de laatst opgeslagen editie zichtbaar of verschijnt een foutmelding.
- De eerste live update kan pas plaatsvinden na upload, secretconfiguratie en een geslaagde workflow. Alleen `Commit changes` voor HTML activeert de automatisering niet.
