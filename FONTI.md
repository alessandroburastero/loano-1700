# Fonti, crediti e licenze del nuovo visore

La ricerca storica resta in [loano-1700-luoghi-e-fonti.md](loano-1700-luoghi-e-fonti.md). Qui c'è solo ciò che è stato aggiunto o trasformato.

| Elemento | Origine | Grado | Licenza |
| --- | --- | --- | --- |
| Impronte di case e monumenti | `Loano.glb`, da dati © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) | P la posizione, I la divisione in case e la presenza nel 1700 | ODbL: vale anche per `generatore/dati/*.json` |
| Altezze, aperture dei monumenti, cinta, ulivi, cipressi e barche latine | `Loano.glb`, modello originale | I, salvo quanto indicato nelle schede | non dichiarata dal progetto originale |
| Monti | [AWS Terrain Tiles](https://registry.opendata.aws/terrain-tiles/), `textures/rilievo.bin` | rilievo attuale | vedi pagina della fonte |
| Spiaggia, suolo del borgo, greto, sentieri, campi, boschi | calcolati | I | |
| Superfici e cieli | [Poly Haven](https://polyhaven.com/license), tramite [Savona 1525](https://github.com/mirkodandrea/savona-1525/blob/main/FONTI.md) | | CC0 |
| Coppi | calcolati da `generatore/coppi.py` | I | |
| Stanze dietro le finestre | immagini generate con intelligenza artificiale | I | |
| Botti, casse, reti, panni, tende, barche | analogia con altri borghi liguri | I | |

## Ipotesi da verificare
- **Persiane.** Le fonti divulgative non concordano sulla data: [Wikipedia, Persiane alla genovese](https://it.wikipedia.org/wiki/Persiane_alla_genovese), [Wikipedia, Persiana](https://it.wikipedia.org/wiki/Persiana_(architettura)), [LiguriaDay](https://liguriaday.it/2025/10/04/gioxie-persiane-veneziane-curiosita-tipiche-imposte-genovesi/). Qui le ha circa un terzo delle case; le altre hanno imposte di legno o nessuna chiusura.
- **Coppi e ardesia.** La ripartizione è quella del modello originale; non è stata trovata una fonte specifica per Loano.
- **Portico di Casa Richeri.** Profondità portata da 1 a 3,4 m perché si legga come portico.
- **Letto del Nimbalto.** Mostrato in magra, con il mare solo alla foce.
- **Duomo.** Dodici lati secondo due fonti, dieci secondo altre schede.

Il codice del generatore e del visore viene dalla skill `ricostruzione-storica-3d`, nata con Savona 1525.

## Verzi, Borgata Chiesa

- La [tesi dell'Università di Genova, pp. 3–4](https://unire.unige.it/bitstream/handle/123456789/4171/tesi19020395.pdf?group=an&isAllowed=y&sequence=1#page=5) riporta la descrizione del 1624 di Giovanni Ambrogio Paneri. Navata unica, coro a ponente, Madonna col Bambino e piazza sul poggio sono documentati. Dipinto, alzati, campanile e aperture sono interpretazioni.
- Il [SIUSA](https://siusa-archivi.cultura.gov.it/cgi-bin/siusa/pagina.pl?Chiave=31887&TipoPag=prodente) documenta la podesteria di Pietra e l'aggregazione a Loano nel 1878.
- Il [punto di riferimento sul sagrato](https://maremontanarunningpark.com/poi/chiesa-di-santa-maria-delle-grazie/) è a 44.157304 N, 8.235048 E. Ingombri e tracciato del Nimbalto semplificati da [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Confronto visivo con Esri World Imagery. Quote moderne da AWS Terrain Tiles, spianata adattata. Le case, la viabilità e le colture nel 1700 sono ipotetiche.
- Il modello GLB incorpora le texture del progetto. Per rigenerarlo seguire le istruzioni in testa a `generatore/verzi.py` dalla cartella `generatore`, creando prima la directory `cache`.
