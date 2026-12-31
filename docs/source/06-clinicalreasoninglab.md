## 6. ClinicalReasoningLab

**GitHub-Beschreibung** — Simulated clinical interviews with auditable evidence, longitudinal patient records and independently scored report drafts.

**Erste Demo.** Ein virtueller Patient kennt mehr als die initiale Beschreibung verrät. Der Besucher vergleicht zwei Interviews mit demselben verdeckten Patientenprofil. Nach Ende werden ausgelassene Fragen, unbelegte Befunde und Unterschiede zwischen Hypothesen und tatsächlich vorliegenden Beobachtungen sichtbar.

```mermaid
sequenceDiagram
    participant P as Patientenmodell
    participant I as Interview
    participant G as Fachregeln
    participant R as Bericht
    participant E as Prüfer
    P->>I: Freigegebene Ausgangsdaten
    I->>G: Bisherige Beobachtungen
    alt Eskalationsregel aktiv
        G->>R: Abbruchgrund und Übergabe
    else Interview zulässig
        loop Bis Budget oder Stopp
            I->>P: Zulässige Frage
            P->>I: Verfügbare Antwort
            I->>G: Pflichtfelder und Stopp prüfen
        end
        I->>R: Freigegebene Fakten und Hypothesen
    end
    R->>E: Entwurf mit Quellen
    P->>E: Verdeckte Referenz nach Abschluss
```

### Interne Daten und Adapter

```json
{
  "episode_id": "sim-042-v2",
  "patient_group": "sim-042",
  "as_of": "2026-03-08T10:00:00Z",
  "observations": [
    {"id": "o1", "kind": "reported_symptom", "term": "cough", "state": "reported", "source": "q1"},
    {"id": "o2", "kind": "measurement", "term": "temperature", "value": 37.2, "unit": "Cel", "observed_at": "2026-03-08T09:00:00Z", "source": "sim-device-1"}
  ],
  "missing": ["symptom_duration"],
  "hypotheses": [],
  "report_status": "draft"
}
```

Dieses interne DTO ist keine vollständige FHIR-Ressource. [FHIR R4 Observation](https://hl7.org/fhir/R4/observation.html) für Messungen, [DiagnosticReport](https://hl7.org/fhir/R4/diagnosticreport.html) für Befundgruppen, QuestionnaireResponse für Antworten und Provenance für Herkunft abbilden. LOINC für geeignete Messcodes, UCUM für Einheiten, DICOM für Bilder, ICD-10-GM für dokumentierte Diagnosen. SNOMED CT und UMLS nur entsprechend Nutzungsrechten. Bei Forschungsverbünden OMOP als gesonderte Ausgabeschicht prüfen.

| Datenbereich | Sichtbarkeit | Prüfung |
|---|---|---|
| Patientensimulator | nur Antwortdienst | Fakten eingefroren, gleiche Frage liefert konsistente Antwort |
| Aktueller Besuch | Interview und Bericht | nur bis zum Stichtag bekannte Beobachtungen |
| Referenzdiagnose und Pflichtliste | ausschließlich Scorer | vom Modellprozess getrennte Ablage |
| Vergleichsfälle | nur freigegebene Trainingskohorte | kein gleicher Patient, keine spätere Information |
| Befundentwurf | Reviewansicht | Satz → Beobachtung, Quelle oder explizite Hypothese |

### Experiment C1 – Fragenauswahl

1. Mit [Synthea](https://synthetichealth.github.io/synthea/) FHIR-Beispieldaten erzeugen. Für standardisiertes Fragen und Antworten [DDXPlus](https://arxiv.org/abs/2205.09148) separat adaptieren. Keine automatische Gleichsetzung beider Kodierungen.
2. Fallzustand von einem deterministischen Simulator verwalten. Ein optionales Sprachmodell variiert nur den Wortlaut. Es darf keine neuen Tatsachen hinzufügen.
3. Kontrollgruppe mit fester Reihenfolge gegen fachlichen Entscheidungsbaum, Bayes-Informationsgewinn und constrained LLM vergleichen. Später Contextual Bandits, MCTS oder POMDP unter identischem Fragenbudget testen.
4. Je Fall nach 3, 5 und 10 Fragen den Recall der vorab als erforderlich markierten Informationen messen. Eine fachlich gebotene Eskalation beendet den Dialog sofort. Keine Belohnung für Weglassen von Pflichtfragen.
5. Bei fehlender unabhängiger fachlicher Annotation die Ergebnisse als Simulator- oder Schemaabdeckung kennzeichnen. Eine Modellbewertung allein reicht nicht für medizinische Validität.

### Experiment C2 – Vergleichsfälle und Hypothesen

Gower-Distanz für gemischte strukturierte Daten, Jaccard für Symptomsets, Cosinus für Text, Dynamic Time Warping für vergleichbare Zeitreihen, später Contrastive Learning mit getrennten Patienten. Bei fehlenden Modalitäten nur verfügbare Gewichte normieren und eine Mindestabdeckung verlangen. Für den Similarity Score

$$
S(i,j)=\frac{\sum_m w_m a_m s_m(i,j)}{\sum_m w_m a_m}
$$

ist $a_m$ nur dann eins, wenn beide Fälle für Modalität $m$ vergleichbar sind. Bei Nenner null gibt es keinen Treffer. Unterschiede und fehlende Modalitäten neben jedem Treffer anzeigen. Vergleichsähnlichkeit ist keine Diagnosewahrscheinlichkeit.

Baselines sind logistische Regression, Naive Bayes und CatBoost. Vergleiche anschließend ein allgemeines kleines Sprachmodell mit [MedGemma](https://developers.google.com/health-ai-developer-foundations/medgemma/model-card) bzw. [MedGemma 1.5 4B](https://developers.google.com/health-ai-developer-foundations/medgemma/model-card-v1.5). Eine deutschsprachige Eignung separat prüfen. Leitlinienversion und Geltungsbereich erfassen. Literatur, Patientenaussage und objektive Messung bleiben unterschiedliche Belegtypen.

### Experiment C3 – Befundentwurf

Der Bericht enthält Anlass, Anamnese, dokumentierte Beobachtungen mit Zeit und Einheit, offene Punkte, getrennte Hypothesen samt Gegenargumenten und Reviewstatus. Runden erst bei Anzeige. Testmutationen vertauschen Negation, Seite, Zeitraum oder Einheit. Ein späterer negativer Test darf einen früheren Bericht nicht verändern. Fachlich nicht abgesicherte Aussagen markieren oder entfernen.

| Messgröße | Vertrag |
|---|---|
| Required evidence recall@5 | Anteil belegter Pflichtinformationen nach fünf Fragen, pro Fall mitteln |
| Critical omission rate | Fälle mit mindestens einer ausgelassenen kritischen Information unter entsprechend annotierten Fällen |
| Unsupported finding rate | unbelegte Beobachtungssätze geteilt durch alle behaupteten Beobachtungssätze |
| Top-3 Recall | richtige Simulationsreferenz unter drei Hypothesen, getrennt von Befundqualität |
| Burden und Coverage | Fragen, Wiederholungen, Abbrüche, korrekte Eskalationen und Enthaltungen |

**Erweiterungen.** [PTB-XL](https://physionet.org/content/ptb-xl/) für EKG mit Signalbaseline und 1D-CNN. [MedMNIST](https://medmnist.com/) für kleine Bildtests, später MONAI, nnU-Net, Swin UNETR, MedSAM oder MedSigLIP. [GraSCCo](https://zenodo.org/records/11502329) für deutsche synthetische Dokumente. [MIMIC-IV-Note](https://physionet.org/content/mimic-iv-note/) und MIMIC-CXR sind gesonderte zugangsbeschränkte Forschungsstrecken. Keine Daten, Ableitungen oder Prompts daraus im öffentlichen Repo oder externen Standard-Logging. [PhysioNet-Vorgaben](https://physionet.org/news/post/llm-responsible-use/) beachten.

**Literatur.** [AMIE, Nature 2025](https://www.nature.com/articles/s41586-025-08866-7) motiviert die Dialogbewertung. [KlinikeBench](https://arxiv.org/abs/2609.38480) beschreibt 333 fachlich erstellte Aufgaben mit getrennten virtuellen Patienten und Werkzeugen. [Beyond the Chief Complaint](https://arxiv.org/abs/2612.46587) behandelt die Auswahl informativer Fragen. [ReXErr](https://arxiv.org/abs/2409.10829) liefert eine Vorlage für kontrollierte Berichtsfehler.

**Abnahme.** Die öffentlichen Fixtures enthalten keine realen Patientendaten. Bei einer fehlenden Einheit darf kein normaler oder auffälliger Messwert behauptet werden. Jeder Beobachtungssatz hat eine nachvollziehbare Quelle. Alle vordefinierten Eskalationsfälle müssen die Simulation regelkonform stoppen. Das ist eine Softwareprüfung und keine klinische Zulassung. Vor realer Nutzung Zweckbestimmung, [DSGVO insbesondere Art. 9](https://eur-lex.europa.eu/eli/reg/2016/679/oj/deu) und [MDCG 2019-11 Rev. 1](https://health.ec.europa.eu/system/files/2025-06/mdcg_2019_11_en.pdf) gesondert bewerten.

