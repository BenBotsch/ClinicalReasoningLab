# ClinicalReasoningLab · Forschungs- und Implementierungsleitfaden

**Welche fünf Fragen decken die meisten erforderlichen Informationen ab, ohne Sicherheitsregeln zu verletzen?**

GitHub-Portfolio von Ben Botsch · Stand 31. Dezember 2026 · Technischer Entwurf für ein eigenständiges Repository

Die Python-Beispiele in Lesereihenfolge in eine gemeinsame Datei `demo.py` übernehmen und mit `python demo.py` unter Python 3.12 ausführen. Die Assertions prüfen kleine konstruierte Fälle. Die vollständige Anwendung und die wissenschaftlichen Vergleiche sind geplant. Messwerte in Rechenbeispielen sind keine Projektergebnisse. Quellen und Paper sind bei den jeweiligen Methoden verlinkt.

1. [Ziel und Fachverfahren](#1-ziel-und-fachverfahren)
2. [Vertiefung und Referenztests](#2-vertiefung-und-referenztests)
3. [Architektur und Module](#3-architektur-und-module)
4. [Datenverträge und API](#4-datenverträge-und-api)
5. [Benchmark und Aktualisierung](#5-benchmark-und-aktualisierung)
6. [Betrieb und Sicherheit](#6-betrieb-und-sicherheit)
7. [Umsetzungsplan und Abnahme](#7-umsetzungsplan-und-abnahme)

## 1. Ziel und Fachverfahren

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

## 2. Vertiefung und Referenztests

### Welche Information stand beim Interview zur Verfügung?

Ein simulierter Befund wird um 09:00 erhoben, um 11:00 freigegeben und um 13:00 korrigiert. Beim Replay um 10:00 darf er nicht erscheinen. Um 12:00 ist nur die erste freigegebene Version verfügbar. Ein Export der letzten Version allein wäre für die Studie ungeeignet.

```mermaid
flowchart TD
    S["Synthetische Fallakte"] --> F["Versionen und Verfügbarkeit"]
    F --> V["Ansicht zum Interviewzeitpunkt"]
    V --> A["Beobachtungen und Antwortzustände"]
    A --> D["Berichtsentwurf"]
    D --> P["Jede Aussage im Ausgangsmaterial suchen"]
    V --> Q["Pflichtinformationen im Bericht suchen"]
    P --> R["Fehlerliste mit Schweregrad"]
    Q --> R
    G["Isolierte Goldannotation"] --> Q
```

| Objekt | Fachfelder | Grenze |
|---|---|---|
| Encounter | patient_group, encounter_id, started_at, cutoff, language | keine späteren Visiten |
| ObservationVersion | id, revision, effective_at, available_at, status, value, unit, missing_reason | Zeit und Verfügbarkeit getrennt, keine erfundenen Standardwerte |
| Question | concept_id, text, allowed_answers, priority, burden, stop_rule | Freitext vom Nutzer bestätigen lassen |
| Claim | source_ids, polarity, temporality, certainty, experiencer | Familienanamnese und eigene Beobachtung auseinanderhalten |
| GoldChecklist | required, critical, alternatives, adjudication | nur im Prüfer nach Abschluss zugänglich |

Die [FHIR-R4-Definitionen](https://www.hl7.org/fhir/R4/observation-definitions.html) unterscheiden fehlende Werte und tatsächliche Beobachtungswerte. Ein Adapter darf einen fehlenden numerischen Wert nicht durch null als Messzahl ersetzen. FHIR-Profile und lokale Pflichtfelder separat validieren. Für die virtuelle Akte liefert [MedAgentBench](https://arxiv.org/abs/2501.14654) Anregungen zur Prüfung von Werkzeugaufrufen. Im MVP besteht ausschließlich lesender Zugriff auf synthetische Daten.

### Audit in zwei Richtungen

Die Arbeit [Omission Blindness in AI Clinical Notes](https://arxiv.org/abs/2608.31016) motiviert eine eigene Auslassungsprüfung. Ein Entwurf kann ausschließlich wahre Aussagen enthalten und dennoch einen wesentlichen Befund unterschlagen. Deshalb einen zweiten Prüflauf von der Referenz zum Text vorsehen.

Für die erforderlichen Konzepte $G$, nach $k$ Fragen bekannte Konzepte $A_k$ und im Bericht korrekt belegte Konzepte $B$ messe

$$
R_k=\frac{|A_k\cap G|}{|G|},\qquad
O_{report}=\frac{|(A_k\cap G)\setminus B|}{|A_k\cap G|}.
$$

$R_k$ misst den Interviewer, $O_{report}$ misst Verluste beim Schreiben. Bei leerem Nenner ist der Wert undefiniert. Mit fünf Pflichtkonzepten, vier erhobenen und drei übernommenen Informationen ergeben sich 80 % Interview-Recall, 25 % Schreibverlust und 60 % Gesamtabdeckung. Damit ist klar, welche Komponente verbessert werden muss.

### Ausführbare Zeit- und Vollständigkeitsprüfung

```python
def visible(events, cutoff):
    result = {}
    seen = set()
    for concept, collected, available, revision, value in events:
        if available < collected or (concept, revision) in seen:
            raise ValueError("invalid timeline")
        seen.add((concept, revision))
        if available <= cutoff and (concept not in result or revision > result[concept][0]):
            result[concept] = (revision, value)
    return {k: v for k, (_, v) in result.items() if v is not None}

def audit(required, available, report):
    known = set(available) & required
    supported = {k for k in report if k in available and report[k] == available[k]}
    return {"missing_interview": required - known,
            "missing_report": known - supported,
            "unsupported": set(report) - supported}

events = [("a", 9, 11, 1, 7), ("a", 9, 13, 2, 8), ("b", 9, 9, 1, False)]
assert visible(events, 10) == {"b": False}
assert visible(events, 12)["a"] == 7
assert visible(events, 13)["a"] == 8
check = audit({"a", "b", "c"}, visible(events, 12), {"a": 8})
assert check == {"missing_interview": {"c"}, "missing_report": {"a", "b"},
                 "unsupported": {"a"}}
```

Der Test verwendet diskrete Stunden und vorab normalisierte Werte. Für den realen Adapter Revision pro Beobachtungs-ID statt pro Begriff, Einheiten, Datentyp und Negation explizit vergleichen. Eine verweigerte Antwort bleibt im Ereignisprotokoll, ohne als klinisch negativer Befund zu gelten.

**Fachliche Abnahme.** Zwei Reviewer markieren bei geeigneter fachlicher Verfügbarkeit unabhängig die Pflichtkonzepte, akzeptable Alternativen und Schwere der Fehler. Konflikte dokumentieren und durch adjudizierte Referenzen auflösen. Bei fehlender unabhängiger Prüfung ausschließlich technische Simulatorergebnisse zeigen. Eine weitere Studie kann die Auswahlstrategie aus [Optimal Question Selection](https://arxiv.org/abs/2604.22067) als methodische Inspiration verwenden. Die dort untersuchte Fachdomäne ist nicht automatisch auf andere Bereiche übertragbar.

## 3. Architektur und Module

### Grenzen des Repositories

VoiceDesk liefert das Muster für Extraktion und Regeln. LexReason und dieses Repo teilen den Interviewzustand. Sicherheitsregeln und klinische Referenzen verbleiben lokal. Die Anwendung startet als modularer Monolith. Die Domäne bleibt unabhängig von UI, Datenbanken, Modellanbietern und Netzwerk. ResearchKit ist das im Portfolio vorgeschlagene gemeinsame Repository. Die Namen der Pakete und Schnittstellen sind Planungsentscheidungen.

```mermaid
flowchart TD
    UI["React oder CLI"] --> UC["Anwendungsfälle"]
    UC --> DOM["ClinicalReasoningLab Fachlogik"]
    UC --> PORT["Fachliche Ports"]
    IMP["Adapter und Strategien"] --> PORT
    BOOT["Composition Root"] --> IMP
    BOOT --> UC
    UC --> RK["ResearchKit Verträge"]
    RUN["Benchmark Runner"] --> UC
    RUN --> SC["Separater Scorer mit Referenzen"]
```

Die Pfeile zeigen Abhängigkeiten. Konkrete Adapter implementieren die Ports. Der Runner übergibt dem Scorer erst nach dem Abschluss unveränderliche Vorhersagen. Der Modellprozess erhält keinen Zugriff auf die versteckten Referenzen.

```text
ClinicalReasoningLab/
  apps/{cli/,api/,web/}
  src/clinicalreasoninglab/
    domain/{encounter/,patient_sim/,interview_policy/,report_audit/}
    application/{run_case.py,compare.py,export_report.py}
    ports/
    adapters/{synthea_fhir/,ddxplus/,local_llm/,terminology/}
    bootstrap/
  protocols/clinical.intake/v1/{protocol.yaml,metrics.yaml,splits.json}
  data/{manifests/,fixtures/}
  research/{papers/,hypotheses/,ablations/,findings/}
  tests/{unit/,contracts/,integration/,regression/,e2e/}
  reports/{figures/,tables/,limitations.md}
  docs/{architecture/,adr/,examples/,backlog/}
  .github/workflows/{ci.yml,benchmark.yml,release.yml}
  pyproject.toml · uv.lock · README.md · AGENTS.md
  MODEL_CARD.md · DATA_CARD.md · CITATION.cff · SECURITY.md · LICENSE
```

| Fachmodul | Schnittstelle | Erster Vertragstest |
|---|---|---|
| `encounter` | `RecordPort.as_of` | Zukünftige Werte ausblenden |
| `patient_sim` | `PatientPort.answer` | Negation bleibt im Replay stabil |
| `interview_policy` | `Policy.next_question` | Sicherheitsstopp vor Optimierung |
| `report_audit` | `ReportAuditor.audit` | Auslassung getrennt von Erfindung zählen |

**UI.** Die linke Spalte zeigt den Gesprächsverlauf, die Mitte nur verfügbare Beobachtungen, rechts stehen Entwurf und Quellen. Die Goldansicht öffnet erst nach Abschluss.

**ResearchKit.** Zuerst `bb-research-contracts`, `bb-research-bench` und `bb-research-testkit` als schmale Pakete. Optionale Bausteine für dieses Projekt sind interview, evidence, uncertainty. Eigene Lockdatei im Fachrepo, veröffentlichte Wheels statt relativer Pfade. Gemeinsame Schnittstellen als Protocols mit typisierten Eingaben und Ergebnissen. Eine neue Strategie bekommt einen freigegebenen [Entry Point](https://packaging.python.org/en/latest/specifications/entry-points/), eine unveränderliche ID, eine Version und einen Vertragstest. Keine Imports aus beliebigem Nutzertext. Änderungen vor Freigabe mit einem Mini-Lauf in jedem betroffenen Consumer testen. Der gemeinsame [uv-Workspace](https://docs.astral.sh/uv/concepts/workspaces/) bleibt auf die zentralen Pakete beschränkt.

### Design Patterns als konkrete Entscheidungen

| Problem | Muster | Umsetzung und Abnahmetest |
|---|---|---|
| Modell oder Datenbank wechseln | Ports & Adapters, Dependency Inversion | Domäne importiert keine Anbieter-SDKs. Derselbe Test läuft mit Fake und echtem Adapter |
| Algorithmen vergleichen | Strategy | Konfiguration wählt registrierte Strategie, gleiche Eingaben für alle |
| Objekte zusammensetzen | Composition Root und Factory | Nur `bootstrap/` erzeugt konkrete Clients. Keine global editierbare Registry |
| Teure Schritte wiederholen | Pipeline mit unveränderlichen Zwischenprodukten | Nach Parserwechsel werden nur abhängige Indizes und Ausgaben neu berechnet |
| Fachliche Fallzustände | State Machine | Ungültiger Übergang von Entwurf zu Veröffentlichung schlägt fehl |
| Lange Jobs | Command und idempotente Verarbeitung | Doppelte Jobzustellung erzeugt genau eine gültige Publikation |
| Seiteneffekte bei DB-Schreibvorgängen | Transactional Outbox bei asynchronem Betrieb | Status und Ereignis in gleicher Transaktion, Consumer dedupliziert |
| Externe Formate ändern sich | Anti-Corruption Layer | FHIR, DICOM, Gesetzes-XML und Simulatorformate an der Grenze übersetzen |
| Metriken und Limits | Decorator | Zeit und Speicher messen, ohne Modellcode zu ändern |
| Neue Algorithmen erproben | Shadow Mode und Feature Flag | Kandidat schreibt eigenen Ergebnissatz, keine Auswirkung auf Referenzentscheidungen |

Für lokale Experimente reicht ein Prozess mit CLI. Erst GPU-Auslastung, fehleranfällige Decoder oder besondere Datenrechte rechtfertigen getrennte Worker. Bei nicht vertrauenswürdigen Medien ist Prozessisolation von Beginn an einzuplanen.

## 4. Datenverträge und API

### Gemeinsames Datenmodell

```mermaid
erDiagram
    DATASET ||--o{ SPLIT : defines
    SPLIT ||--o{ RUN : supplies
    PROTOCOL ||--o{ RUN : governs
    COMPONENT ||--o{ RUN : implements
    RUN ||--o{ PREDICTION : produces
    RUN ||--o{ ARTIFACT : writes
    PREDICTION ||--o{ EVIDENCE : cites
    RUN ||--o{ SCORE : measures
    SCORE }o--|| METRIC : uses
    RUN ||--o{ REVIEW : receives
```

Das Diagramm zeigt die primäre Komponente eines Runs. Weitere Modelle, Promptversionen, Indizes und Simulatoren werden in einer Zuordnung `run_components(run_id, role, component_id, digest)` gespeichert. Eine Prediction kann mehrere Belege referenzieren. Den Katalog gemeinsam genutzter Belege über eine Zuordnungstabelle anbinden.

| Objekt | Pflichtfelder und Typen | Invarianten |
|---|---|---|
| DatasetManifest | id, revision, sha256, source_uri, license_ref, allowed_uses[], sensitivity, group_key, schema_rev | Herkunft und erlaubte Nutzung müssen geklärt sein |
| SplitManifest | id, dataset_digest, method, seed, partitions, exclusions, digest | Keine Gruppe in verschiedenen Partitionen |
| ComponentSpec | id, version, kind, entrypoint, digest, params, capabilities[], license_ref | Aufgelöste Konfiguration archivieren |
| Protocol | id, version, task, input_schema, label_schema, metric_specs[], budget, stop_rules | Keine nachträgliche Änderung beim Ergebnisvergleich |
| RunSpec | id, study_id, protocol_ref, components[], seed, split_ref, environment_ref, config_digest | ID für Ausführung, Fingerprint für Inhalt |
| Prediction | run_id, case_id, status, value, confidence, evidence_ids[], reason_code | Abstention hat leeren Wert und Grund, Erfolg hat wohldefinierten Wert |
| Evidence | id, source_snapshot, locator, extracted_at, valid_from, valid_to, relation | Locator verweist auf konkrete Passage, Region oder Zeitspanne |
| MetricSpec | name, version, unit, direction, population, aggregation, missing_policy | Grenzfälle und Nenner dokumentieren |
| Score | run_id, metric_ref, stratum, estimate, n, lower, upper, method | Fehlender Wert mit Grund, keine stillen Nullen |
| Artifact | id, uri, media_type, size_bytes, digest, access_class, retention | Vertraulichkeit des Ausgangsmaterials vererben |
| Review | artifact_digest, reviewer_role, decision, rationale, reviewed_at | Änderung am Dokument hebt Freigabe auf |

UTC-Zeitstempel in RFC 3339, lokale Rechtsdaten als Kalendertag mit Zuständigkeitsbereich, physikalische Größen immer mit Einheit. Konfidenz nur als Wahrscheinlichkeit kennzeichnen, wenn Ereignis, Referenzpopulation und Kalibrierung definiert sind. Geld in Minor Units oder Decimal, kein gerundeter Displaywert als Recheneingabe. Rohdaten, abgeleitete Tabellen und veröffentlichbare Zusammenfassungen getrennt speichern.

### Studienplan für dieses Repository

```json
{
  "schema_version": "1.0",
  "study_id": "cl-pilot-001",
  "protocol": "clinical.intake@1",
  "dataset": "clinicalreasoninglab-fixtures@1",
  "split": "patient_id@1",
  "group_key": "patient_id",
  "variants": [
    {
      "id": "fixed_order",
      "revision": "1"
    },
    {
      "id": "information_gain",
      "revision": "1"
    }
  ],
  "primary": "required_recall_at_five@1",
  "direction": "max",
  "seeds": [
    17,
    29,
    43
  ],
  "network": "disabled",
  "fixed": {
    "max_questions": 5,
    "language": "de",
    "allow_future": false
  }
}
```

Das Beispiel ist eine Konfigurationsvorlage. Vor Ausführung alle symbolischen IDs auf reale Versionen, Rechte und Hashes auflösen. Fixtures prüfen die Mechanik. Für aussagekräftige Messungen eigene Entwicklungs- und Testmanifeste einfrieren.

### Maschinenlesbares Minimalformat für Metriken

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "type": "object",
  "additionalProperties": false,
  "required": ["run_id", "metric", "n", "estimate", "status"],
  "properties": {
    "run_id": {"type": "string", "minLength": 1},
    "metric": {"type": "string", "pattern": "^[a-z_]+@[1-9][0-9]*$"},
    "n": {"type": "integer", "minimum": 0},
    "estimate": {"type": ["number", "null"]},
    "status": {"enum": ["ok", "undefined", "failed"]}
  },
  "if": {"properties": {"status": {"const": "ok"}}},
  "then": {"properties": {"estimate": {"type": "number"}, "n": {"minimum": 1}}},
  "else": {"properties": {"estimate": {"type": "null"}}}
}
```

Die vollständige Schemafamilie braucht zusätzlich Wertebereiche je Metrik, Strata, Intervallmethode und Fehlergründe. Zwischen `undefined` etwa bei fehlenden Positivfällen und einem technischen Fehler unterscheiden. Ein Importer validiert erst das Schema, dann Fremdschlüssel und domänenübergreifende Invarianten.

### Schnitte für API, CLI und MCP

| Operation | Schnittstelle | Semantik |
|---|---|---|
| Studie prüfen | `POST /v1/studies/validate` | Verweist auf bekannte Ressourcen, keine Trainingsausführung |
| Run starten | `POST /v1/runs` | Idempotency-Key pro Benutzer und Inhalt, 202 und Run-ID |
| Fortschritt | `GET /v1/runs/{id}/events` | SSE mit monotoner Sequenznummer und Resume |
| Unterbrechen | `POST /v1/runs/{id}/cancel` | Kooperativer Abbruch, keine Veröffentlichung halber Artefakte |
| Vergleichen | `POST /v1/comparisons` | Bei unpassenden Protokollen 409 mit Differenzliste |
| Freigeben | `POST /v1/reviews` | Digest, Rollenprüfung, Begründung und erwartete Revision |
| Bericht | `GET /v1/reports/{id}` | Nur autorisierte redigierte Ansicht, keine freien Dateipfade |

Die CLI ruft lokal dieselben Use Cases auf. Vorschlag für spätere Befehle ist `research validate study.json`, `research run study.json --offline` und `research compare A B`. MCP zunächst auf `list_protocols`, `get_run_summary` und `compare_runs` beschränken. Keine beliebigen Shell-Befehle, Datenbankabfragen oder Übergabe freier Server-URLs.

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Validated
    Validated --> Queued
    Queued --> Running
    Running --> Scored
    Running --> Failed
    Running --> Cancelled
    Scored --> Reviewed
    Reviewed --> Published
    Reviewed --> Rejected
    Failed --> [*]
    Cancelled --> [*]
    Published --> [*]
    Rejected --> [*]
```

Ein Retry ist ein neuer Versuch mit `parent_run_id`. Pro Versuch gelten eigene Artefaktpfade. Beim Wiederaufnehmen müssen Eingaben, Checkpointversion und Zustände der Zufallsgeneratoren passen. Für teure Jobs einen Lease mit Ablaufzeit und Heartbeat nutzen.

### Adaptive Interviews als gemeinsames Modul

Beide Anwendungen führen ein unveränderliches Protokoll aus Frage, Antwort, Zeitpunkt, Herkunft und Korrekturen. Ein neuer Widerspruch ersetzt die alte Angabe nicht stillschweigend. Der aktuelle Stand entsteht durch eine versionierte Projektion. Antworten sind mehrwertig, beispielsweise angegeben, verneint, unbekannt, abgelehnt, nicht erhoben oder widersprüchlich.

Für vorhandene Evidenz $E$, Zielvariable $Y$, Frage $q$ und Antworten $a$ gilt

$$
IG(q)=H(Y\mid E)-\sum_a P(a\mid E,q)H(Y\mid E,q,a).
$$

Normalisierte Informationsgewinne, Relevanz, Aufwand und Sensibilität ergeben die optionale Rangfolge

$$
U(q)=\alpha IG(q)+\beta R(q)-\gamma C(q)-\delta S(q).
$$

1. Fachregeln prüfen Abbruch, Eskalation und obligatorische Fragen vor jeder Optimierung.
2. Bereits beantwortete, verweigerte oder nicht zulässige Fragen entfernen. Widersprüche dürfen eine explizite Klärungsfrage auslösen.
3. Antwortverteilungen aus Trainingsfällen oder einem dokumentierten Simulator schätzen. Fehlen diese, mit einer fachlichen Prioritätenliste beginnen.
4. Eine Frage mit Grund, auswählbaren Antworten und „unbekannt“ anzeigen. Freitext wird als Vorschlag zur Bestätigung strukturiert.
5. Bei Budgetende ungeklärte Pflichtmerkmale sichtbar ausgeben. Das System kann sich enthalten.
6. Im Benchmark alle Strategien dieselben verdeckten Fakten abfragen lassen. Der Antwortsimulator sieht das Goldlabel nur, wenn für die Simulation zwingend erforderlich. Das interviewende Modell sieht es nie.

Beispiel mit fiktiven Werten. Zwei Fragen erzielen 0,40 und 0,34 normierte Information. Bei Aufwand 0,8 und 0,1 sowie Gewicht 0,2 und sonst gleichen Werten erhält die zweite Frage 0,32 statt 0,24. Eine verpflichtende Sicherheitsfrage hat unabhängig davon Vorrang.

### Datenbankkern für ein lokales Experiment

```sql
CREATE TABLE runs (
  run_id TEXT PRIMARY KEY,
  study_id TEXT NOT NULL,
  protocol_digest TEXT NOT NULL,
  split_digest TEXT NOT NULL,
  component_digest TEXT NOT NULL,
  seed INTEGER NOT NULL,
  attempt INTEGER NOT NULL CHECK (attempt > 0),
  state TEXT NOT NULL,
  UNIQUE(study_id, protocol_digest, split_digest, component_digest, seed, attempt)
);
CREATE TABLE predictions (
  run_id TEXT NOT NULL REFERENCES runs(run_id),
  case_id TEXT NOT NULL,
  group_id TEXT NOT NULL,
  status TEXT NOT NULL CHECK(status IN ('ok','abstain','failed')),
  value_json TEXT,
  reason_code TEXT,
  PRIMARY KEY(run_id, case_id),
  CHECK ((status = 'ok' AND value_json IS NOT NULL)
      OR (status <> 'ok' AND value_json IS NULL AND reason_code IS NOT NULL))
);
```

Für diesen Ausschnitt umfasst `component_digest` die aufgelöste Strategie einschließlich Konfiguration und Umgebung. Bei SQLite Fremdschlüssel pro Verbindung aktivieren. Vor Freigabe mit dem Splitmanifest abgleichen, ob alle erwarteten Fälle genau einmal vorliegen. Das SQL erzwingt keine gültige JSON-Struktur. Diese Prüfung übernimmt die Vertragsschicht.

## 5. Benchmark und Aktualisierung

### Was ein fairer Vergleich verlangt

Vor dem ersten Ergebnis die Hypothese, den Anwendungsbereich, Ausschlüsse, Mindestverbesserung, Primärmetrik und maximal akzeptablen Schaden festlegen. Protokolländerungen im Git-Verlauf begründen. Es gibt keinen fachübergreifenden Gesamtscore, der juristische Fehler gegen niedrigere GPU-Kosten verrechnet.

```mermaid
flowchart TD
    H["Hypothese und Budget einfrieren"] --> D["Datenrechte und Gruppen prüfen"]
    D --> V["Train und Entwicklung"]
    V --> K["Kandidat und Schwelle fixieren"]
    K --> T["Versiegelter Test mit Baseline"]
    T --> P["Paarweiser Vergleich und Fehleranalyse"]
    P --> G{"Kriterien erfüllt?"}
    G -->|Ja| R["Review und versionierter Bericht"]
    G -->|Nein| N["Negatives Ergebnis dokumentieren"]
    N --> H
```

| Suite | Zweck | Daten | Ausführung |
|---|---|---|---|
| smoke | Installation und Vertragsprüfung | kleine künstliche Grenzfälle | jeder PR, CPU, offline |
| regression | bekannte Fehler reproduzieren | öffentliche versionierte Fixtures | PR mit betroffenen Komponenten |
| development | Modellwahl und Ablationen | train/dev, beliebig oft, Tests protokolliert | manuell oder geplant |
| release | finale Aussage | zuvor unberührter Holdout | kontrollierter Releasejob |
| external | Übertragbarkeit | andere Quelle, Zeit, Einrichtung, Generator oder Klima | vor weitergehenden Aussagen |

Ein öffentlicher Test mit veröffentlichten Labels ist eine Regressionssuite. Für neue wissenschaftliche Aussagen jeweils frische oder extern verwaltete Testfälle vorsehen. Nach Sichtung fehlerhafter Testfälle betroffene Fälle ins Entwicklungsset der nächsten Generation überführen und die historische Auswertung erhalten.

### Einheit des Vergleichs

| Labor | Trenneinheit beim Split | Auswertung | Belastungstest |
|---|---|---|---|
| ClinicalReasoningLab | Patient und alle Besuche, ggf. Klinik | Patienten-Bootstrap | fehlende Einheiten, widersprüchliche Angaben |

Fälle mit mehreren Gruppenbezügen über verbundene Komponenten zusammenführen. Wenn eine Komponente fast den gesamten Datensatz umfasst, Aufgabe oder Datengrundlage ändern und die Einschränkung dokumentieren. Eine höhere Zahl an Einzelbildern ersetzt keine unabhängigen Ursprünge.

### Statistische Auswertung

Für gepaarte Scores $s$ pro unabhängiger Einheit $i$:

$$
\Delta=\frac{1}{n}\sum_{i=1}^{n}(s_{B,i}-s_{A,i}).
$$

Bei Kostenmetriken die gewünschte Richtung im Bericht ausdrücklich markieren. Beim Bootstrap dieselben gezogenen Gruppen für A und B verwenden. Nichtadditive Metriken wie PR-AUC auf den gezogenen Rohvorhersagen jeweils vollständig neu berechnen. Für zeitliche Abhängigkeiten Block-Bootstrap, für gepaarte binäre Ergebnisse bei unabhängigen Paaren McNemar, für viele bestätigende Vergleiche beispielsweise Holm-Korrektur verwenden. Konfidenzintervalle, Effektgröße und Fallanzahl ausweisen. Bei wenigen Gruppen Einzelergebnisse und Unsicherheit offenlegen.

- **Fehlerquoten.** Geplante Fälle bleiben im Nenner. Technische Abbrüche, fachliche Enthaltung und falsche Antworten getrennt ausweisen. Bedingte Qualität immer neben Coverage berichten.
- **Kalibrierung.** Brier Score als Mittel von $(p_i-y_i)^2$, Reliability Diagram und ECE mit vorab definierten Bin-Grenzen. Kalibrator auf separater Validierungsmenge fitten. Temperature Scaling, Platt Scaling und Isotonic Regression gegeneinander prüfen.
- **Unsicherheit.** Ensembles, MC Dropout und konforme Vorhersagemengen als optionale Strategien. Garantien konformer Verfahren hängen u. a. von der Austauschbarkeit der Daten ab. Bei Verteilungswechsel Abdeckung erneut messen.
- **Leistung.** Kaltstart separat, Warm-up fest, gleiche Parallelität und Batchgröße, GPU vor Zeitmessung synchronisieren. p50/p95, Durchsatz, Peak RAM/VRAM, Token, Modellgröße und Kosten pro erfolgreichem Fall berichten.
- **Stochastik.** Pilot mit mehreren Seeds, danach Stichprobenumfang nach beobachteter Streuung und kleinster relevanter Differenz planen. Bei RL zusätzlich Interquartilsmittel und Leistungsprofile nach [Agarwal et al.](https://arxiv.org/abs/2108.13264) prüfen.

### Ein neues Verfahren hinzufügen

1. Paper, Lizenz, behauptete Verbesserung, erwartete Fehler und Rechenbudget in `research/papers/` erfassen.
2. Eigenen Adapter mit stabiler ID schreiben. Trainingszugriff über separaten Fit-Port, Inferenz ohne Zugriff auf Labels.
3. Testfälle für leere Eingabe, falsche Version, Timeout, beschädigtes Artefakt und reproduzierbare Ausgabe ergänzen.
4. Identische Daten und Einstellungen auf der Entwicklungssuite wiedergeben. Erst nur eine Komponente wechseln.
5. Zwei Modi unterscheiden. Gleiche Ressourcen beantworten die Effizienzfrage. Gleiches Tuningbudget je Modell beantwortet die Frage nach bestmöglicher Leistung.
6. Schwellenwerte vor dem finalen Test sperren. Baseline und Kandidat im selben Laufkontext ausführen.
7. Ergebnis, Negativbefunde, Kosten, bekannte Grenzen und Migration dokumentieren. Erst nach fachlichem Review in die Referenzkonfiguration übernehmen.
8. Alte Gewichte, Container-Digests und Konfigurationen weiter referenzierbar halten, soweit die Lizenz es zulässt.

Bei einem Versionswechsel von Daten und Modell ein 2×2-Experiment mit altem und neuem Modell auf altem und neuem Korpus durchführen, sofern alle Kombinationen zulässig sind. Damit wird sichtbar, ob das Ergebnis auf bessere Daten oder einen Modellwechsel zurückgeht.

### Aktualisierung ohne Verlust historischer Vergleichbarkeit

Monatlich neue Arbeiten aus arXiv, ACL Anthology, OpenReview, Fachzeitschriften, Modellkarten und offiziellen Projektreleases sichten. Geänderte Gesetzesquellen bei einem späteren Aktualitätsversprechen häufiger auf erlaubtem Weg prüfen. Jeder Bericht nennt den letzten erfolgreich verifizierten Quellenstand. Eine fehlgeschlagene Synchronisation sichtbar markieren. Kein automatisches Umschalten auf einen neuen Stand.

| Registerfeld | Beispiel oder Regel |
|---|---|
| paper_id, revision, URL | stabile DOI oder arXiv-ID samt tatsächlich geprüfter Version |
| status | Preprint, begutachtete Veröffentlichung, offizielle Dokumentation, eigener Versuch |
| claim und task | konkrete widerlegbare Aussage für genau eine Aufgabe |
| code, weights, data | getrennte Verfügbarkeit, Herkunft, Lizenz, Zugang und Hash |
| protocol_match | gleiche Population, Splits, Informationslage, Metrik und Budget? |
| reproduction | ausstehend, teilweise, reproduziert, widersprüchlich oder blockiert |
| decision | übernehmen, als Alternative behalten, erneut prüfen oder verwerfen |
| revisit | Auslöser wie neue Gewichte, neuer Datensatz, Fehlerkorrektur oder Lizenzänderung |

Die in den Fachkapiteln verlinkten arXiv-Einträge sind Forschungsbeiträge. Veröffentlichungsstatus und Reproduzierbarkeit einzeln bewerten. Eine Publikation allein garantiert weder offene Gewichte noch weiterverteilbare Daten. Alle Links sind Rechercheeinstiege. Vor einer automatisierten Pipeline Zugänglichkeit, aktuelle Nutzungsrechte und konkrete Revision je Quelle fixieren.

## 6. Betrieb und Sicherheit

### Betriebsprofile

| Profil | Bestandteile | Zweck |
|---|---|---|
| CPU lokal | Python 3.12, uv, JSONL oder SQLite, kleine Fixtures, pytest | Jede Demo ohne externe Dienste |
| Einzelne GPU | PyTorch, optional llama.cpp oder Ollama, Modellcache, lokale Messung | Forschung auf der vorhandenen 8-GB-Karte |
| Team | FastAPI, PostgreSQL, Artefaktspeicher, MLflow, OpenTelemetry, React | parallele Studien mit Rollen |
| Skalierung bei Bedarf | isolierte Worker, Queue, Object Storage, Prometheus/Grafana, später Kubernetes | unabhängige Rechen- oder Vertrauensgrenzen |

Die vorhandene Quadro RTX 4000 und RTX 3050 einzeln profilieren. VRAM nicht als automatisch gemeinsamen Speicher planen. Mit CPU-Baselines, kleinen Embeddings, 4B-Quantisierung, kurzem Kontext und Batchgröße eins beginnen. Gewichte, KV-Cache, Aktivierungen und Treiber benötigen gemeinsam Platz. Keine generelle Zusicherung, dass eine bestimmte Variante auf 8 GB läuft. Kleine 2D-Datensätze, eingefrorene Encoder, LoRA/QLoRA und Gradient Accumulation priorisieren. Größere Diffusions- und Videoläufe optional. Ein OOM bleibt im Ergebnis als Ressourcenfehler sichtbar.

**Windows und Linux.** Plattformneutrale Pfade mit pathlib, UTF-8, UTC, reproduzierbare Pfadauflösung über Konfiguration. WSL2-Daten im Linux-Dateisystem halten, wenn viele kleine Dateien gelesen werden. CPU-Vertragstests unter Windows und Ubuntu. GPU-Performance nur innerhalb einer festen Rechnerklasse vergleichen. C++20, CMake, Conan und ONNX nur bei nachweisbarem Inferenzbedarf. Bei nativer Portierung Vorverarbeitung, Eingabe- und Ausgabetensoren mit dokumentierter Toleranz vergleichen.

### Datenfluss und Bedrohungsmodell

| Risiko | Kontrolle | Nachweis |
|---|---|---|
| Datenabfluss über Traces | Positivliste für Felder, keine Rohprompts, personenbezogenen Objekte oder Medien in Telemetrie | künstliche Marker dürfen in Logs und Reports nicht auftauchen |
| Anweisungen in Quellen | Quellen als Daten, getrennte Systemregeln, keine Werkzeugrechte im Extraktor | Dokument mit fremder Handlungsanweisung ändert keine Berechtigung |
| Unsichere Modellartefakte | versionierte erlaubte Quellen, Hash und Herkunft prüfen, bevorzugt Safetensors, keine unkontrollierte Codeausführung | beschädigter Download beendet Import vor Modellstart |
| Paketverwechslung | eindeutige Paketquelle, Lockfile, freigegebene Wheels, Abhängigkeitsprüfung | unbekannter Paketlieferant wird abgelehnt |
| Fremde Medien und Archive | isolierter Decoder, keine Netzrechte, Limits für Größe, Pfade, Auflösung und Rechenzeit | defekte Datei führt zu kontrolliertem Fehler |
| Zugriff auf fremde Fälle | objektbezogene Autorisierung je Abruf, getrennte Stores, minimale Rechte | zweite Testidentität kann Fall und Artefakt nicht lesen |
| Doppelte Ausführung | eindeutiger Schlüssel, atomisches Commit, idempotenter Consumer | wiederholte Zustellung hinterlässt ein finales Ergebnis |
| Vergifteter Cache | Schlüssel enthält Schema, Daten, Rechtebereich, Modell, Code und Parameter | Rollenwechsel oder neues Modell erzwingt getrennten Eintrag |
| Testdaten im Training | isoliertes Testvolume, Hash- und Gruppenprüfung, Zugriff nur im Scorer | absichtlich überlappende ID blockiert Run |
| Fehlerhafte Freigabe | Review mit Artefaktdigest, Audit-Ereignis, unveränderliches Release | nach Änderung ist neue Freigabe nötig |

Datenklassen `public`, `synthetic-reviewed`, `restricted` und `sensitive` explizit setzen. Unbekannte Herkunft bleibt gesperrt. Sensible Verarbeitung standardmäßig deaktiviert. Für eventuelle reale Anwendungen Datenminimierung, Rechtsgrundlage, Löschkonzept, Berechtigungen, Aufbewahrung, Backup-Löschung und ggf. Datenschutz-Folgenabschätzung vorab klären. Ein pseudonymisierter Datensatz kann weiterhin personenbezogen sein. Löschbare Inhalte von unveränderlichen technischen Ereignissen trennen. Keine identifizierenden Werte in einem dauerhaften Audit-Log.

### CI/CD mit geringem Minutenverbrauch

1. **Pull Request.** Nur betroffene Pakete und deren abhängige Consumer-Suites wählen. Erst Formatting, Lint, Typen, Schema- und Importgrenzen. Dann Unit- und Property-Tests. Für gemeinsame Verträge immer alle fünf Mini-Suiten. Keine GPU, keine echten Fälle, keine externen Modellabfragen.
2. **Merge.** Wheels bauen, in frischer Umgebung installieren, CLI und API testen, Docker-Image falls relevant bauen, SBOM erzeugen und Abhängigkeiten prüfen. Ein gesonderter Job testet, dass kein lokaler Workspace-Import ein fehlendes Wheel verdeckt.
3. **Geplanter Dev-Lauf.** Auf kontrolliertem Runner bei neuen Eingaben oder Komponenten Benchmarks mit freigegebenen Entwicklungsdaten starten. Unveränderte teure Features über validierte Caches wiederverwenden. Keine unüberprüften externen Pull Requests auf privaten Runnern.
4. **Release.** Expliziter manueller Start für geschützte Holdouts, Ergebnisreview, Artefakt-Attestierung, Changelog, reproduzierbare Berichtsgenerierung. Kein automatischer Push vertraulicher Dateien. Kosten- und Laufzeitlimit setzen.
5. **Nach Release.** Rollback auf vorherige Artefaktversion testen. Geänderte Quellen und Softwarestände als neue Kandidaten behandeln. Ein geplanter Aktualisierungslauf öffnet bei Bedarf einen überprüfbaren Änderungsvorschlag.

[GitHub empfiehlt das Fixieren von Actions auf vollständige Commit-SHAs](https://docs.github.com/en/actions/reference/security/secure-use). Standardberechtigung `contents: read`, Schreib- und OIDC-Rechte nur in benötigten Releasejobs. Reusable Workflows ebenfalls unveränderlich referenzieren. Keine lang lebenden Veröffentlichungstoken in den Repos. [MLflow Dataset Tracking](https://mlflow.org/docs/latest/dataset) für Datensatzbezug nutzen, die kanonischen Manifeste dennoch im portablen Format behalten.

### Beobachtbarkeit und Wiederherstellung

Ein Trace spannt `resolve → load → preprocess → infer → score → publish` auf. Attribute sind Run-ID, Komponenten-ID, Dauer, Größenklasse und Fehlercode. Keine Falltexte in Span-Namen. Prometheus-Metriken für Queue-Länge, Versuche, Fehlerquoten, Ressourcen und Latenz, keine Fall-IDs als Labels. Im UI zwischen Datenfehler, Modellfehler, Richtlinienabbruch und Infrastrukturfehler unterscheiden.

Nur vorübergehende Netzwerkfehler mit begrenztem Backoff und Jitter erneut versuchen. Fehlerhafte Eingaben und unzulässige Operationen sofort beenden. Ist ein Modell nicht verfügbar, keinen stillen Ersatz im laufenden Benchmark verwenden. Ein expliziter Fallback ist eine eigene Variante. Wiederherstellung monatlich mit Mini-Studie aus Datenmanifest und Artefaktarchiv testen.

## 7. Umsetzungsplan und Abnahme

### Aufbau der ersten vier Epics

RK-01 bezeichnet das gemeinsame Manifest und die Ergebnisverträge. RK-02 ist der Offline-Runner mit gepaarter Auswertung. RK-04 ist die gemeinsame Interviewlogik mit fachlichen Policies. Diese Bausteine sind geplant. Bis zu ihrem Release die Verträge mit lokalen Testdoubles erproben und die Schnittstellen für beide Implementierungen prüfen.

| Epic | Voraussetzung | Liefergegenstand | Abnahme |
|---|---|---|---|
| CL-01 | RK-02, RK-04 | synthetischer Simulator und FHIR-Adapter | kein Zugriff auf zukünftige Beobachtungen, Referenzlabels isoliert |
| CL-02 | CL-01 | drei Fragepolitiken und Eskalation | gleiche Profile und Budgets, Pflichtfragenrecall und Abbruchquote ausgewiesen |
| CL-03 | CL-02 | Hypothesen und Befundprüfung | Negations-, Zeit- und Einheitenfehler erkannt, Review zwingend |
| CL-04 | CL-03 | optionale Signal- oder Bildspur | fehlende Modalität korrekt gekennzeichnet, keine erfundenen Befunde |

### Erster Issue-Vorschlag

```yaml
id: CL-01-01
title: "Replay a synthetic encounter without future observations"
labels: [type:feature, scope:clinicalreasoninglab, priority:high]
module: encounter
tests:
  - future_result
  - later_correction
  - explicit_negation
evidence: [test_report, fixture_manifest, limitations]
```

**Arbeitsanweisung für Coding-Agenten.** Zuerst die Fachverträge, das jeweilige Epic und die lokalen Projektregeln lesen. Einen fehlschlagenden Grenzfall schreiben, dann den kleinsten betroffenen Adapter oder Use Case ändern. Keine Referenzlabels oder Entscheidungsschwellen zur Verbesserung eines Testresultats bearbeiten. Geänderte Dateien, ausgeführte Tests, verbleibende Grenzen und Auswirkungen auf ResearchKit im Pull Request festhalten. Fachliche Annahmen als Architecture Decision Record versionieren.

### Definition of Done

- [ ] Frischer Clone startet eine dokumentierte CPU-Demo ohne privaten Schlüssel.
- [ ] Code, Modell, Daten, Split, Umgebung und Konfiguration sind versioniert.
- [ ] Baseline und Kandidat verwenden gleiche zulässige Informationen.
- [ ] Negativfälle, Abbruch, Speichergrenze und Versionsfehler sind getestet.
- [ ] Ergebnis mit Fallzahl, Streuung, Ausfällen, Hardware und Grenzen veröffentlicht oder als noch ungemessen markiert.
- [ ] Quellrechte, Modellbedingungen, Datenschutz und Freigabe der Beispieldaten dokumentiert.
- [ ] CI installiert das gebaute Paket und prüft Windows und Linux entsprechend der Unterstützungsmatrix.
- [ ] Migration und Rückfall auf die letzte funktionierende Version nachvollziehbar.
- [ ] Englisches README, Architekturdiagramm, kurze Demo, Datenkarte, Modellkarte und CITATION.cff aktuell.

### Releasebericht als Vorlage

| Variante | Protokoll und Split | n Gruppen | Primärwert und 95-%-Intervall | Δ zur Referenz | Abdeckung | p95 und VRAM | Entscheidung |
|---|---|---:|---|---|---|---|---|
| Referenz | einzutragen | – | ungemessen | – | – | – | offen |
| Kandidat | einzutragen | – | ungemessen | – | – | – | offen |

Keine erfundenen Beispielwerte als Projektergebnisse übernehmen. Für jedes veröffentlichte Ergebnis einen reproduzierbaren Aufruf und eine Ergebnisdatei verlinken.
