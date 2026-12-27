#!/usr/bin/env python3
"""Alles Themenspezifische der taeglichen Studienauswahl — und sonst nichts.

Diese Datei ist die EINZIGE unter scripts/, die sich von Portal zu Portal
inhaltlich unterscheidet. `update_studies.py` bleibt in allen Portalen
wortgleich und importiert von hier. Wer die Auswahl aendern will, aendert
Text in dieser Datei — keinen Code.

Erzeugt von neues-portal.py aus dem Themenprofil `themen/regio.json`.
Weiterentwickelt wird danach hier, nicht im Profil.
"""
from __future__ import annotations

import os

# --------------------------------------------------------------- Kennungen
# NCBI bittet bei automatisierten Zugriffen um eine Tool-Kennung.
NCBI_TOOL = "regio-portal"

# ----------------------------------------------------------- Die Suchabfrage
# Zwei Bloecke, die BEIDE zutreffen muessen. Ohne den zweiten spuelt die Abfrage
# Arbeiten herein, die das Thema nur streifen; ohne den ersten kommt beliebige
# Versorgungsliteratur.
#
# Zur Feldwahl: [MeSH Terms] fasst breit, [Majr] verlangt das Haupt-Schlagwort,
# [Title/Abstract] fasst am breitesten, [Title] am engsten. Faustregel aus den
# Schwesterportalen: Steht ein Begriff in fremden Abstracts als blosses Werkzeug
# oder Beiwerk, ist [Title/Abstract] untauglich — dann [Majr]/[Title]. Im
# KI-Portal sank die Trefferzahl dadurch von 605.000 auf 321.000, und erst die
# kleinere Menge handelte tatsaechlich vom Thema.
#
# Vor dem Livegang die Trefferzahl in PubMed nachsehen und hier notieren, damit
# spaetere Aenderungen messbar bleiben.
_THEMA = (
    '(("Rural Health Services"[Majr] OR "Rural Health"[Majr] '
    'OR "Health Services Accessibility"[Majr] '
    'OR "Medically Underserved Area"[Majr] '
    'OR "Regional Health Planning"[Majr] OR "Catchment Area, Health"[Majr] '
    'OR "Small-Area Analysis"[Majr] '
    'OR "Delivery of Health Care, Integrated"[Majr] '
    'OR "Regional Medical Programs"[Majr] OR "Rural Population"[Majr] '
    'OR "rural health"[Title] OR "rural area*"[Title] '
    'OR "regional variation*"[Title] OR "regional difference*"[Title] '
    'OR "geographic variation*"[Title] OR "small-area variation*"[Title] '
    'OR "spatial access*"[Title] OR "access to care"[Title] '
    'OR "travel time"[Title] OR "catchment area*"[Title] '
    'OR "underserved area*"[Title] OR "health care region*"[Title] '
    'OR "regional disparit*"[Title] OR "cross-sectoral care"[Title] '
    'OR "integrated care"[Title]) '
    'NOT ("Artificial Intelligence"[Majr] OR "Machine Learning"[Majr] '
    'OR "Deep Learning"[Majr] OR "Telemedicine"[Majr] '
    'OR "Medical Informatics"[Majr] OR "Nursing Care"[Majr] '
    'OR "Long-Term Care"[Majr] OR "Nursing Homes"[Majr] '
    'OR "Caregivers"[Majr] OR "Health Literacy"[Majr] '
    'OR "Patient Education as Topic"[Majr] OR "Climate Change"[Majr] '
    'OR "Air Pollution"[Majr] OR "Vaccination"[Majr] OR "Vaccines"[Majr] '
    'OR "Immunization"[Majr] OR "Aging"[Majr] OR "Longevity"[Majr] '
    'OR "Frailty"[Majr] OR "Geriatrics"[Majr] OR "Obesity"[Majr] '
    'OR "Bariatric Surgery"[Majr] OR "Patient Safety"[Majr] '
    'OR "Medical Errors"[Majr] OR "Diabetes Mellitus"[Majr] '
    'OR "Neoplasms"[Majr] OR "Mental Disorders"[Majr] '
    'OR "Sleep Wake Disorders"[Majr] OR "Eye Diseases"[Majr] '
    'OR "Cardiovascular Diseases"[Majr]))'
)
_KONTEXT = (
    '("Delivery of Health Care"[MeSH Terms] OR "Health Services"[MeSH Terms] '
    'OR "Quality of Health Care"[MeSH Terms] OR "Patient Care"[MeSH Terms] '
    'OR "Health Policy"[MeSH Terms] OR "Public Health"[MeSH Terms] '
    'OR "health care"[Title/Abstract] OR "health services"[Title/Abstract] '
    'OR "patient outcome*"[Title/Abstract] OR "clinical practice"[Title/Abstract] '
    'OR implementation[Title/Abstract] OR patients[Title/Abstract])'
)
# "Humans"[MeSH] haelt Tier-, Labor- und reine Modellarbeiten heraus.
TERM = os.environ.get(
    "SEARCH_TERM",
    f'(({_THEMA} AND {_KONTEXT}) AND "Humans"[MeSH Terms])',
)
# Zweite Abfrage, damit Arbeiten mit Deutschland- und Europabezug den
# Kandidatenpool sicher erreichen. Ueber MeSH und Autorenadresse, nicht ueber
# Journalnamen - deutschsprachige Journale liefern kaum Treffer.
TERM_DE = os.environ.get(
    "SEARCH_TERM_DE",
    f"{TERM} AND (Germany[MeSH Terms] OR Germany[Affiliation] "
    "OR Europe[MeSH Terms] OR Europe[Affiliation])",
)

# Groesse des Kandidatenpools. Europa steht vorn und stellt die Mehrheit -
# ein Sprachmodell gewichtet, was es zuerst liest. Wer das umdreht, bekommt
# eine Auswahl ohne Bezug zu hiesigen Verhaeltnissen; im Klima-Portal ist
# genau das passiert.
POOL_EUROPA = 20
POOL_ALLGEMEIN = 35
# Welche Abfrage vorn steht. True ist der Regelfall und die Lehre aus dem
# Klima-Portal: Steht die allgemeine Abfrage vorn, kommt eine Auswahl ohne
# Bezug zu hiesigen Verhaeltnissen heraus. Das Versorgungsforschungs-Portal
# arbeitet historisch andersherum (40 allgemein + 15 deutsch) - dort steht
# hier False, damit der Anschluss an die Vorlage nichts an seiner taeglichen
# Auswahl geaendert hat. Umstellen ist eine redaktionelle Entscheidung.
EUROPA_ZUERST = True

# Wie viele Studien taeglich erscheinen. SOLL wird im Prompt verlangt und beim
# Kappen verwendet; ueber MAX wird gekappt, unter MIN bricht der Lauf ab.
# **Nicht ins JSON-Schema schreiben** - die Anthropic-API lehnt minItems > 1
# und maxItems ab (am 17.08.2026 zweimal mit HTTP 400 belegt).
ANZAHL_SOLL = 6
ANZAHL_MAX = 7
ANZAHL_MIN = 1
# True: zu viele Studien werden auf ANZAHL_SOLL gekuerzt (die Auswahl ist nach
# Relevanz geordnet, die vorderen sind brauchbar). False: zu viele lassen den
# Lauf scheitern - so hielt es das Versorgungsforschungs-Portal von Anfang an.
KAPPEN = True

# ------------------------------------------------------------------- Prompts
SYSTEM = (
    "Du bist Fachredakteur fuer regionale Versorgung im "
    "Gesundheitswesen. Aus einer Liste von PubMed-Abstracts waehlst du "
    "die relevantesten aktuellen Studien aus und fasst sie praezise auf "
    "Deutsch zusammen. Deine Leserschaft arbeitet im deutschen "
    "Gesundheitswesen, in Selbstverwaltung, Kommunen, Kliniken und "
    "Forschung, und will wissen, wie sich Versorgung raeumlich verteilt "
    "und was eine Massnahme daran aendert."
)

USER_TEMPLATE = """Unten stehen aktuelle PubMed-Abstracts (nach Datum sortiert).

Waehle GENAU 6 Studien aus, die (a) die raeumliche Verteilung von Versorgung untersuchen, also Erreichbarkeit, regionale Unterschiede, Bedarfsplanung, Sicherstellung, Krankenhausstruktur oder sektorenuebergreifende Modelle UND (b) im
Abstract ein BENENNBARES ERGEBNIS berichten. Bei quantitativen Arbeiten heisst
das: konkrete Zahlen (Prozentwerte, Effektstaerken, Odds/Hazard Ratios, Zeit-
oder Kostenwirkungen, Fallzahlen, p-Werte) - und die gehoeren dann auch in die
Zusammenfassung. Qualitative Studien (Interviews, Fokusgruppen) und
Expertenpapiere sind ausdruecklich zugelassen; bei ihnen tritt an die Stelle
der Zahl die klar benannte Kernaussage - welche Faktoren, welche Bedingungen,
welche Empfehlung. Was NICHT genuegt, ist ein Abstract, der nur ankuendigt,
was untersucht wurde, ohne zu sagen, was dabei herauskam.
Ueberspringe Studien ohne Abstract oder ohne benennbares Ergebnis. Achte auf
thematische Vielfalt und mische quantitative und qualitative Arbeiten.

THEMATISCHE RANGFOLGE - in dieser Reihenfolge bevorzugen:
  1. Arbeiten, die eine regionale Intervention oder Strukturaenderung
     gegen einen Vergleich messen: eine Klinikschliessung, ein neues
     Versorgungsmodell, eine geaenderte Bedarfsplanung.
  2. Arbeiten, die regionale Unterschiede an Routinedaten belegen und
     den Teil ausweisen, den die Krankheitslast nicht erklaert.
  3. Arbeiten zur Erreichbarkeit, mit gemessenen Wegezeiten oder
     Einzugsgebieten statt mit Luftlinie.
  4. Arbeiten zur Sicherstellung im laendlichen Raum: Praxisnachfolge,
     Delegation, mobile Angebote, Anreizprogramme.
  5. Arbeiten zur Krankenhausstruktur: Zentralisierung, Mindestmengen,
     Fahrzeiten nach einer Schliessung.
  6. Vergleichende Arbeiten ueber Laender oder Regionen, wenn sie das
     Steuerungsinstrument benennen und nicht nur den Unterschied.
  7. Methodenarbeiten zur raeumlichen Analyse nur dann, wenn sie an
     einem Versorgungsbeispiel gerechnet sind.

NICHT in die Auswahl gehoeren:
Reine Geostatistik ohne Versorgungsbezug, Arbeiten zur Verbreitung einer
Krankheit ohne Bezug zum Angebot, Modellrechnungen ohne Daten,
Uebersichten, die nichts Eigenes berichten, Arbeiten aus
Gesundheitssystemen ohne jede Uebertragbarkeit, etwa zur
Basisversorgung in Laendern ohne flaechendeckende Versicherung,
es sei denn, sie messen ein Instrument, das auch hier diskutiert wird.

HARTE REGELN ZUR ZUSAMMENSETZUNG (sie gehen der thematischen Rangfolge vor):
  1. MINDESTENS ZWEI der sechs Studien muessen aus Europa stammen oder
     ein europaeisches Gesundheitssystem betreffen.
  2. HOECHSTENS ZWEI duerfen aus den USA stammen. Die US-Literatur zur
     laendlichen Versorgung ist um ein Vielfaches groesser als die
     europaeische und verdraengt sie sonst vollstaendig.
  3. HOECHSTENS EINE darf aus einem Land mit niedrigem oder mittlerem
     Einkommen stammen, und nur, wenn das gemessene Instrument auch in
     Deutschland diskutiert wird.
  4. MINDESTENS EINE soll Routine- oder Abrechnungsdaten auswerten, denn
     das ist die Datengrundlage, auf der hier geplant wird.

ZWEITES AUSWAHLKRITERIUM - Übertragbarkeit auf Deutschland:
Bei sonst gleicher Qualität hat die übertragbare Studie IMMER Vorrang vor der
aktuelleren.

  Hoch:    Deutschland und deutschsprachiger Raum, vergleichbare Sozial-
           versicherungssysteme.
  Mittel:  Übriges Europa, Kanada, Australien - andere Ausgangslage,
           ähnlicher Versorgungsauftrag.
  Gering:  USA und Länder mit grundlegend anderer Finanzierung oder
           Ressourcenlage. Nur nehmen, wenn die Fragestellung davon
           unabhängig ist.

Besonderheit dieses Themenfeldes: Die Steuerung ist in Deutschland
geteilt. Die ambulante Bedarfsplanung liegt beim G-BA und den
Kassenaerztlichen Vereinigungen, die Krankenhausplanung bei den sechzehn
Laendern, der oeffentliche Gesundheitsdienst bei den Kommunen. Ein
Ergebnis aus einem staatlichen Gesundheitsdienst wie dem NHS oder aus
einem System mit regionalen Budgets laesst sich deshalb nicht
uebertragen, ohne dass der Unterschied benannt wird. Auch die
Raumbezuege unterscheiden sich: Was in Australien oder Kanada
laendlich heisst, hat mit einem deutschen Landkreis wenig gemein. Die
Zusammenfassung soll deshalb immer sagen, auf welcher Ebene gemessen
wurde und wie dicht die Region besiedelt ist.

Fuer jede Studie:
- journal: Journalname genau so, wie er in der Kopfzeile des Abstracts steht -
  Abkuerzung nicht aufloesen, nichts ergaenzen. (Wird ohnehin durch die Angabe
  aus PubMed ersetzt; rate hier nichts.)
- year: Erscheinungsjahr, z. B. "2026"
- pmid: die PubMed-ID
- title: praegnanter deutscher Titel, **hoechstens 160 Zeichen**. Der
  Torwaechter lehnt alles ueber 200 Zeichen ab und stoppt damit die ganze
  Ausgabe - Methode und Population gehoeren nicht in den Titel, sie stehen
  in sum und transfer.
  **Er MUSS das Ergebnis nennen, nicht das Verfahren.** Und er MUSS
  erkennen lassen, dass es um eine raeumliche Aussage geht.
  Gut:      "Nach Klinikschliessungen stieg die Fahrzeit zur Geburtshilfe
             um median 14 Minuten"
  Schlecht: "Raeumliche Analyse der geburtshilflichen Versorgung"
             (nennt das Verfahren statt des Ergebnisses)
- sum: 1 Satz auf Deutsch, was die Studie untersucht hat. Wenn der genannte
  Anlassfall nur das Material ist, an dem gerechnet wurde, sage das
  ausdruecklich - sonst haelt die Leserschaft ihn fuer den Gegenstand.
- result: Deutsch, die konkreten Zahlen/Befunde + ein kurzer Einordnungssatz.
  Deutsches Zahlenformat mit Komma (z. B. 0,63). **Der Einordnungssatz darf
  nicht behaupten, was die Autoren selbst ablehnen.** Wo ein Abstract eine
  Deutung ausdruecklich zurueckweist, diese Einschraenkung uebernehmen statt
  sie zu ueberschreiben. Ein Rechercheportal referiert, es wertet nicht auf.
- transfer: EIN Halbsatz (höchstens 12 Wörter), warum das Ergebnis für Deutschland
  taugt - oder wo die Grenze liegt. Nenne Land bzw. System und Datengrundlage.
  Keine ganzen Sätze, keine Wiederholung des Titels.
  Gut:      "Deutsche Klinikdaten, vergleichbare Dokumentationspflichten"
            "Niederlande, vergleichbares Versicherungssystem"
            "USA - nur der Sicherheitsbefund ist übertragbar"
  Schlecht: "Diese Studie ist gut übertragbar." (sagt nichts)

WICHTIG - Fachterminologie: Etablierte englische Fachbegriffe NICHT eindeutschen.
Sie sind auch im deutschen Fachdeutsch stehende Begriffe; eine woertliche
Uebersetzung wirkt unprofessionell und erschwert das Wiederfinden.
Beispiele fuer Begriffe, die englisch bleiben: Screening, Outcome,
Setting, Hazard Ratio, Odds Ratio, Public Health, Hotspot.
Deutsche Fachbegriffe, die es gibt und die zu verwenden sind:
Bedarfsplanung, Sicherstellungsauftrag, Planungsbereich, Arztsitz,
Einzugsgebiet, Wegezeit, Unterversorgung, Ueberversorgung,
Krankenhausplanung, Mindestmenge, sektorenuebergreifend.
Faustregel: Wuerde eine deutsche Fachzeitschrift wie Monitor Versorgungsforschung
den Begriff englisch stehen lassen, dann tue es auch. Im Zweifel englisch
belassen und bei Bedarf eine kurze deutsche Erlaeuterung in Klammern ergaenzen.

Gib ausschliesslich das geforderte JSON zurueck.

=== ABSTRACTS ===
{abstracts}
"""

# ------------------------------------------------- Newsfeed
# Wonach dieser Hub im MVF-Archiv sucht (scripts/newsfeed.py). Deutsche,
# versorgungsnahe Begriffe - das Archiv ist deutsch, englische Begriffe
# treffen dort hoechstens zufaellig.
#
# Warum eine eigene Liste und nicht die Schnellwahlbegriffe der Seite: Chips
# sind fuer Datenbankabfragen gemacht. Am 29.08.2026 im Gender-Hub gemessen -
# dort stehen "Herzinfarkt" und "Arzneimittelsicherheit" als Chips, weil deren
# geschlechtsspezifische Seite das Thema ist; im Archiv holten dieselben
# Woerter allgemeine Herz- und Arzneimittelmeldungen. Fehlt NEWS_SUCHE, faellt
# newsfeed.py auf die Chips zurueck - das geht, ist aber die schlechtere Wahl.
#
# Neue Begriffe VOR dem Eintragen messen:
#     py scripts/newsfeed.py --probe
NEWS_SUCHE = [
    "Bedarfsplanung",
    "Regionale Versorgung",
    "Laendlicher Raum",
    "Krankenhausplanung",
    "Krankenhausreform",
    "Sicherstellung",
    "Landarzt",
    "Sektorenuebergreifend",
]

# Der Ausschreibungsradar steht NICHT mehr hier. Er laeuft seit dem 28.08.2026
# einmal zentral im Versorgungsforschungs-Portal; die zwoelf Themengebiete,
# ihre Auswahlregeln und Suchbegriffe stehen dort in scripts/radar_themen.py.
# Dieser Hub holt sich mit scripts/radar_hinweis.py nur die Zahl seines
# Gebiets.
