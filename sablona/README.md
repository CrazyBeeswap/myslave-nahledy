# Šablona MySlave „před a po“

Agent nepíše HTML. Napíše jen `<slug>/data.json`, pushne ho a GitHub Actions („Vyrobit před a po“) vyrobí:

| Soubor | Co to je |
|---|---|
| `<slug>/index.html` | posuvník před/po (počítač i mobil) – **tento odkaz jde klientovi** |
| `<slug>/web/` | celý nový web s žlutým pruhem „Náhled návrhu“ |
| `<slug>/porovnani.jpg` | obrázek před/po do e-mailu nebo tištěného dopisu |
| `<slug>/img/` | stažené fotky firmy (i z http://) a snímky obrazovky |
| `<slug>/render.log` | `ok`, nebo seznam fotek, které se nepodařilo stáhnout |

Lokální test bez internetu: `python3 sablona/render.py <slug> --local` (fotky jako cesty k souborům, `stary_web_snimky` s hotovými snímky).

## data.json

Povinné je všechno bez „(volit.)“. Texty jen z jejich webu, nic nevymýšlet. `foto` = adresa fotky z jejich webu (http i https).

```json
{
  "theme": "remeslo | kov | stavby | voda",
  "barva": "#D2601A",                       // akcent z jejich loga, tmavý dost pro bílý text
  "firma": "Truhlářství Šot",
  "znacka": "Š",                            // písmeno do značky, když nepoužijeme logo
  "logo": "(volit.) adresa loga – jen když je ostré a hezké",
  "podtitul": "Nábytek na míru · Třemošná",
  "claim": "zakázková výroba a montáž nábytku",       // do <title>
  "popis": "1–2 věty do meta description",
  "telefon": "728 882 357", "telefon_href": "+420728882357",
  "dalsi_telefony": [{"kdo": "Servis – Jan Novák", "cislo": "…", "href": "+420…"}],   // (volit.)
  "email": "lew28@seznam.cz",
  "adresa": "Žichlice 104, 330 11 Třemošná", "adresa_popis": "(volit.) Provozovna",
  "provozovatel": "Martin Šot", "ico": "(volit.)", "rok": "2026",
  "cta_horni": "(volit.) Nezávazná poptávka", "cta_mobil": "(volit.) Poptat",

  "hero": {
    "eyebrow": "Truhlářství Martin Šot",
    "nadpis": "Nábytek, který sedí <em>na milimetr</em>",   // služba + přínos, <em> = barevně
    "text": "2–3 věty: co dělají, kde, pro koho",
    "cta": "Poptat nábytek na míru",
    "chips": ["3 krátká fakta z jejich webu"],
    "foto": "nejlepší fotka jejich práce", "foto_alt": "…",
    "foto2": "(volit.) druhá fotka do rohu",
    "badge_nadpis": "(volit.) Žichlice u Třemošné", "badge_text": "Plzeň-sever a okolí"
  },
  "sluzby_nadpis": "…", "sluzby_text": "…",
  "sluzby": [{"nazev": "Kuchyně na míru", "text": "…", "foto": "(volit.)"}],     // ideálně 2, 5 nebo 3+dalsi
  "dalsi": {"nazev": "A také", "polozky": ["…"]},                                // (volit.) doplní mřížku
  "postup_nadpis": "…", "postup_text": "…",
  "postup": [{"nazev": "…", "text": "…"}],      // (volit.) JEN když postup popisují na webu, 4 kroky
  "galerie_nadpis": "…", "galerie_text": "…",
  "galerie": [{"foto": "…", "popis": "krátký popisek"}],   // (volit.) 3–8 fotek, 5+ = velká mozaika
  "onas": {"foto": "(volit.)", "nadpis": "…", "odstavce": ["…"], "fakta": [{"hodnota": "1995", "popis": "založení"}]},  // (volit.)
  "info": [{"nadpis": "Otevírací doba", "odstavce": ["…"], "radky": [["Po–Pá", "7–16"]]}],      // (volit.) ceník, otevírací doba, oblasti, záruky…
  "kontakt_nadpis": "…", "kontakt_text": "…",
  "form_moznosti": ["…"],                                  // výběr „Co potřebujete“
  "form_pole": [{"label": "Výrobní číslo", "placeholder": "…", "full": false}],   // (volit.) pole z jejich formuláře
  "form_placeholder": "…",

  "stary_web": "http://www.nabytek-sot.cz/",
  "stary_bez_https": true,                  // ukáže „⚠ Nezabezpečeno“ na obrázku
  "domena": "nabytek-sot.cz",
  "problemy": ["4 ověřená zjištění o starém webu, krátce"],
  "prinosy": ["4 přínosy nového webu, krátce"],
  "ms_kontakt": "petr@myslave.cz · myslave.cz", "ms_email": "petr@myslave.cz"
}
```

Témata: `remeslo` (dřevo, truhláři, tesaři, nábytek), `kov` (zámečníci, strojírny, kovovýroba), `stavby` (stavby, střechy, zednictví), `voda` (instalatéři, topení, plyn, elektro).
