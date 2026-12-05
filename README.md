# Kaloriju skaititajs

Django timekļa lietotne kaloriju uzskaitei. Laboratorijas darbs Nr. 2, variants 3.

## Ko var izdarit

- pievienot apestos produktus pa edienreizem (brokastis, pusdienas, vakariņas, uzkoda) - kalorijas tiek apreķinatas pec gramiem
- pievienot aktivitates (soļošana, skriešana, riteņbraukšana, peldešana, speka treniņš) - sadedzinatas kalorijas apreķina pec formulas MET x svars x stundas
- redzet dienas kopsavilkumu: merķis, uzņemts, sadedzinats, cik vel atlicis
- parslegties starp dienam un skatit pedejo 7 dienu grafiku
- pievienot savus produktus un mainit svaru / dienas merķi

Dinamiskie elementi (JavaScript): skaitļi "saskaitas" lapas ieladešanas laika, progresa josla un grafika stabiņi izaug, kalorijas tiek paraditas jau rakstot forma (pirms saglabašanas), paziņojumi pazud pec dažam sekundem.

## Palaišana

```
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Pec tam atvert http://127.0.0.1:8000/

Testi: `python manage.py test tracker`

## Tehnoloģijas

Python, Django, SQLite, HTML, CSS, JavaScript
