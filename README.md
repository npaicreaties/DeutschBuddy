DeutschBuddy Nieuws zonder AI

Upload de bestanden in deze ZIP naar je bestaande GitHub repository, met dezelfde mappenstructuur. Vervang index.html en update_news.py. Zet .github/workflows/news.yml en data/news.json op de genoemde paden.

Ga naar Settings > Actions > General > Workflow permissions en kies zo nodig Read and write permissions. Open Actions > Duits nieuws ophalen zonder AI > Run workflow. Daarna kan de refreshknop nieuwe artikelen toevoegen. De taak haalt daarna ongeveer elk uur RSS op; GitHub kan geplande taken vertragen.

De knop start zelf geen GitHub-taak: hij leest het laatst gepubliceerde JSON-bestand. Geen API-sleutel of AI nodig. Berichten zijn in origineel Duits en worden niet automatisch vereenvoudigd naar A1. Je archief staat in de lokale browseropslag en kan verdwijnen als je sitegegevens wist of een andere browser gebruikt. De oorspronkelijke nieuwsbron blijft gelinkt.
