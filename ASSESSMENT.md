```
Dingen waar ik de meeste moeite in heb gestopt!!
-   app.py
    Flask geleerd van de Finance opdracht, wat ik nu opnieuw gebruik.
    Ik heb geprobeerd in deze file zoveel mogelijk web stuff daar te houden en de rest in andere bestanden.
    Ik vind het mooie juist dat alles zo georganiseerd is, dan is het ook makkelijk om een ding specifiek te veranderen

-   audio_analysis
    Hier heb ik librosa en pyloudnorm geleerd om audio te kunnen analyseren
    Dit is ook mijn main functie van mijn website. Buiten de code heb ik dus heel wat research gedaan om er achter te komen wat er geanalyseerd moet worden om tips te kunnen geven.
    pipeline.py is hier het belangrijkste bestand.

Overal heb ik ook wat moeite gestopt in het catogoriseren en opslitsen van bestanden.
```
```
Beslissingen!!

-   Hoe heb ik de tips aangepakt
    Ik besloot om de tips te hardcoden (de tekst is wel gegenereerd door AI). Ik twijfelde of ik een kleine LLM er in wou stoppen zodat de tips flexibeler en specifieker konden zijn over de data/results die de track terug gaf.
    Een LLM neemt natuurlijk wel veel geheugen in en kan de website heel sloom laten runnen.
    Dus ik vroeg AI naar mogelijke situaties en daarvoor tips te bedenken; website kan sneller runnen en tips zijn nog steeds voldoende kwaliteit.

-   Waarom 3 genres
    Eerst wou ik over alle genres tips geven, maar tijdens het onderzoeken voor analyses kwam ik al snel tegen dat genres natuurlijk erg van elkaar verschillen. Om het voor mezelf makkelijker te maken heb ik gekozen voor 3 genres (3 die ik veel luister).
    Anders als ik voor elke genre ging coderen was ik nog heel lang bezig.

-   Reference tracks
    Nadat ik mijn main functie (analyse) had geschreven vond ik dat er nog iets miste.
    Ik dacht namelijk dat artiesten binnen de genres hun eigen style hadden en dat iemand naar hun style wilt mikken.
    Daarom heb ik een referentie functie toegevoegd die de analyse aanpast op basis van zijn smaak.
    Zo heeft het project dus meer functies en kan de user meer met mijn site.
```