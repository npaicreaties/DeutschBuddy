# DeutschBuddy Nieuwseditie

Deze versie focust volledig op vijf Duitse ochtendnieuwsberichten op A1-niveau. Microfoon, spraakherkenning, gesprekken en losse lesquiz zijn verwijderd. Elk nieuwsbericht heeft een Nederlandse vertaling, drie woorden, quiz en bronlink.

**Publicatie:** vervang in je bestaande GitHub-repository het bestand `index.html` door de nieuwe versie. Behoud `update_news.py`, `data/daily-news.json` en `.github/workflows/morning-news.yml`.

**Belangrijk:** De app wordt niet vanzelf actueel door alleen het HTML-bestand te uploaden. Voor automatische updates moet de GitHub Actions-workflow draaien met een `OPENAI_API_KEY` als repository secret. Zonder deze configuratie toont de app een duidelijke melding. De workflow kiest alleen echte berichten van dezelfde kalenderdag en publiceert pas bij vijf geschikte berichten. GitHub Actions kan later dan gepland starten. API-gebruik kan kosten veroorzaken.

# DeutschBuddy: dagelijks Duits ochtendnieuws

Dit is een werkend **deploybaar project**, maar automatische updates beginnen pas na publicatie en configuratie. Er zijn geen voorbeeldnieuwsberichten als actuele berichten verzonnen.

## Inhoud
- `index.html`: iPhone-vriendelijke webapp, inclusief de bestaande les, chat, spraak en een nieuwe sectie met vijf ochtendartikelen.
- `update_news.py`: haalt RSS van tagesschau, Deutschlandfunk en ZDFheute op, filtert op de **lokale publicatiedatum** en relevantie voor Duitsland, kiest vijf verschillende berichten en laat een AI die omzetten naar A1-Duits, Nederlandse vertaling, woorden en vraag.
- `.github/workflows/morning-news.yml`: automatische GitHub Actions-run om circa **07.10 Europe/Amsterdam** (cron om 05:10 en 06:10 UTC, met lokale tijdcontrole voor zomertijd). GitHub-schedules kunnen vertragen.
- `data/daily-news.json`: publiceerbare nieuwsgegevens. Start bewust leeg.

## In gebruik nemen
1. Maak een **GitHub-repository** en upload de inhoud van deze map, inclusief de verborgen map `.github`.
2. Ga in GitHub naar **Settings → Secrets and variables → Actions → New repository secret**. Maak `OPENAI_API_KEY` met je eigen API-sleutel. **Zet deze sleutel nooit in HTML of een openbare repository.** API-gebruik kan kosten veroorzaken.
3. Ga naar **Settings → Pages** en publiceer vanaf de `main`-branch, root. Wacht tot je HTTPS-site bereikbaar is.
4. Ga naar **Actions → DeutschBuddy ochtendnieuws → Run workflow** om de eerste update te proberen. De handmatige run werkt ook buiten 07:00 uur, maar kiest alleen berichten van dezelfde kalenderdag.
5. Open de HTTPS-site in Safari op de iPhone. Kies **Deel → Zet op beginscherm**.
6. Controleer de Actions-logs bij ontbrekend nieuws of een fout. Geef GitHub Actions zo nodig **Read and write permissions** onder Settings → Actions → General.

## Grenzen en betrouwbaarheid
- Vijf berichten worden alleen gepubliceerd wanneer er **minstens vijf passende artikelen zijn die sinds 00:00 lokale tijd die dag zijn verschenen**. Bij minder artikelen, mislukte feeds of een AI-fout blijft de vorige editie staan, met een zichtbare oude datum.
- Het model krijgt alleen RSS-titel en korte RSS-beschrijving, geen volledige betaalde artikelen. De AI kan fouten maken: lees bij twijfel de oorspronkelijke bron.
- Automatische bronselectie gebruikt trefwoorden en is dus niet perfect; wereldnieuws zonder duidelijke Duitse link kan soms worden gemist.
- De inhoud is voor persoonlijk, niet-commercieel gebruik. tagesschau vermeldt gebruiksvoorwaarden voor RSS-publicatie. Gebruik geen volledige originele artikeltekst; toon alleen korte eigen samenvattingen en links. Controleer voorwaarden van andere bronnen bij bredere verspreiding.
- Dit is een webapp, geen native App Store-app. iOS-browserondersteuning voor spraakherkenning varieert. Dicteren via het iPhone-toetsenbord blijft mogelijk.
- De keukentafelgesprekken zijn nog **scriptgestuurd** en geen onbeperkte AI-agent.
