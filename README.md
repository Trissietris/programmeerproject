# MIXHULP
```
Mixhulp (gemaakt door Tristan Kler)

Mixhulp is een website voor beginnende producers die beter willen worden in het mixen en masteren van tracks.
Upload je track en mixhulp geeft je tips over mixing, details en grafieken van jouw track.
Ook geeft mixhulp je de mogelijkheid om reference tracks te gebruiken, zodat je je favoriete liedjes kan uploaden en daarmee je track kan vergelijken.

Om mixhulp te gebruiken hoef je alleen een audio bestand up te loaden op de website.
Als je reference tracks wilt gebruiken hoef je ook alleen audio bestanden up te loaden.

Deze website is mogelijk door Librosa (https://librosa.org), een python library die audio verwerkt en data daarvan maakt.
Pyloudnorm hielp ook bij het verwerken van audio data. (https://github.com/csteinmetz1/pyloudnorm)
De tips, CSS en JS is gemaakt door Anthropic. (2025). Claude 5.5 Sonnet.
Flask is gebruikt voor de website (https://flask.palletsprojects.com), een python library die website frameworks inlaad.
ffmpeg is gebruikt om de audio in te laden (https://www.ffmpeg.org), een python library die audio kan verwerken.

https://youtu.be/qd1UcDzg-Bg
Link voor video ^^^
```
# USAGE
## --- VOORPAGINA ---

![image info](./pictures/front_page.png)
```
Op de voorpagina kan je uit 3 genres kiezen; House, UKG, Speed garage.
Ook is er een mogelijkheid om reference tracks up te loaden, zodat de analyse zich aanpast op jouw favoriete liedjes.
Na het kiezen van een genre kan je een track uploaden.
```


## --- REFERENCE TRACKS ---

![image info](./pictures/references.png)
```
Hier kan je per genre 3 tot 10 tracks uploaden om een referentie in te stellen.
References worden mbv cookies opgeslagen tot een jaar, dus je kan gewoon wegklikken en weer terugkomen.
Als je weer af wilt van de reference tracks kan je klikken op 'terug naar standaard' naast de genres.
```


## --- RESULTS ---

![image info](./pictures/results1.png)
```
Bij de resultaten vind je allerlei info van je track.
Ook kan je kiezen of jouw track een alleen gemixt of of het al een gemasterde track is.
```
![image info](./pictures/results2.png)
```
Hier worden de tips weergegeven, werkpunten zijn niet zo serieus, maar als er een probleem is laat de website het je wel weten.
```


## --- STATS & EXTRA ---

![image info](./pictures/stats1.png)
![image info](./pictures/stats2.png)
```
Naast tips zijn er ook visuele grafieken gemaakt van jouw track.
Dit is puur om te zien hoe jouw track er visueel uitziet en geeft geen extra inzicht in jou track.
```