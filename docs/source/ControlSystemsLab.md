# ControlSystemsLab

**Wann lohnt sich ein komplexerer Regler gegenüber einem sauber abgestimmten PI-Regler?**

Von der analytischen Strecke bis zur Echtzeitmessung bleibt jede Regelentscheidung mit den zum Zeitpunkt verfügbaren Werten reproduzierbar.

Architektur und Forschungsplan für Ben Botschs öffentliches Portfolio · 31. Dezember 2026. Dieses Dokument beschreibt einen Entwurf. Die Repos, Paketversionen und Messergebnisse werden damit nicht als bereits veröffentlicht dargestellt. Webquellen stehen direkt bei den zugehörigen Methoden. Preprints sind Forschungsansätze, keine unabhängig bestätigten eigenen Ergebnisse.

**Schnellstart.** Den Python-Block aus Kapitel 1 als `demo.py` speichern und mit `python demo.py` unter Python 3.12 ausführen. Die Assertions benötigen keine externen Pakete. Bei Erfolg endet das Beispiel ohne Ausgabe. Die übrigen Konfigurationen beschreiben den Zielzustand.

1. [Fachkonzept und Experimente](#1-fachkonzept-und-experimente)
2. [Repo und Architektur](#2-repo-und-architektur)
3. [Zusammenarbeit der Repos](#3-zusammenarbeit-der-repos)
4. [Verträge und Persistenz](#4-verträge-und-persistenz)
5. [Benchmark und Aktualisierung](#5-benchmark-und-aktualisierung)
6. [Betrieb und Sicherheit](#6-betrieb-und-sicherheit)
7. [Start und Abnahme](#7-start-und-abnahme)

## 1. Fachkonzept und Experimente

### Leitfrage und erster Demonstrator

**Welcher Regler hält ein technisches System bei verrauschter Messung, Stellbegrenzung und Modellfehler stabil und wirtschaftlich?** Die erste Demo zeigt einen PT1-Prozess mit begrenzter Stellgröße. Darauf folgt ein nichtlinearer Zweitankprozess. Der Speicher aus DigitalTwinRL wird ein weiterer Consumer der generischen Algorithmen. Das bestehende Konzept DigitalTwinRL bleibt für Energiefall, Tarif, RL-Training und fachliche Kostenbewertung zuständig.

```mermaid
flowchart TD
    A["Szenario mit reproduzierbarer Uhr"] --> P["Strecke"]
    P --> M["Messmodell und Verzögerung"]
    M --> E["Beobachter"]
    E --> C["Regler"]
    C --> L["Begrenzung und Rückfall"]
    L --> P
    P --> B["Referenzzustand nur im Scorer"]
    L --> B
    M --> B
```

### CTRL-01 · Modellbildung und numerischer Kern

Die Strecke implementiert eine kontinuierliche Ableitung oder einen diskreten Schritt. Für ein lineares zeitinvariantes System mit Prozess- und Messrauschen gilt

$$
\dot x=Ax+Bu+w,\qquad y=Cx+Du+v.
$$

Bei konstant gehaltenem Eingang und Abtastzeit $T_s$ erhält man $A_d=e^{AT_s}$ und $B_d=\int_0^{T_s}e^{A\tau}B\,d\tau$. Keine Invertierbarkeit von $A$ voraussetzen. Bei PT1 mit Zeitkonstante $T>0$ und Verstärkung $K$ gilt exakt

$$
x_{k+1}=a x_k+(1-a)K u_k,\qquad a=e^{-T_s/T}.
$$

Vergleiche Euler, RK4 und exakten Schritt auf demselben Zeitraster. Die Abtastzeit des Reglers und die interne Schrittweite des Integrators getrennt festlegen. Bei Halbierung der Schrittweite Konvergenz und Rechenzeit berichten. Ideale Referenzzustände werden niemals stillschweigend als Messwerte verwendet.

| Stufe | Modell | Zu prüfende Eigenschaft |
|---|---|---|
| A | PT1, PT2, Totzeit, Feder-Masse-Dämpfer | analytische Lösung, Überschwingen, Phasenverzug |
| B | [Cascaded Tanks](https://www.nonlinearbenchmark.org/benchmarks/cascaded-tanks), Vier-Tank-Simulation | gekoppelte Dynamik, Überlauf, MIMO |
| C | Gleichstrommotor oder [TCLab](https://github.com/jckantor/TCLab) zunächst emuliert | Sensorsignal, Leistungsgrenze, Abtastung |
| D | inverses Pendel, [DFKI-Doppelpendel](https://github.com/dfki-ric-underactuated-lab/double_pendulum), simulierte magnetische Levitation | lokale Stabilisierung und Modellunsicherheit |
| E | Batterie aus DigitalTwinRL, [PC-Gym](https://arxiv.org/abs/2410.22093), [CityLearn](https://www.citylearn.net/dev/kpis.html) | Eingriffshäufigkeit, Betriebskosten, Mehrgrößenregelung |

Bei den realen Cascaded-Tanks-Daten wird zunächst ein Modell aus aufgezeichneten Ein- und Ausgängen geschätzt. Einen alternativen Regler kann man auf demselben fest aufgezeichneten Verlauf nicht kausal bewerten. Dazu eine validierte Simulation verwenden und Modellabweichungen separat ausweisen.

### CTRL-02 · Algorithmusfamilien und Tuning

| Verfahren | Modellannahme und Konzept | Kontrollierter Vergleich |
|---|---|---|
| P, PI, PD, PID | Stellbegrenzung, Anti-Windup, gefilterte Ableitung auf Messwert | Drehsinn, Sollwertsprung, Lastsprung und Sättigung |
| Zweipunkt, Kaskade, Vorsteuerung, Smith-Prädiktor | Hysterese, verschiedene Zeitskalen, bekannte Störung oder Totzeitmodell | verringerte Schalthäufigkeit und Totzeitfehler |
| Zustandsrückführung, LQR, LQG | lineares Modell, Schätzung bei unvollständiger Messung | ideale vs. geschätzte Zustände gesondert kennzeichnen |
| MPC, NMPC, Economic und Distributed MPC | explizite Beschränkungen, Prognosen und Solverbudget | gleiche Vorschau, Echtzeitüberschreitung und Ersatzaktion |
| RobustControlLab | H₂, H∞, Tube MPC, Robust MPC, Störbeobachter und ADRC | definierte Unsicherheitsmengen, Worst Case und konservative Kosten |
| AdaptiveControlLab | Gain Scheduling, MRAC, Self-Tuning, adaptive MPC | zeitveränderliche Parameter mit und ohne Nachführung |
| Nichtlinear | Feedback Linearization, Backstepping, Sliding Mode, DDP | Gültigkeitsbereich, Chattering und Stellaufwand |
| Lernend | Fuzzy, Neuro-Fuzzy, GP-MPC, differenzierbares MPC, PPO, SAC, Residual RL | Budget für Daten und Training sowie reale Online-Kosten trennen |

Für den PID-Regler mit $e=r-y$ gilt in kontinuierlicher Idealform

$$
u^*(t)=K_p e(t)+K_i\int_0^t e(\tau)d\tau+K_d\frac{de}{dt}.
$$

In der Implementierung Integrator bei weiter in die Sättigung führenden Fehlern anhalten oder per Back-Calculation korrigieren. Tatsächlich ausgeführte Stellgröße zurückmelden. Bei Moduswechsel internen Zustand so initialisieren, dass ein Sprung möglichst vermieden wird. Regeln für Reset, Halten und Rückkehr explizit testen.

**LQR.** Diskrete Kosten $J=\sum_{k=0}^{\infty}(x_k^TQx_k+u_k^TRu_k)$ mit $Q\succeq0$ und $R\succ0$. Bei geeigneter Stabilisierbarkeit und Detektierbarkeit Riccati-Gleichung lösen, $u=-Kx$ und Eigenwerte von $A_d-B_dK$ prüfen. [python-control](https://python-control.readthedocs.io/en/0.10.2/generated/control.lqr.html) als Vergleichsreferenz nutzen. Für diskrete Matrizen explizit die diskrete Variante wählen. Nominale lineare Stabilität liefert keine globale Garantie bei Sättigung.

**MPC.** Für Prognosehorizont $N$ jeweils nur die erste zulässige Aktion übernehmen.

$$
\min_{u_{0:N-1}}\sum_{k=0}^{N-1}\bigl(e_k^TQe_k+\Delta u_k^TR\Delta u_k\bigr)+V_f(x_N)
$$

Unter $x_{k+1}=f(x_k,u_k)$ sowie Zustands-, Stell- und Änderungsgrenzen. Im Test gleiche Prognoseinformationen für alle Controller. [do-mpc](https://github.com/do-mpc/do-mpc) und CasADi für Prototypen, [acados](https://docs.acados.org/python_interface/) für generierte Solver. Status, Residuen und Lösungszeit speichern. Bei Infeasibility oder Zeitüberschreitung definierte geprüfte Rückfallstrategie der Simulation aktivieren.

**Tuning.** Grid und Random Search gegen Bayesian Optimization mit Optuna, CMA-ES, Differential Evolution, Particle Swarm und NSGA-II. Jeweils dieselbe Zahl von Simulationsauswertungen und ergänzend gleiche Wandzeit. [Preprint zur automatisierten Reglerentwicklung von 2026](https://arxiv.org/abs/2607.21292) motiviert eine abgetrennte Studie mit generierten Reglerkonfigurationen. Nur deklarative, typgeprüfte Vorschläge im Simulator zulassen. Keine automatische Übertragung auf Hardware.

### CTRL-03 · SystemIdentificationLab und PhysicsDiscoveryLab

1. Einheiten, Totzeit, Anregung, Sättigung und bekannte Messfehler analysieren. Zeitfenster nach Versuchsreihe trennen. Testdaten nicht für Skalierung oder Parametersuche verwenden.
2. Least Squares, rekursive kleinste Quadrate, ARX, ARMAX, Box-Jenkins und N4SID als Referenzen. Bei Nichtlinearität NARX, Hammerstein-Wiener und Gaussian Processes ergänzen.
3. [PySINDy](https://github.com/dynamicslab/pysindy) und [PySR](https://github.com/MilesCranmer/PySR) für interpretierbare Modelle. Neural ODE, neuronale Zustandsraummodelle, Koopman-Ansätze, PINNs und Operatorlernen gegen vergleichbare Trainingsbudgets testen.
4. Bei $\dot X\approx\Theta(X,U)\Xi$ minimiert eine Möglichkeit $\|\dot X-\Theta\Xi\|_F^2+\lambda\|\Xi\|_1$. Ableitungen aus verrauschten Daten sind instabil. Glättung je Trainingsfenster fitten, Sensitivität gegenüber Ableitungswahl berichten.
5. Ein-Schritt-Fehler, freier Rollout, Extrapolation und geschlossenen Regelkreis getrennt bewerten. Ein Modell kann trotz gutem Ein-Schritt-Fehler im freien Lauf divergieren. Als externe Versuche zusätzlich [Nonlinear Benchmark](https://www.nonlinearbenchmark.org/) mit Silverbox, Wiener-Hammerstein und Bouc-Wen prüfen.

### CTRL-04 · SensorFusionLab und FaultTolerantControl

Messungen werden mit Zeitstempel, Einheit, Bezugsrahmen und Kovarianz übertragen. Zuerst Komplementärfilter und linearer Kalman-Filter. Dann EKF, UKF, Partikelfilter, Informationsfilter, Faktorgraphen mit [GTSAM](https://gtsam.org/), Covariance Intersection bei unbekannter Korrelation und neuronale Filter vergleichen. Für zivile Laborrobotik optional [KITTI](https://www.cvlibs.net/datasets/kitti/), [EuRoC](https://projects.asl.ethz.ch/datasets/doku.php?id=kmavvisualinertialdatasets) und TUM RGB-D. Kamera, IMU, Drehgeber, LiDAR, GNSS und Ultraschall nur mit dokumentierter zeitlicher und räumlicher Kalibrierung fusionieren.

$$
\hat x^-_k=A_d\hat x_{k-1}+B_du_{k-1},\quad P^-_k=A_dP_{k-1}A_d^T+Q_w
$$
$$
\nu_k=y_k-C\hat x^-_k-Du_k,\quad S_k=CP^-_kC^T+R_v,\quad K_k=P^-_k C^T S_k^{-1}
$$
$$
\hat x_k=\hat x^-_k+K_k\nu_k,\quad NIS_k=\nu_k^T S_k^{-1}\nu_k.
$$

Hier bezeichnet $u_k$ den zum Messzeitpunkt bekannten Durchgriff. In der Praxis lineares Gleichungssystem lösen, Kovarianzsymmetrie und positive Semidefinitheit prüfen. NEES nur mit Referenzzustand berechnen. Bei stehendem Sensor, Drift oder Verzögerung Innovationen dem jeweiligen Datenzeitpunkt zuordnen.

**Fehlermodell.** $\dot x=Ax+Bu+Ef+w$, $y=Cx+Du+Ff+v$. Der Luenberger-Beobachter nutzt $\dot{\hat x}=A\hat x+Bu+L(y-C\hat x-Du)$. Residuen dienen der Erkennung. Fehlerisolierung braucht unterscheidbare Signaturen. Nicht identifizierbare Fehler als Menge möglicher Ursachen ausgeben. Paritätsraum, Unknown Input Observer, PCA, ICA, Change Points, Bayes-Netze und Autoencoder gegen simulierte Sensor- und Stellfehler prüfen. [NASA ADAPT](https://data.nasa.gov/dataset/adapt-dataset) als separate Diagnosestrecke.

```mermaid
stateDiagram-v2
    [*] --> Nominal
    Nominal --> Suspicious
    Suspicious --> Nominal
    Suspicious --> Degraded
    Degraded --> SafeStop
    Degraded --> RecoveryTest
    RecoveryTest --> Nominal
    RecoveryTest --> SafeStop
    SafeStop --> [*]
```

Passiv robuste und aktiv rekonfigurierte Regelung vergleichen. Ersatzregler und Sicherheitszustand sind an die konkrete Laborstrecke gebunden. Ein universeller Nullbefehl ist nicht automatisch sicher.

### CTRL-05 · SafeAutonomyLab und EmbeddedControlLab

Simplex-Architektur mit experimentellem Regler, unabhängigem Monitor und konservativem Ersatzregler. Für eine simulierte Strecke mit Temperatur $T$ ist eine mögliche Regel $\mathbf G(T\leq T_{max})$. Mit [RTAMT](https://github.com/cps-atlas/RTAMT) zeitliche Anforderungen offline und während des Laufs prüfen. Ergänzend Lyapunov-Funktionen, Control Barrier Functions, Erreichbarkeitsanalyse, UPPAAL, PRISM oder Z3 je nach Modell. [Safe-Control-Gym](https://arxiv.org/abs/2109.06325) liefert Vergleichsideen. Ein fehlerfreier endlicher Test ersetzt keinen Beweis für alle erreichbaren Zustände.

Modelltest → Softwaretest → emulierter Prozessor → optional Labor-Hardware mit unabhängiger Abschaltung. C++20, Eigen mit festen Dimensionen, CMake, Conan 2, GoogleTest, pybind11. Zephyr, FreeRTOS oder PlatformIO erst bei festem Zielgerät. Hot Path ohne Heap-Allokationen, Dateizugriffe oder blockierende Logs. Python ausschließlich außerhalb des zeitkritischen Kreises.

```cpp
#include <array>
#include <cstddef>
enum class Status { ok, invalid_input, deadline, infeasible };
template<std::size_t NX, std::size_t NU>
struct Controller {
    using X = std::array<double, NX>;
    using U = std::array<double, NU>;
    virtual `Controller() = default;
    virtual void reset() noexcept = 0;
    virtual Status step(const X& state, const X& target,
                        double dt, U& requested) noexcept = 0;
};
```

Interface-Entwurf. Bei Fehlerstatus den Ausgabepuffer nicht ungeprüft verwenden. Python- und C++-Implementierung erhalten dieselben Referenzvektoren. Absolute und relative Toleranzen nach Skala definieren. Float32, Float64 und optional Festkomma in getrennten Versuchen. p99, Maximum und Deadline Miss Rate messen. Das beobachtete Maximum ist keine bewiesene Worst-Case Execution Time.

### CPU-Referenz und Metriken

```python
from math import exp, isfinite, isclose

def test_loop(kp=1.5, ki=0.8, dt=0.1, tau=2.0, steps=200):
    if not all(map(isfinite, (kp, ki, dt, tau))) or min(dt, tau) <= 0 or steps < 1:
        raise ValueError("config")
    x = integ = iae = effort = 0.0
    a = exp(-dt / tau)
    for k in range(steps):
        e = 1.0 - x
        raw = kp * e + integ
        u = max(0.0, min(1.2, raw))
        if raw == u or (raw - u) * ki * e < 0:
            integ += dt * ki * e
        iae += abs(e) * dt
        effort += u * u * dt
        x = a * x + (1 - a) * u
    return x, iae, effort

assert isclose(test_loop(kp=0, ki=0)[1], 20)
assert isclose(test_loop(steps=1)[0], 1.2 * (1 - exp(-0.05)))
assert abs(test_loop()[0] - 1) < 0.01
assert test_loop()[1] < test_loop(kp=0, ki=0)[1]
```

Für konstantes $\Delta t$ gilt $IAE=\sum |e_k|\Delta t$, $ISE=\sum e_k^2\Delta t$, $ITAE=\sum t_k|e_k|\Delta t$ und $J_u=\sum u_k^2\Delta t$. $J_u$ ist Stellaufwand, keine physikalische Energie ohne geeignetes Leistungsmodell. Anstiegszeit von 10 bis 90 %, Überschwingen, stationäre Abweichung und dauerhaftes Einschwingen im vorab definierten Band berichten. Bei nie erreichtem Band den Versuch als nicht eingeschwungen markieren. Pareto-Diagramm für Regelgüte, Rechenzeit und Aufwand erst nach getrenntem Ausweisen der Grenzverletzungen.

### Datenobjekte und Ausbau

```json
{
  "plant": {"kind":"pt1","gain":1.0,"tau_s":2.0},
  "controller":{"kind":"pi","kp":1.5,"ki_per_s":0.8},
  "sample_period_s":0.1,
  "bounds":[0,1.2],
  "observation":{"tick":0,"value":0.0,"quality":"valid"},
  "action":{"requested":1.5,"applied":1.2,"status":"limited"}
}
```

| Objekt | Felder und Prüfung |
|---|---|
| PlantSpec | Zustandsnamen, Einheiten, Startwert, Integrator, Parametergrenzen |
| Measurement | tick, observed_at, available_at, covariance, frame_id, quality |
| ControllerState | Integrator, letzter gültiger Wert, Modus, Solverrevision, Warmstart |
| DisturbanceSpec | Seed, Start, Ende, betroffener Kanal, Einheit, Typ und Intensität |
| StepTrace | Referenz, Schätzung, angeforderte und ausgeführte Aktion, Dauer, Fehlergrund |
| SafetyReport | Invariante, kleinste Reserve, erster Verstoß, Rückfall, Wiederanlauf |

**UI.** Zeitsynchroner Plot für Soll/Ist, geschätzten Zustand, Residuum und Begrenzung. Zweite Ansicht mit Sprungantwort, Bode-Diagramm für geeignete lineare Modelle und Pareto-Front. Modell-, Regler- und Störungswahl unabhängig voneinander.

| Epic | Abnahme |
|---|---|
| CTRL-01 | PT1 analytisch gegen numerisch, Replays identisch, dimensionsfalsche Eingabe abgelehnt |
| CTRL-02 | PI, LQR und MPC auf gleicher geeigneter Strecke, Tuningkosten dokumentiert |
| CTRL-03 | identifizierte Modelle auf ungesehenen Versuchsreihen, freier Rollout separat |
| CTRL-04 | Sensorverlust, Drift und Verzögerung einzeln und kombiniert, keine falsche Ursachenbehauptung |
| CTRL-05 | Sicherheitsmonitor, Ersatzaktion und Timingtest auf C++-Kern |
| CTRL-06 | E01-Export für Defence und Cyber, [FMI](https://fmi-standard.org/) für optionale Co-Simulation, Integrationsprüfung gegen DigitalTwinRL |

## 2. Repo und Architektur

### GitHub-Beschreibung

> Reproducible control engineering from system identification and sensor fusion to fault-tolerant C++ controllers.

### Zielstruktur

```text
ControlSystemsLab/
  apps/{cli/,api/,web/}
  src/controlsystemslab/
    domain/{plants/,identification/,observers/,controllers/,monitor/,simulation/}
    application/{run_study.py,import_trace.py,compare.py,submit_review.py}
    ports/{clock.py,store.py,strategy.py,scorer.py}
    adapters/
    bootstrap/
  protocols/primary/v1/{protocol.yaml,metrics.yaml,splits.json}
  data/{manifests/,fixtures/}
  research/{papers/,hypotheses/,ablations/,findings/}
  tests/{unit/,contracts/,integration/,regression/,e2e/}
  reports/{figures/,tables/,limitations.md}
  docs/{architecture/,adr/,examples/,backlog/}
  .github/workflows/{ci.yml,benchmark.yml,release.yml}
  pyproject.toml · uv.lock · README.md · AGENTS.md · SECURITY.md
  DATA_CARD.md · MODEL_CARD.md · CITATION.cff · LICENSE
```

Die geschweiften Klammern stehen für Geschwisterdateien oder Ordner. Zunächst nur die für den ersten Test benötigten Module anlegen. Kandidaten für Adapter sind python-control, CasADi, acados, FMI, pybind11. Sie sind keine gemeinsamen Pflichtabhängigkeiten. Ergänzend `cpp/include/` für öffentliche Header, `cpp/src/` für Implementierungen, `bindings/` für pybind11, `CMakeLists.txt`, `conanfile.py` und eigenständige numerische Vergleichstests.

```mermaid
flowchart TD
    U["CLI und React"] --> A["Anwendungsfälle"]
    A --> F["Fachliche Regeln"]
    A --> P["Ports"]
    I["Austauschbare Adapter"] --> P
    B["Composition Root"] --> I
    B --> A
    R["Benchmark Runner"] --> A
    R --> S["Getrennter Scorer"]
```

Pfeile zeigen Abhängigkeiten. Die Domäne kennt weder FastAPI noch externe Modellanbieter. Der Composition Root bindet nach Konfigurationsprüfung eine konkrete Implementierung. Strategie, Scorer und Loader werden getrennt versioniert. Das Dashboard ruft dieselben Anwendungsfälle wie die CLI auf. React mit TypeScript, OpenAPI-Client, ECharts und FigureKit für statische Exporte. Ein Klick auf eine Metrik öffnet Fälle, Datenstand und Fehlergründe. Barrierefreie Tabellen ergänzen die Grafiken.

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
| Externe Formate ändern sich | Anti-Corruption Layer | Telemetrie, Ereignisprotokolle und Simulatorformate an der Grenze übersetzen |
| Metriken und Limits | Decorator | Zeit und Speicher messen, ohne Modellcode zu ändern |
| Neue Algorithmen erproben | Shadow Mode und Feature Flag | Kandidat schreibt eigenen Ergebnissatz, keine Auswirkung auf Referenzentscheidungen |

Für lokale Experimente reicht ein Prozess mit CLI. Erst GPU-Auslastung, fehleranfällige Decoder oder besondere Datenrechte rechtfertigen getrennte Worker. Bei nicht vertrauenswürdigen Medien ist Prozessisolation von Beginn an einzuplanen.

## 3. Zusammenarbeit der Repos

### Drei Repos mit klarer Zuständigkeit

Die drei öffentlichen Anwendungen bleiben eigenständig. Die folgenden Namen sind Planungsentscheidungen. Die bereits im Portfolio besprochenen gemeinsamen Bibliotheken müssen für den ersten funktionsfähigen Stand noch nicht veröffentlicht sein. Jede Demo läuft lokal mit eigenen synthetischen Fixtures und ohne Zugriff auf ein anderes privates Projekt.

| Verantwortung | Federführung | Übergabe an andere Projekte |
|---|---|---|
| DefenceLab | SatelliteHealthAI, SpaceSafetyLab, InfrastructureResilience, RescueVision, DisasterIntelligence, MaritimeSafetyLab, ResilientLogistics, EmergencyResourceAI, EquipmentHealthAI, StructuralHealthAI | aggregierte Ereignisse, Messqualitätsberichte, geprüfte Simulationsszenarien |
| ControlSystemsLab | klassische und moderne Regelung, RobustControlLab, AdaptiveControlLab, FaultTolerantControl, SensorFusionLab, SystemIdentificationLab, PhysicsDiscoveryLab, EmbeddedControlLab, ProcessControlAI | Modelle, Referenztrajektorien, Zeitmessungen, Controller-Verträge |
| CyberSecurityLab | defensive Protokollanalyse, Softwarelieferkette, Nachweiskatalog, Vorfallbearbeitung und Wiederherstellung | normalisierte technische Ereignisse, Herkunftsnachweise, Testberichte |
| SafeAutonomyLab und CyberPhysicalSafety | Control prüft physikalische Grenzen, Cyber prüft Nachvollziehbarkeit der Ereignisse, Defence bewertet Versorgung | keine automatischen Befehle zwischen den drei Bereichen |
| MissionSoftwareLab und CommunicationReliability | Defence behandelt Verfügbarkeit, Control simuliert Verzögerungen, Cyber prüft Integrität der Releases | gemeinsamer Ausfallkatalog und technische Zustandswechsel |
| MultiAgentCoordination und HumanMachineTeaming | Defence für simulierte Rettungsressourcen, Control für koordinierte Laborregelung, Cyber für menschliche Freigabe | standardisierte Entscheidungs- und Reviewereignisse |
| ReliabilityEngineeringLab | gemeinsame statistische Routinen, domänenspezifische Definitionen lokal | Ausfallzeit, Wiederherstellungszeit, Intervalle und Nenner |

### Welche allgemeinen Repos pflegen alle mit?

**Stufe 1.** Verträge, JSON-Beispiele und ein minimaler Referenzadapter liegen zunächst im ersten Nutzerprojekt. Andere Repos konsumieren ein geprüftes Schema-Artefakt oder ein versioniertes Wheel. Kein Abschreiben des gesamten Quellcodes. Vor einer Auslagerung müssen zwei Consumer dasselbe Verhalten brauchen. Frühere Namen aus dem Gespräch bezeichnen hier Module oder geplante Integrationen.

**Stufe 2.** Nach dem zweiten tatsächlichen Einsatz gemeinsame Teile auslagern. Pro Paket bleibt eine federführende Stelle verantwortlich. Alle Consumer können Änderungen beitragen. Der vorgeschlagene Governance-Prozess funktioniert auch für einen Einzelentwickler.

| Gemeinsames Repo | Paketgrenze | Verantwortung und Review |
|---|---|---|
| ResearchKit, geplant | `contracts`, `bench`, `testkit`, `artifacts`, `uncertainty`, optionale `evidence` und `retrieval` | Domänen liefern Vertragstests. Kein Fachwissen über Satelliten, Vorfälle oder Stellglieder |
| DynamicsKit, geplant | C++20-Kern, Integratoren, Zustandsraummodelle, Filter, pybind11-Bindings, optionale FMI-Adapter | Control pflegt Numerik. Defence prüft Replay, Cyber nutzt ausschließlich Traceformate, sofern keine Dynamik benötigt wird |
| [FigureKit](https://github.com/BenBotsch/FigureKit) | wissenschaftliche Ausgabestile | direkt als Paket referenzieren, keine Kopien der Plotlogik |
| [UniversalProjectTemplate](https://github.com/BenBotsch/UniversalProjectTemplate) und [AgenticEngineeringTemplate](https://github.com/BenBotsch/AgenticEngineeringTemplate) | Projektstart, Issue- und Reviewvorlagen, Agentenregeln | generierte Dateien per Diff prüfen. Gemeinsame laufende CI über wiederverwendbare Workflows ausliefern |
| [MLOpsTemplate](https://github.com/BenBotsch/MLOpsTemplate) und [PredictiveMaintenanceMLOps](https://github.com/BenBotsch/PredictiveMaintenanceMLOps) | Referenzen für Tracking, Promotion und Drift | nur geprüfte generische Teile als Bibliothek freigeben |
| [DockerPlayground](https://github.com/BenBotsch/DockerPlayground) und [ConanPlayground](https://github.com/BenBotsch/ConanPlayground) | portable native Toolchains | CMake-Presets, Conan-Profile und reproduzierbare Buildmuster |

Die bestehenden Repos sind Integrationskandidaten. Eine konkrete Paket-API ist damit nicht zugesichert. `bb-research-contracts` und weitere Paketnamen sind Beispiele, deren Verfügbarkeit vor dem Release geprüft werden muss.

```mermaid
flowchart TD
    A["ResearchKit Releases"] --> C["ControlSystemsLab"]
    A --> D["DefenceLab"]
    A --> S["CyberSecurityLab"]
    B["DynamicsKit Releases"] --> C
    B --> D
    C --> R["Freigegebener Artefaktkatalog"]
    D --> R
    S --> R
    R --> V["Lokale Importprüfung und Replay"]
    V --> P["Änderungsvorschlag mit Messwerten"]
```

Pfeile zeigen Lieferwege. Im Code importiert das Labor nur öffentliche Paketschnittstellen. Der Katalog ist ein versioniertes Manifest in einem Release, kein zentraler Online-Dienst. Ein Labor kann Artefakte jedes anderen Labors lesen. Die Laufzeitabhängigkeiten bleiben kreisfrei.

### Wie ein Repo eine Komponente eines anderen lädt

1. **Quellcode.** Öffentliche Python-API als Wheel, C++ über versioniertes Conan-Paket und CMake-Target. Im Python-Projekt die Paketquelle explizit festlegen, Versionen im Lockfile einfrieren und unter Windows und Linux in frischer Umgebung installieren. Nur während lokaler Entwicklung einen Workspace-Override nutzen. [uv Workspaces](https://docs.astral.sh/uv/concepts/workspaces/) und [Index-Einstellungen](https://docs.astral.sh/uv/reference/settings/).
2. **Ergebnisse.** Versionsmanifest mit Ursprungsrepo, Commit, Release, Medientyp, Schema, Hash, Rechteklasse und Elternobjekten bereitstellen. Auf dem Zielsystem zunächst in Quarantäne laden. Nur freigegebene Quellen und lokale Zielverzeichnisse verwenden. Dateigröße, Prüfsumme, Herausgeber, Format, Nutzungsrecht, zulässige Zeit und Split vor Import prüfen. Ein Hash alleine beweist keine Herkunft.
3. **Plugins.** Über [PyPA Entry Points](https://packaging.python.org/en/latest/specifications/entry-points/) installierte Plugins entdecken, aber erst nach Abgleich mit freigegebenem Katalog laden. Keine Python-Module aus einem Datenmanifest importieren. ONNX, FMUs und native Pakete als ausführbare bzw. potenziell ausführbare Artefakte behandeln. Isoliert und nur nach Prüfung starten.
4. **CI.** [Wiederverwendbare GitHub-Workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows) über `workflow_call` mit festen Eingabetypen und einer geprüften vollständigen Commit-SHA referenzieren. Keine pauschale Secret-Vererbung. Der Consumer checkt seine eigenen Dateien aus. Benötigte gemeinsame Hilfsprogramme explizit als überprüftes Paket installieren.
5. **Dokumentation.** Öffentliches Repo mit Downloadlink zum Release, DOI falls vorhanden, Lizenz, `CITATION.cff`, Modellkarte und Rückverweis im Consumer. Markdown-Links für lesbare Verweise, unveränderliche IDs für die Ausführung.

Beispiel für einen geplanten Paketbezug nach Veröffentlichung. Die Version ist fiktiv. Für eine Offline-Installation vorab einen geprüften lokalen Wheelbestand für die konkrete Plattform bereitstellen.

```toml
[project]
name = "controlsystemslab"
version = "0.1.0"
requires-python = ">=3.12,<3.14"
dependencies = ["bb-research-contracts>=1.0,<2", "bb-research-bench>=1.0,<2"]
```

```powershell
# Nach Freigabe des Lockfiles im jeweiligen Consumer
uv sync --locked
uv run --locked python -m pytest -q
```

Abhängigkeiten vor 1.0 auf explizit unterstützte Minor-Versionen begrenzen. Ein neues Major-Schema liest der alte Consumer nur über einen geprüften Migrationsadapter. Ein unbekanntes Pflichtfeld oder inkompatible Einheit blockiert den Import.

### Gemeinsames Szenario E01 · Energieversorgung einer fiktiven Hilfsstation

Ein synthetischer Batteriespeicher versorgt eine simulierte Hilfsstation. Ein Messwert kommt verspätet an. Dieselbe Episode demonstriert Regelung, Versorgung und Telemetriequalität, ohne ein reales Netz oder personenbezogene Daten zu benötigen. Alle Zeitangaben sind UTC. Das Intervall beginnt inklusive und endet exklusiv.

```json
{
  "schema": "portfolio.trace@1",
  "episode_id": "E01",
  "event_id": "E01-003",
  "producer": "ControlSystemsLab",
  "occurred_at": "2026-01-05T00:30:00Z",
  "observed_at": "2026-01-05T00:32:00Z",
  "interval_seconds": 900,
  "measurements": {
    "required_kw": 4.0,
    "served_kw": 3.0,
    "battery_kwh": 2.75
  },
  "quality": ["late"],
  "partition": "fixture",
  "rights": "synthetic-demo",
  "parent_ids": ["E01-002"]
}
```

Das Beispiel ist eine einzelne Tabellenzeile, kein bestätigtes Release. Für einen vollständigen Lauf benötigt der Reader das Manifest, die übrigen Ereignisse und die Zeitachse. Control darf die verspätete Messung um 00:30 noch nicht verwenden. Defence berechnet im Nachlauf für dieses Viertelstundenintervall 0,25 kWh ungedeckten Bedarf. Cyber ermittelt 120 Sekunden Übertragungsverzug. Aus diesem Befund allein lässt sich keine Sicherheitsursache ableiten.

```mermaid
sequenceDiagram
    participant C as Control
    participant K as Katalog
    participant D as Defence
    participant S as Cyber
    C->>K: Versionierte Simulation E01
    D->>K: Geprüfte Spur anfordern
    K-->>D: Daten und Herkunft
    S->>K: Nur technische Metadaten anfordern
    K-->>S: Redigierter Ereignisstrom
    D->>K: Versorgungsauswertung
    S->>K: Bericht zur Datenqualität
    C->>K: Regressionstest als Kandidat
```

### Wie die Repos voneinander lernen

Ein Consumer erzeugt bei einem neuen Fehler einen minimalen reproduzierbaren Fall. Die lokale Entwicklung darf sofort mit dem Fall arbeiten. Erst nach fachlicher Freigabe gelangt ein anonymes oder neu synthetisiertes Beispiel in das gemeinsam gepflegte Testkit. Ein öffentlich gewordener Fall ist fortan Regressionstest. Er bleibt aus einem unberührten Holdout ausgeschlossen.

```yaml
proposal_id: transfer-e01-01
producer: CyberSecurityLab
consumer: ControlSystemsLab
type: regression_fixture
source_event: E01-003
hypothesis: Delayed observations must not change earlier decisions
allowed_uses: [development, regression]
forbidden_uses: [sealed_evaluation]
baseline: replay_v1
candidate: replay_available_at_v2
required_checks: [schema, rights, as_of_time, deterministic_replay]
status: proposed
```

**Drei Transferstufen.** Zuerst Testfälle und Erkenntnisse, dann wiederverwendbare Algorithmen, zuletzt Modellgewichte. Beim Modelltransfer A ohne Vortraining, B mit externem Vortraining und C mit lokalem Vortraining bei gleicher Zielstichprobe vergleichen. Bei unterschiedlichem Trainingsaufwand sowohl Gesamtaufwand als auch marginalen Aufwand angeben. Transfergewinn bei einer zu maximierenden Kennzahl ist $G=M_B-M_A$. Bei Kosten gilt $G=C_A-C_B$. Negativen Transfer berichten. Bei abweichenden Sensortypen oder Logformaten bevorzugt Merkmalsextraktion und Testprotokoll übernehmen. Keine automatische Übernahme von Gewichten, Labels oder Entscheidungen.

**Mitpflege.** Änderungsantrag im Consumer mit `scope:shared`, Eigentümer des Vertrags, betroffenen Consumer-Versionen, kleinstem Fixture und vorgeschlagener Migration. Upstream-PR baut Vorabpaket. Matrix testet alte und neue Schnittstelle auf allen drei Mini-Suiten. Dann Changelog, versioniertes Release und eigene Update-PRs mit Lockfile je Consumer. Bei Regression Commit und Lockfile zurücksetzen. Für Einzelarbeit separates Review der Artefakte dokumentieren. Eine zweite KI ist kein unabhängiger fachlicher Reviewer.

### Lokaler Importtest für die Zusammenarbeit

Diesen zweiten Python-Block getrennt als `check_artifact.py` ausführen. Er demonstriert die Empfangsseite eines Releases mit einem winzigen künstlichen Artefakt. Im echten Build kommen die erwarteten Werte aus einer separat verifizierten Freigabe. Nie den erwarteten Hash blind aus derselben ungeprüften Quelle wie die Nutzdaten übernehmen.

```python
from hashlib import sha256
import json

def accept(blob, pinned):
    if len(blob) > 65536 or sha256(blob).hexdigest() != pinned["digest"]:
        raise ValueError("integrity")
    obj = json.loads(blob)
    if not isinstance(obj, dict):
        raise ValueError("shape")
    for key in ("producer", "schema", "partition"):
        if obj.get(key) != pinned[key]:
            raise ValueError(key)
    if obj.get("rights") != "synthetic-demo":
        raise ValueError("rights")
    return obj

demo = {"producer": "ControlSystemsLab", "schema": "portfolio.trace@1",
        "partition": "fixture", "rights": "synthetic-demo", "episode_id": "E01"}
blob = json.dumps(demo, sort_keys=True).encode()
allowed = {"producer": "ControlSystemsLab", "schema": "portfolio.trace@1",
           "partition": "fixture", "digest": sha256(blob).hexdigest()}
assert accept(blob, allowed)["episode_id"] == "E01"
for body, policy in [(blob + b" ", allowed), (blob, dict(allowed, schema="unknown")),
                     (blob, dict(allowed, partition="sealed"))]:
    try:
        accept(body, policy)
    except ValueError:
        continue
    raise AssertionError("unexpected import")
```

Dieser Test prüft den Umschlag. Der Fachadapter validiert anschließend die vollständige Nutzlast einschließlich Einheit, Zeitfenster und Elternobjekten. Das Beispiel prüft weder eine Signatur noch die reale Identität des Produzenten. Während des Builds zuerst einen vertrauenswürdigen Herkunftsnachweis verifizieren und danach nur die freigegebene Komponente für den lokalen Lauf auflösen.

### Gemeinsame Entwicklungsverträge

| Port | Vertrag | Zentrale Invariante |
|---|---|---|
| ArtifactStore | stage, verify, publish, resolve | unveränderliche Objekte, keine Veröffentlichung bei Fehler |
| DatasetAdapter | inspect, normalize, groups, manifest | Einheiten und Zeitbezug explizit, unbekannte Zustände nicht als Nullwert |
| Strategy | fit, reset, predict oder step | Modellprozess hat keinen Zugriff auf Testlabels |
| Evaluator | validate_pairs, score, stratify | fehlende Fälle und nicht definierte Metriken sichtbar |
| ProposalStore | submit, review, supersede | Änderung des Artefaktdigests hebt Freigabe auf |
| Clock | now, available_at | Replay und reale Zeit strikt trennen |

Für CLI, FastAPI und optionale MCP-Tools dieselben Use Cases aufrufen. `POST /v1/runs` erzeugt mit Idempotenzschlüssel einen Job, `GET /v1/runs/{id}` zeigt den Status, `POST /v1/comparisons` lehnt inkompatible Protokolle mit 409 ab. MCP zunächst auf Lesen und Vergleichen beschränken. Keine frei wählbare Shell, URL oder SQL-Anweisung als Agentenparameter.

## 4. Verträge und Persistenz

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

### Entwicklungsstudie

```json
{
  "schema_version": "1.0",
  "study_id": "controlsystemslab-pilot-01",
  "dataset": "controlsystemslab-dev@1",
  "protocol": "controlsystemslab.primary@1",
  "partition": "development",
  "group_key": "plant_trial",
  "strategies": [
    "pi_antiwindup",
    "constrained_mpc"
  ],
  "metric": "integral_absolute_error@1",
  "direction": "min",
  "seeds": [
    17,
    29,
    43
  ],
  "network": "off",
  "on_failure": "record_and_flag"
}
```

Gleiche Strecke, Startwerte, Sollwerte und Störungen je Strategie. Zuerst harte Grenzen prüfen. IAE nur auf vergleichbaren Horizonten und Einheiten bewerten. Alle abgebrochenen Episoden gesondert im Nenner führen. Die IDs sind Platzhalter für die geplanten Daten- und Komponentenregister. Der Resolver muss vor einer Ausführung alle Digests, Nutzungsrechte, Umgebungsstände und Versionen ergänzen. Unauflösbare Ressourcen blockieren den Run. Für deterministische Strategien nur unabhängige Szenarien als Stichproben zählen.

**Entscheidung vorab.** Bessere Primärmetrik allein reicht nicht. Zuerst die Pflichtprüfungen im Fachkapitel und die Vollständigkeit des Reports prüfen. Danach gepaarte Differenz, Unsicherheit und Ressourcenbudget bewerten. Liegt das Konfidenzintervall über der vereinbarten Schadensgrenze im ungünstigen Bereich oder bleibt das Ergebnis unklar, behält die Referenz ihren Status. Rohresultate und negative Befunde bleiben erhalten.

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

Monatlich neue Arbeiten aus arXiv, ACL Anthology, OpenReview, Fachzeitschriften, Modellkarten und offiziellen Projektreleases sichten. Datensatzrevisionen und Schemaänderungen vor jeder neuen Studie prüfen. Jeder Bericht nennt den letzten erfolgreich verifizierten Quellenstand. Eine fehlgeschlagene Synchronisation sichtbar markieren. Kein automatisches Umschalten auf einen neuen Stand.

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

1. **Pull Request.** Nur betroffene Pakete und deren abhängige Consumer-Suites wählen. Erst Formatting, Lint, Typen, Schema- und Importgrenzen. Dann Unit- und Property-Tests. Für gemeinsame Verträge immer die Mini-Suiten aller registrierten Consumer. Keine GPU, keine echten Fälle, keine externen Modellabfragen.
2. **Merge.** Wheels bauen, in frischer Umgebung installieren, CLI und API testen, Docker-Image falls relevant bauen, SBOM erzeugen und Abhängigkeiten prüfen. Ein gesonderter Job testet, dass kein lokaler Workspace-Import ein fehlendes Wheel verdeckt.
3. **Geplanter Dev-Lauf.** Auf kontrolliertem Runner bei neuen Eingaben oder Komponenten Benchmarks mit freigegebenen Entwicklungsdaten starten. Unveränderte teure Features über validierte Caches wiederverwenden. Keine unüberprüften externen Pull Requests auf privaten Runnern.
4. **Release.** Expliziter manueller Start für geschützte Holdouts, Ergebnisreview, Artefakt-Attestierung, Changelog, reproduzierbare Berichtsgenerierung. Kein automatischer Push vertraulicher Dateien. Kosten- und Laufzeitlimit setzen.
5. **Nach Release.** Rollback auf vorherige Artefaktversion testen. Geänderte Quellen und Softwarestände als neue Kandidaten behandeln. Ein geplanter Aktualisierungslauf öffnet bei Bedarf einen überprüfbaren Änderungsvorschlag.

[GitHub empfiehlt das Fixieren von Actions auf vollständige Commit-SHAs](https://docs.github.com/en/actions/reference/security/secure-use). Standardberechtigung `contents: read`, Schreib- und OIDC-Rechte nur in benötigten Releasejobs. Reusable Workflows ebenfalls unveränderlich referenzieren. Keine lang lebenden Veröffentlichungstoken in den Repos. [MLflow Dataset Tracking](https://mlflow.org/docs/latest/dataset) für Datensatzbezug nutzen, die kanonischen Manifeste dennoch im portablen Format behalten.

### Beobachtbarkeit und Wiederherstellung

Ein Trace spannt `resolve → load → preprocess → infer → score → publish` auf. Attribute sind Run-ID, Komponenten-ID, Dauer, Größenklasse und Fehlercode. Keine Falltexte in Span-Namen. Prometheus-Metriken für Queue-Länge, Versuche, Fehlerquoten, Ressourcen und Latenz, keine Fall-IDs als Labels. Im UI zwischen Datenfehler, Modellfehler, Richtlinienabbruch und Infrastrukturfehler unterscheiden.

Nur vorübergehende Netzwerkfehler mit begrenztem Backoff und Jitter erneut versuchen. Fehlerhafte Eingaben und unzulässige Operationen sofort beenden. Ist ein Modell nicht verfügbar, keinen stillen Ersatz im laufenden Benchmark verwenden. Ein expliziter Fallback ist eine eigene Variante. Wiederherstellung monatlich mit Mini-Studie aus Datenmanifest und Artefaktarchiv testen.

## 7. Start und Abnahme

### Die ersten vier Pull Requests

| PR | Umfang | Prüfergebnis |
|---|---|---|
| 1 | CPU-Beispiel und künstliche Grenzfälle als pytest-Tests | ohne Netzwerk aus frischem Checkout reproduzierbar |
| 2 | erster Loader, Datenmanifest und Referenzstrategie `pi_antiwindup` | Gruppen und Zeitverfügbarkeit geprüft, kein Zugriff auf Referenzlabels |
| 3 | Strategie `constrained_mpc` und gepaarte Auswertung | Ergebnis mit `integral_absolute_error`, Ausfällen, Laufzeit und Grenzen |
| 4 | E01-Import oder Export und externe Vertragstests | andere Repos können Beispiel konsumieren, ohne das Arbeitsverzeichnis des Erzeugers zu kennen |

**Arbeitsauftrag für Coding-Agenten.** Nur den relevanten Epic, bestehende ADRs, Vertragsversionen und Arbeitsregeln laden. Zuerst einen reproduzierbaren Grenzfall festhalten. Inkrementell implementieren und betroffene Consumer testen. Keine Anpassung der Referenzlabels zur Verbesserung eines Testergebnisses. Veränderungen gemeinsamer Schnittstellen mit Migration und Rollback dokumentieren. Ergebnis als Reviewvorschlag mit Testprotokoll liefern. Keine automatische Publikation fremder Daten oder Änderung anderer Repositories.

**Versionierung.** Patch für rückwärtskompatible Korrektur, Minor für kompatible Erweiterung, Major bei brechender API. Bei einem korrigierten Metriknenner zusätzlich neue Metrikrevision und Neuberechnung beider Varianten. Bei neuem Datensatz Brückenlauf mit alter Referenz. In Releases auf Entwicklerseite eine kurze englische Beschreibung, Architektur, Demo, Ergebnisdatei und Grenzen zeigen. Im öffentlichen Profil nur echte Messungen verwenden.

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
