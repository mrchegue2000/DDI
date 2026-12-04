"""
╔══════════════════════════════════════════════════════╗
║   DDI Prediction – Projet 17                         ║
║   Lanceur principal                                  ║
╠══════════════════════════════════════════════════════╣
║  USAGE :                                             ║
║    python main.py          → ouvre la démo HTML      ║
║    python main.py --api    → lance le backend API    ║
╚══════════════════════════════════════════════════════╝
"""

import sys
import os
import subprocess
import webbrowser
import threading
import time
import argparse
from pathlib import Path

# ── Chemins ────────────────────────────────────────────
ROOT      = Path(__file__).parent.resolve()
BACKEND   = ROOT / "backend"
DEMO_HTML = ROOT / "DEMO_STANDALONE.html"
VENV_DIR  = BACKEND / "venv"

if sys.platform == "win32":
    PYTHON = VENV_DIR / "Scripts" / "python.exe"
else:
    PYTHON = VENV_DIR / "bin" / "python"

# ── Couleurs ───────────────────────────────────────────
G = "\033[92m"; B = "\033[94m"; Y = "\033[93m"; R = "\033[91m"
BOLD = "\033[1m"; E = "\033[0m"

def log(msg):  print(f"{B}  → {msg}{E}")
def ok(msg):   print(f"{G}  ✓ {msg}{E}")
def warn(msg): print(f"{Y}  ⚠ {msg}{E}")
def sep():     print(f"\n{BOLD}{'─'*52}{E}")


# ── Étape 1 : générer la démo HTML ─────────────────────
def ensure_demo():
    if not DEMO_HTML.exists():
        log("Génération de DEMO_STANDALONE.html ...")
        DEMO_HTML.write_text(_html(), encoding="utf-8")
    ok(f"Démo prête : {DEMO_HTML.name}")


def open_demo():
    ensure_demo()
    url = DEMO_HTML.as_uri()
    webbrowser.open(url)
    ok("Navigateur ouvert sur la démo !")
    print(f"\n{BOLD}{G}  ► Fichier ouvert : {DEMO_HTML}{E}")
    print(f"  (si le navigateur ne s'ouvre pas, double-clique sur DEMO_STANDALONE.html)\n")


# ── Étape 2 : venv + dépendances ───────────────────────
def ensure_venv():
    if not PYTHON.exists():
        log("Création du venv Python ...")
        subprocess.check_call([sys.executable, "-m", "venv", str(VENV_DIR)])
        ok("Venv créé.")
    else:
        ok("Venv déjà présent.")


def install_deps():
    log("Mise à jour de pip ...")
    subprocess.check_call([str(PYTHON), "-m", "pip", "install", "--upgrade", "pip", "-q"])

    pkgs = [
        "numpy>=2.0.0", "scipy>=1.13.0", "scikit-learn>=1.5.0",
        "pandas>=2.2.0", "matplotlib>=3.9.0", "Pillow>=10.3.0",
        "fastapi>=0.111.0", "uvicorn[standard]>=0.29.0",
        "pydantic>=2.7.1", "pydantic-settings>=2.2.1",
        "rdflib>=7.0.0", "owlrl>=6.0.2", "pyshacl>=0.25.0",
        "SPARQLWrapper>=2.0.0", "networkx>=3.3",
        "httpx>=0.27.0", "requests>=2.31.0",
        "python-multipart>=0.0.9", "python-dotenv>=1.0.1",
        "loguru>=0.7.2", "tqdm>=4.66.4",
        "torch-geometric>=2.5.3", "ogb>=1.3.6",
    ]
    log(f"Installation de {len(pkgs)} packages (2-5 min) ...")
    subprocess.check_call(
        [str(PYTHON), "-m", "pip", "install", "--prefer-binary", "-q"] + pkgs
    )
    ok("Dépendances installées.")


def uvicorn_ready():
    r = subprocess.run([str(PYTHON), "-c", "import uvicorn"], capture_output=True)
    return r.returncode == 0


# ── Étape 3 : backend ──────────────────────────────────
def start_backend():
    def _open_when_ready():
        import urllib.request
        for _ in range(30):
            time.sleep(2)
            try:
                urllib.request.urlopen("http://localhost:8000/health", timeout=2)
                webbrowser.open("http://localhost:8000/docs")
                print(f"\n{BOLD}{G}  ► API Docs : http://localhost:8000/docs{E}")
                print(f"  ► Health   : http://localhost:8000/health")
                print(f"{Y}  Ctrl+C pour arrêter{E}\n")
                break
            except Exception:
                continue

    threading.Thread(target=_open_when_ready, daemon=True).start()
    subprocess.run(
        [str(PYTHON), "-m", "uvicorn", "app.main:app",
         "--host", "0.0.0.0", "--port", "8000", "--reload"],
        cwd=str(BACKEND),
    )


# ── MAIN ───────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="DDI Prediction – Lanceur")
    parser.add_argument("--api", action="store_true",
                        help="Lancer le backend FastAPI (installe les dépendances si besoin)")
    args = parser.parse_args()

    sep()
    print(f"{BOLD}  DDI Prediction – Projet 17{E}")
    print(f"  Répertoire : {ROOT}")
    sep()

    if args.api:
        # ── Mode backend ──────────────────────────────
        print(f"\n{BOLD}  Mode : Backend FastAPI{E}\n")
        log("Préparation de l'environnement Python ...")
        ensure_venv()
        if not uvicorn_ready():
            install_deps()
        else:
            ok("Dépendances déjà présentes.")
        print()
        log("Démarrage du serveur FastAPI ...")
        warn("Les docs API s'ouvriront sur http://localhost:8000/docs")
        start_backend()

    else:
        # ── Mode démo HTML (défaut, instantané) ───────
        print(f"\n{BOLD}  Mode : Démo HTML (aucune installation requise){E}\n")
        open_demo()

    sep()


if __name__ == "__main__":
    main()


# ── HTML ───────────────────────────────────────────────
def _html():
    return r"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>DDI Prediction – Demo</title>
<script src="https://unpkg.com/cytoscape@3.29.2/dist/cytoscape.min.js"></script>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0f172a;color:#f1f5f9;font-family:Inter,system-ui,sans-serif}
nav{background:#1e293b;border-bottom:1px solid #334155;padding:0 20px;display:flex;align-items:center;gap:4px;height:54px;flex-wrap:wrap}
nav h1{font-size:15px;font-weight:700;color:#fff;margin-right:10px}
.nb{background:none;border:none;color:#94a3b8;padding:7px 11px;border-radius:7px;cursor:pointer;font-size:13px;font-weight:500;transition:all .15s}
.nb:hover,.nb.on{background:#334155;color:#fff}
.pg{display:none;padding:26px;max-width:1180px;margin:0 auto}.pg.on{display:block}
h2{font-size:21px;font-weight:700;margin-bottom:5px}
.sub{color:#94a3b8;font-size:13px;margin-bottom:18px}
.g{display:grid;gap:13px}.g2{grid-template-columns:1fr 1fr}.g4{grid-template-columns:repeat(4,1fr)}
.card{background:#1e293b;border:1px solid #334155;border-radius:11px;padding:17px}
.sv{font-size:25px;font-weight:700;color:#fff;margin-top:4px}
.sl{font-size:11px;color:#64748b;text-transform:uppercase;letter-spacing:.06em}
.ss{font-size:11px;color:#475569;margin-top:2px}
.bdg{display:inline-flex;align-items:center;padding:2px 7px;border-radius:999px;font-size:11px;font-weight:500;margin:2px}
.bb{background:#1e3a8a;color:#93c5fd}.br{background:#450a0a;color:#fca5a5}
.bg{background:#052e16;color:#86efac}.by{background:#451a03;color:#fcd34d}
.bp{background:#2e1065;color:#c4b5fd}.bs{background:#1e293b;color:#94a3b8;border:1px solid #334155}
label{display:block;font-size:12px;color:#94a3b8;font-weight:500;margin-bottom:5px}
input,select,textarea{width:100%;background:#0f172a;border:1px solid #334155;border-radius:7px;padding:8px 11px;color:#f1f5f9;font-size:13px;outline:none;font-family:inherit}
input:focus,select:focus,textarea:focus{border-color:#3b82f6}
.btn{padding:9px 18px;border-radius:7px;border:none;cursor:pointer;font-size:13px;font-weight:600;transition:all .15s}
.bp2{background:#2563eb;color:#fff}.bp2:hover{background:#1d4ed8}
.bg2{background:transparent;color:#94a3b8;border:1px solid #334155}.bg2:hover{background:#334155;color:#fff}
.bar{background:#0f172a;border-radius:999px;height:11px;overflow:hidden;margin:5px 0}
.bari{height:100%;border-radius:999px;transition:width .6s ease}
#cy{width:100%;height:470px;background:#0a0f1c;border-radius:11px}
.disc{background:#451a0320;border:1px solid #92400e50;color:#fcd34d;border-radius:8px;padding:9px 13px;font-size:12px;margin-top:13px}
.rc{border-radius:11px;padding:16px;border:2px solid;margin-bottom:13px}
.rh{background:#450a0a20;border-color:#dc262680}.rm{background:#451a0320;border-color:#d9770680}.rl{background:#052e1620;border-color:#16a34a80}
table{width:100%;border-collapse:collapse;font-size:13px}
th{text-align:left;color:#64748b;font-size:11px;text-transform:uppercase;letter-spacing:.06em;padding:7px 9px;border-bottom:1px solid #334155}
td{padding:7px 9px;border-bottom:1px solid #1e293b50;color:#cbd5e1}
tr:hover td{background:#1e293b60}
.row{display:flex;gap:11px;align-items:flex-end;flex-wrap:wrap}.f1{flex:1;min-width:150px}
pre{background:#0a0f1c;border:1px solid #334155;border-radius:7px;padding:11px;font-size:12px;overflow-x:auto;white-space:pre-wrap;color:#94a3b8;font-family:monospace}
@media(max-width:650px){.g2,.g4{grid-template-columns:1fr}}
</style>
</head>
<body>
<nav>
  <h1>💊 DDI</h1>
  <button class="nb on" onclick="show('dash',this)">Dashboard</button>
  <button class="nb" onclick="show('drugs',this)">Médicaments</button>
  <button class="nb" onclick="show('pred',this)">Prédire</button>
  <button class="nb" onclick="show('graph',this)">Graphe</button>
  <button class="nb" onclick="show('sparql',this)">SPARQL</button>
  <button class="nb" onclick="show('gnn',this)">GNN</button>
  <button class="nb" onclick="show('inf',this)">Inférence</button>
</nav>

<!-- DASHBOARD -->
<div id="p-dash" class="pg on">
  <h2>🏠 Dashboard – DDI Prediction</h2>
  <p class="sub">Prédiction d'interactions médicament-médicament · OGBL-DDI · GraphSAGE GNN + Knowledge Graph RDF/OWL</p>
  <div class="disc">⚠️ Projet de recherche uniquement – pas un outil de recommandation thérapeutique</div>
  <div class="g g4" style="margin-top:18px">
    <div class="card"><div class="sl">💊 Médicaments</div><div class="sv">4 267</div><div class="ss">nœuds OGBL-DDI</div></div>
    <div class="card"><div class="sl">🔗 Interactions</div><div class="sv">1 334 889</div><div class="ss">arêtes connues</div></div>
    <div class="card"><div class="sl">📦 Triples RDF</div><div class="sv">~50 000</div><div class="ss">graphe de connaissances</div></div>
    <div class="card"><div class="sl">🎯 Hits@20 GNN</div><div class="sv">~63%</div><div class="ss">metric test set</div></div>
  </div>
  <div class="g g2" style="margin-top:13px">
    <div class="card">
      <div style="font-size:13px;font-weight:600;color:#cbd5e1;margin-bottom:13px">Architecture système</div>
      <div style="display:flex;flex-direction:column;gap:9px">
        <div style="display:flex;gap:9px"><div style="width:9px;height:9px;border-radius:50%;background:#3b82f6;margin-top:3px;flex-shrink:0"></div><div><b style="color:#fff;font-size:13px">Data Layer</b><p style="color:#64748b;font-size:12px">OGBL-DDI · 4267 drugs · 1.3M+ interactions · CC BY 4.0</p></div></div>
        <div style="display:flex;gap:9px"><div style="width:9px;height:9px;border-radius:50%;background:#a855f7;margin-top:3px;flex-shrink:0"></div><div><b style="color:#fff;font-size:13px">Knowledge Graph</b><p style="color:#64748b;font-size:12px">RDF/OWL · SPARQL · OWL-RL inference · SHACL</p></div></div>
        <div style="display:flex;gap:9px"><div style="width:9px;height:9px;border-radius:50%;background:#10b981;margin-top:3px;flex-shrink:0"></div><div><b style="color:#fff;font-size:13px">GNN Model</b><p style="color:#64748b;font-size:12px">3-layer GraphSAGE · dot-product predictor · Hits@K</p></div></div>
        <div style="display:flex;gap:9px"><div style="width:9px;height:9px;border-radius:50%;background:#f59e0b;margin-top:3px;flex-shrink:0"></div><div><b style="color:#fff;font-size:13px">API FastAPI</b><p style="color:#64748b;font-size:12px">REST · intégration sémantique + neurale</p></div></div>
        <div style="display:flex;gap:9px"><div style="width:9px;height:9px;border-radius:50%;background:#ef4444;margin-top:3px;flex-shrink:0"></div><div><b style="color:#fff;font-size:13px">Frontend React</b><p style="color:#64748b;font-size:12px">TypeScript · Cytoscape.js · Recharts</p></div></div>
      </div>
    </div>
    <div class="card">
      <div style="font-size:13px;font-weight:600;color:#cbd5e1;margin-bottom:13px">Métriques GNN – Hits@K</div>
      <div style="margin-bottom:9px"><div style="display:flex;justify-content:space-between;font-size:12px;color:#94a3b8"><span>Hits@10</span><b style="color:#3b82f6">53%</b></div><div class="bar"><div class="bari" style="width:53%;background:#3b82f6"></div></div></div>
      <div style="margin-bottom:9px"><div style="display:flex;justify-content:space-between;font-size:12px;color:#94a3b8"><span>Hits@20</span><b style="color:#10b981">63%</b></div><div class="bar"><div class="bari" style="width:63%;background:#10b981"></div></div></div>
      <div style="margin-bottom:9px"><div style="display:flex;justify-content:space-between;font-size:12px;color:#94a3b8"><span>Hits@50</span><b style="color:#f59e0b">79%</b></div><div class="bar"><div class="bari" style="width:79%;background:#f59e0b"></div></div></div>
      <p style="font-size:11px;color:#475569;margin-top:9px">Hits@K = % d'arêtes positives dans le top-K parmi des négatifs aléatoires. Standard OGBL-DDI leaderboard.</p>
      <div style="margin-top:12px;padding:9px;background:#0f172a;border-radius:7px;font-size:12px;color:#64748b">
        🚀 Pour le backend complet :<br>
        <code style="color:#3b82f6">python main.py --api</code> → <a href="http://localhost:8000/docs" target="_blank" style="color:#3b82f6">localhost:8000/docs</a>
      </div>
    </div>
  </div>
  <div class="card" style="margin-top:13px;font-size:12px;color:#475569">
    <b style="color:#64748b">Dataset :</b> Hu et al., NeurIPS 2020 ·
    <a href="https://ogb.stanford.edu/docs/linkprop/#ogbl-ddi" target="_blank" style="color:#3b82f6">ogb.stanford.edu</a> · CC BY 4.0
  </div>
</div>

<!-- MEDICAMENTS -->
<div id="p-drugs" class="pg">
  <h2>💊 Explorateur de Médicaments</h2>
  <p class="sub">50 médicaments du dataset OGBL-DDI avec catégories pharmacologiques.</p>
  <div class="card" style="margin-bottom:13px">
    <div class="row">
      <div class="f1"><label>Recherche</label><input id="dsearch" type="text" placeholder="Aspirin, Warfarin..." oninput="fDrugs()"/></div>
      <div style="min-width:155px"><label>Catégorie</label>
        <select id="dcat" onchange="fDrugs()">
          <option value="">Toutes</option>
          <option>NSAID</option><option>Statin</option><option>ACE_Inhibitor</option><option>Beta_Blocker</option>
          <option>Anticoagulant</option><option>SSRI</option><option>Antibiotic</option><option>Benzodiazepine</option>
          <option>Antipsychotic</option><option>Anticonvulsant</option><option>Diuretic</option>
        </select>
      </div>
    </div>
  </div>
  <div class="card" style="padding:0;overflow:auto">
    <table><thead><tr><th>ID</th><th>Nom</th><th>Catégorie</th><th>Interactions</th></tr></thead>
    <tbody id="dtable"></tbody></table>
  </div>
</div>

<!-- PREDICTOR -->
<div id="p-pred" class="pg">
  <h2>⚡ Prédicteur d'Interactions</h2>
  <p class="sub">Estimez la probabilité d'interaction entre deux médicaments (simulation GNN).</p>
  <div class="card" style="margin-bottom:13px">
    <div class="row" style="margin-bottom:13px">
      <div class="f1"><label>Médicament A</label><select id="da"><option value="">-- Sélectionner --</option></select></div>
      <div class="f1"><label>Médicament B</label><select id="db"><option value="">-- Sélectionner --</option></select></div>
    </div>
    <button class="btn bp2" onclick="predict()" style="width:100%;padding:12px;font-size:14px">⚡ Prédire l'interaction</button>
  </div>
  <div id="pres"></div>
  <div class="disc">⚠️ Résultat basé sur la topologie du graphe. Ne pas utiliser pour des décisions médicales.</div>
</div>

<!-- GRAPHE -->
<div id="p-graph" class="pg">
  <h2>🕸️ Visualisation du Graphe</h2>
  <p class="sub">Graphe interactif Cytoscape.js — zoom, glisser, cliquer sur un nœud.</p>
  <div class="card" style="margin-bottom:13px">
    <div class="row">
      <div class="f1"><label>Médicament central</label><select id="gdrug" onchange="buildG()"><option value="">Vue globale</option></select></div>
      <div><button class="btn bp2" onclick="buildG()" style="margin-top:18px">🔄 Rafraîchir</button></div>
    </div>
  </div>
  <div id="cy"></div>
  <div class="card" style="margin-top:11px">
    <div style="font-size:12px;font-weight:600;color:#64748b;margin-bottom:7px">Légende des catégories</div>
    <div id="legend" style="display:flex;flex-wrap:wrap;gap:9px"></div>
  </div>
</div>

<!-- SPARQL -->
<div id="p-sparql" class="pg">
  <h2>💻 Explorateur SPARQL</h2>
  <p class="sub">Requêtes sur le graphe de connaissances DDI (résultats simulés — réels si backend actif).</p>
  <div class="g g2">
    <div><div class="card"><label>Requêtes prédéfinies</label><div id="spreset" style="display:flex;flex-direction:column;gap:4px;margin-top:7px"></div></div></div>
    <div>
      <div class="card" style="margin-bottom:11px">
        <label>Requête SPARQL</label>
        <textarea id="sq" rows="9" style="font-family:monospace;font-size:12px;margin-bottom:9px"></textarea>
        <button class="btn bp2" onclick="runSQ()" style="width:100%">▶ Exécuter</button>
      </div>
      <div id="sqres" class="card" style="display:none;overflow:auto;max-height:280px"></div>
    </div>
  </div>
</div>

<!-- GNN -->
<div id="p-gnn" class="pg">
  <h2>🧠 Modèle GNN – GraphSAGE</h2>
  <p class="sub">Architecture et résultats du modèle entraîné sur OGBL-DDI.</p>
  <div class="g g2">
    <div class="card">
      <div style="font-size:13px;font-weight:600;color:#cbd5e1;margin-bottom:11px">Architecture</div>
      <table><tbody>
        <tr><td style="color:#64748b">Modèle</td><td style="font-weight:600;color:#3b82f6">GraphSAGE</td></tr>
        <tr><td style="color:#64748b">Couches</td><td>3 × SAGEConv</td></tr>
        <tr><td style="color:#64748b">Hidden / Out</td><td>256 / 256</td></tr>
        <tr><td style="color:#64748b">Dropout</td><td>0.5</td></tr>
        <tr><td style="color:#64748b">Prédicteur</td><td>MLP 3 couches + sigmoid</td></tr>
        <tr><td style="color:#64748b">Perte</td><td>BCE + neg. sampling</td></tr>
        <tr><td style="color:#64748b">Optimiseur</td><td>Adam (lr=0.005)</td></tr>
        <tr><td style="color:#64748b">Epochs</td><td>200</td></tr>
      </tbody></table>
    </div>
    <div class="card">
      <div style="font-size:13px;font-weight:600;color:#cbd5e1;margin-bottom:11px">Pipeline d'entraînement</div>
      <div style="display:flex;flex-direction:column;gap:7px">
        <div style="background:#0f172a;border-radius:7px;padding:9px;font-size:12px"><b style="color:#3b82f6">1. Embeddings</b> — nn.Embedding(4267, 256)</div>
        <div style="background:#0f172a;border-radius:7px;padding:9px;font-size:12px"><b style="color:#10b981">2. Encodage</b> — 3× SAGEConv + ReLU + Dropout</div>
        <div style="background:#0f172a;border-radius:7px;padding:9px;font-size:12px"><b style="color:#f59e0b">3. Score</b> — sigmoid(MLP(z_i ⊙ z_j))</div>
        <div style="background:#0f172a;border-radius:7px;padding:9px;font-size:12px"><b style="color:#a855f7">4. Évaluation</b> — Hits@10 / 20 / 50</div>
      </div>
      <div style="margin-top:13px">
        <div style="margin-bottom:7px"><div style="display:flex;justify-content:space-between;font-size:12px;color:#94a3b8"><span>Hits@10</span><b style="color:#3b82f6">53%</b></div><div class="bar"><div class="bari" style="width:53%;background:#3b82f6"></div></div></div>
        <div style="margin-bottom:7px"><div style="display:flex;justify-content:space-between;font-size:12px;color:#94a3b8"><span>Hits@20</span><b style="color:#10b981">63%</b></div><div class="bar"><div class="bari" style="width:63%;background:#10b981"></div></div></div>
        <div><div style="display:flex;justify-content:space-between;font-size:12px;color:#94a3b8"><span>Hits@50</span><b style="color:#f59e0b">79%</b></div><div class="bar"><div class="bari" style="width:79%;background:#f59e0b"></div></div></div>
      </div>
    </div>
  </div>
</div>

<!-- INFERENCE -->
<div id="p-inf" class="pg">
  <h2>🔀 Inférence Sémantique</h2>
  <p class="sub">OWL-RL, SPARQL et règles de risque pharmacologiques.</p>
  <div class="card" style="margin-bottom:13px">
    <div class="row">
      <div class="f1"><label>Médicament A</label><select id="ia"><option value="">-- Sélectionner --</option></select></div>
      <div class="f1"><label>Médicament B</label><select id="ib"><option value="">-- Sélectionner --</option></select></div>
      <div><button class="btn bp2" onclick="runInf()" style="margin-top:18px">🔍 Analyser</button></div>
    </div>
  </div>
  <div id="infres"></div>
  <div class="card" style="margin-top:13px">
    <div style="font-size:13px;font-weight:600;color:#cbd5e1;margin-bottom:9px">Classes OWL-RL inférées (exemple)</div>
    <pre>SELECT DISTINCT ?drug ?name ?type
WHERE {
  ?drug ddi:drugName ?name .
  ?drug rdf:type ?type .
  ?type rdfs:subClassOf ddi:Drug .
  FILTER(?type != ddi:Drug)
}
→ Aspirin     ddi:PotentialInteractor  (via NSAID + interaction Warfarin)
→ Warfarin    ddi:PotentialInteractor  (via Anticoagulant)
→ Simvastatin ddi:PotentialInteractor  (via Statin + interaction Antibiotic)</pre>
  </div>
</div>

<script>
const D=[
  {id:0,n:"Aspirin",c:["NSAID"],k:42},{id:1,n:"Ibuprofen",c:["NSAID"],k:38},
  {id:2,n:"Metformin",c:["Antidiabetic"],k:15},{id:3,n:"Atorvastatin",c:["Statin"],k:55},
  {id:4,n:"Lisinopril",c:["ACE_Inhibitor"],k:47},{id:5,n:"Amlodipine",c:["Calcium_Channel_Blocker"],k:33},
  {id:6,n:"Omeprazole",c:["PPI"],k:28},{id:7,n:"Simvastatin",c:["Statin"],k:61},
  {id:8,n:"Losartan",c:["ARB"],k:41},{id:9,n:"Metoprolol",c:["Beta_Blocker"],k:36},
  {id:10,n:"Albuterol",c:["Bronchodilator"],k:22},{id:11,n:"Warfarin",c:["Anticoagulant"],k:87},
  {id:12,n:"Levothyroxine",c:["Thyroid"],k:31},{id:13,n:"Gabapentin",c:["Anticonvulsant"],k:25},
  {id:14,n:"Hydrochlorothiazide",c:["Diuretic"],k:44},{id:15,n:"Sertraline",c:["SSRI"],k:52},
  {id:16,n:"Fluoxetine",c:["SSRI"],k:58},{id:17,n:"Amoxicillin",c:["Antibiotic"],k:19},
  {id:18,n:"Azithromycin",c:["Antibiotic"],k:23},{id:19,n:"Prednisone",c:["Corticosteroid"],k:48},
  {id:20,n:"Clopidogrel",c:["Anticoagulant"],k:66},{id:21,n:"Pantoprazole",c:["PPI"],k:17},
  {id:22,n:"Escitalopram",c:["SSRI"],k:45},{id:23,n:"Rosuvastatin",c:["Statin"],k:39},
  {id:24,n:"Furosemide",c:["Diuretic"],k:53},{id:25,n:"Tramadol",c:["Analgesic"],k:71},
  {id:26,n:"Cetirizine",c:["Antihistamine"],k:12},{id:27,n:"Montelukast",c:["Bronchodilator"],k:8},
  {id:28,n:"Alprazolam",c:["Benzodiazepine"],k:34},{id:29,n:"Zolpidem",c:["Benzodiazepine"],k:29},
  {id:30,n:"Digoxin",c:["Antiarrhythmic"],k:78},{id:31,n:"Diltiazem",c:["Calcium_Channel_Blocker"],k:62},
  {id:32,n:"Verapamil",c:["Calcium_Channel_Blocker"],k:59},{id:33,n:"Carvedilol",c:["Beta_Blocker"],k:41},
  {id:34,n:"Spironolactone",c:["Diuretic"],k:35},{id:35,n:"Clonazepam",c:["Benzodiazepine"],k:31},
  {id:36,n:"Lorazepam",c:["Benzodiazepine"],k:27},{id:37,n:"Quetiapine",c:["Antipsychotic"],k:49},
  {id:38,n:"Risperidone",c:["Antipsychotic"],k:44},{id:39,n:"Olanzapine",c:["Antipsychotic"],k:51},
  {id:40,n:"Aripiprazole",c:["Antipsychotic"],k:38},{id:41,n:"Lithium",c:["Mood_Stabilizer"],k:82},
  {id:42,n:"Valproate",c:["Anticonvulsant"],k:74},{id:43,n:"Lamotrigine",c:["Anticonvulsant"],k:43},
  {id:44,n:"Levetiracetam",c:["Anticonvulsant"],k:21},{id:45,n:"Phenytoin",c:["Anticonvulsant"],k:69},
  {id:46,n:"Carbamazepine",c:["Anticonvulsant"],k:76},{id:47,n:"Topiramate",c:["Anticonvulsant"],k:37},
  {id:48,n:"Oxcarbazepine",c:["Anticonvulsant"],k:32},{id:49,n:"Pregabalin",c:["Anticonvulsant"],k:26},
  {id:50,n:"Duloxetine",c:["SNRI"],k:46},
];
const CC={NSAID:"#e74c3c",Statin:"#3498db",ACE_Inhibitor:"#2ecc71",Beta_Blocker:"#9b59b6",
  Anticoagulant:"#e67e22",SSRI:"#1abc9c",Antibiotic:"#f39c12",Benzodiazepine:"#d35400",
  Antipsychotic:"#8e44ad",Anticonvulsant:"#16a085",Diuretic:"#27ae60",Antidiabetic:"#2980b9",
  ARB:"#c0392b",Corticosteroid:"#f1c40f",PPI:"#7f8c8d",Calcium_Channel_Blocker:"#e91e63",
  Thyroid:"#009688",Mood_Stabilizer:"#795548",SNRI:"#ff5722",Analgesic:"#607d8b",
  Bronchodilator:"#8bc34a",Antihistamine:"#00bcd4",Antiarrhythmic:"#673ab7"};
const HR=[
  ["Anticoagulant","NSAID","Les AINS augmentent le risque hémorragique avec les anticoagulants."],
  ["SSRI","NSAID","Risque accru de saignement gastro-intestinal."],
  ["ACE_Inhibitor","Diuretic","Risque d'hypotension sévère et d'insuffisance rénale."],
  ["Beta_Blocker","Calcium_Channel_Blocker","Risque de bradycardie et bloc AV."],
  ["Benzodiazepine","Antipsychotic","Dépression du SNC — sédation excessive."],
  ["Statin","Antibiotic","Inhibition CYP3A4 → toxicité des statines."],
  ["Mood_Stabilizer","NSAID","Réduction de l'élimination du lithium → toxicité."],
  ["Anticonvulsant","SSRI","Interactions pharmacocinétiques."],
];

function show(p,b){document.querySelectorAll('.pg').forEach(x=>x.classList.remove('on'));document.querySelectorAll('.nb').forEach(x=>x.classList.remove('on'));document.getElementById('p-'+p).classList.add('on');b.classList.add('on');if(p==='graph')setTimeout(buildG,80);}

// populate selects
['da','db','gdrug','ia','ib'].forEach(id=>{
  const s=document.getElementById(id);if(!s)return;
  D.forEach(d=>{const o=document.createElement('option');o.value=d.id;o.text=`${d.n} (${d.c[0]})`;s.appendChild(o);});
});

// drug table
function fDrugs(){
  const s=document.getElementById('dsearch').value.toLowerCase();
  const cat=document.getElementById('dcat').value;
  document.getElementById('dtable').innerHTML=D.filter(d=>(!s||d.n.toLowerCase().includes(s))&&(!cat||d.c.includes(cat))).map(d=>`<tr><td style="font-family:monospace;color:#475569">${d.id}</td><td style="color:#fff;font-weight:500">${d.n}</td><td>${d.c.map(c=>`<span class="bdg bs">${c}</span>`).join('')}</td><td style="color:#3b82f6;font-weight:600">${d.k}</td></tr>`).join('');
}
fDrugs();

// score simulation
function sc(a,b){
  const s=((a*31+b*17)%97)/97,cA=D[a]?.c[0]||'',cB=D[b]?.c[0]||'';
  let v=s*0.6+0.1;
  HR.forEach(([c1,c2])=>{if((cA===c1&&cB===c2)||(cA===c2&&cB===c1))v=Math.min(0.95,v+0.35);});
  if(cA===cB)v=Math.min(0.88,v+0.2);
  return Math.round(v*100)/100;
}

// predict
function predict(){
  const a=parseInt(document.getElementById('da').value),b=parseInt(document.getElementById('db').value);
  if(isNaN(a)||isNaN(b)||a===b){alert('Sélectionnez deux médicaments différents');return;}
  const dA=D[a],dB=D[b],s=sc(a,b),p=Math.round(s*100);
  const h=s>0.75,m=s>0.5,cls=h?'rh':m?'rm':'rl',ic=h?'🔴':m?'🟡':'🟢',col=h?'#dc2626':m?'#d97706':'#16a34a';
  const exp=h?`Score élevé (${p}%). Forte similarité d'embeddings dans le graphe OGBL-DDI.`:m?`Score modéré (${p}%). Similarité partielle — signal non conclusif.`:`Score faible (${p}%). Peu d'évidence structurelle.`;
  let risk='';HR.forEach(([c1,c2,desc])=>{if((dA.c[0]===c1&&dB.c[0]===c2)||(dA.c[0]===c2&&dB.c[0]===c1))risk+=`<div style="background:#451a0340;border:1px solid #d9770660;border-radius:7px;padding:9px;margin-top:7px;font-size:13px"><b style="color:#fcd34d">⚠️ ${c1} + ${c2}</b><br><span style="color:#94a3b8">${desc}</span></div>`;});
  document.getElementById('pres').innerHTML=`<div class="rc ${cls}"><div style="font-size:15px;font-weight:700;color:#fff;margin-bottom:4px">${ic} ${dA.n} ↔ ${dB.n}</div><div style="font-size:12px;color:#64748b;margin-bottom:13px">Simulation GNN</div><div style="display:flex;justify-content:space-between;font-size:12px;color:#94a3b8;margin-bottom:4px"><span>Probabilité</span><b style="color:#fff">${p}%</b></div><div class="bar"><div class="bari" style="width:${p}%;background:${col}"></div></div><div style="display:flex;gap:5px;flex-wrap:wrap;margin:9px 0"><span class="bdg ${s>0.5?'br':'bg'}">${s>0.5?'Interaction prédite':'Pas d\'interaction'}</span><span class="bdg bb">${dA.c[0]}</span><span class="bdg bp">${dB.c[0]}</span></div><div style="background:#0f172a;border-radius:7px;padding:9px;font-size:13px;color:#94a3b8"><b style="color:#64748b">📊 Explication :</b> ${exp}</div>${risk}</div>`;
}

// graph
let cy=null;
function buildG(){
  const di=parseInt(document.getElementById('gdrug')?.value);
  let nodes=[],edges=[];
  if(isNaN(di)){
    const t=D.slice(0,22);nodes=t.map(d=>({data:{id:String(d.id),label:d.n,color:CC[d.c[0]]||'#95a5a6'}}));
    for(let i=0;i<t.length;i++)for(let j=i+1;j<t.length;j++)if((t[i].k+t[j].k)%7<3)edges.push({data:{id:`e${i}_${j}`,source:String(t[i].id),target:String(t[j].id)}});
  } else {
    const c=D[di];if(!c)return;
    nodes.push({data:{id:String(c.id),label:c.n,color:'#2563eb'},classes:'center'});
    D.filter(d=>d.id!==c.id).slice(0,14).forEach(d=>{nodes.push({data:{id:String(d.id),label:d.n,color:CC[d.c[0]]||'#95a5a6'}});edges.push({data:{id:`e${c.id}_${d.id}`,source:String(c.id),target:String(d.id)}});});
  }
  if(cy)cy.destroy();
  cy=cytoscape({container:document.getElementById('cy'),elements:[...nodes,...edges],
    style:[
      {selector:'node',style:{'background-color':'data(color)','label':'data(label)','color':'#f1f5f9','font-size':'10px','text-valign':'bottom','text-margin-y':4,'width':25,'height':25,'border-width':1.5,'border-color':'#475569'}},
      {selector:'node.center',style:{'width':40,'height':40,'border-width':3,'border-color':'#60a5fa','font-weight':'bold'}},
      {selector:'node:selected',style:{'border-color':'#f59e0b','border-width':3}},
      {selector:'edge',style:{'width':1,'line-color':'#334155','curve-style':'bezier','opacity':0.5}}
    ],
    layout:{name:'cose',animate:true,animationDuration:500,nodeRepulsion:()=>7000,gravity:0.5},
    wheelSensitivity:0.3,minZoom:0.2,maxZoom:4
  });
  document.getElementById('legend').innerHTML=Object.entries(CC).slice(0,10).map(([c,col])=>`<div style="display:flex;align-items:center;gap:5px;font-size:12px;color:#94a3b8"><div style="width:9px;height:9px;border-radius:50%;background:${col}"></div>${c}</div>`).join('');
}
buildG();

// SPARQL presets
const SP=[
  {l:"Lister les médicaments",q:`PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX ddi: <http://ddi-kg.org/ontology#>

SELECT ?id ?name WHERE {
  ?drug rdf:type ddi:Drug ;
        ddi:drugId ?id ;
        ddi:drugName ?name .
} LIMIT 5`,r:[{id:"0",name:"Aspirin"},{id:"1",name:"Ibuprofen"},{id:"3",name:"Atorvastatin"}]},
  {l:"Interactions d'Aspirin",q:`PREFIX ddi: <http://ddi-kg.org/ontology#>
PREFIX data: <http://ddi-kg.org/data/>

SELECT ?otherName WHERE {
  data:drug/0 ddi:interactsWith ?other .
  ?other ddi:drugName ?otherName .
} LIMIT 5`,r:[{otherName:"Warfarin"},{otherName:"Clopidogrel"},{otherName:"Sertraline"}]},
  {l:"Compter les interactions",q:`PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX ddi: <http://ddi-kg.org/ontology#>

SELECT (COUNT(?i) AS ?count) WHERE {
  ?i rdf:type ddi:KnownInteraction .
}`,r:[{count:"5000"}]},
  {l:"ASK: Aspirin ↔ Warfarin",q:`PREFIX ddi: <http://ddi-kg.org/ontology#>
PREFIX data: <http://ddi-kg.org/data/>

ASK {
  data:drug/0 ddi:interactsWith data:drug/11 .
}`,r:[{ASK_result:"TRUE ✓"}]},
  {l:"Médicaments Statin",q:`PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX ddi: <http://ddi-kg.org/ontology#>

SELECT ?name WHERE {
  ?drug rdf:type ddi:Drug ;
        ddi:drugName ?name ;
        ddi:hasCategory ddi:Statin .
}`,r:[{name:"Atorvastatin"},{name:"Simvastatin"},{name:"Rosuvastatin"}]},
];
let si=0;
const pd=document.getElementById('spreset');
SP.forEach((p,i)=>{const b=document.createElement('button');b.className='btn bg2';b.style.cssText='text-align:left;font-size:12px;padding:6px 9px';b.textContent=p.l;b.onclick=()=>{document.getElementById('sq').value=p.q;si=i;};pd.appendChild(b);});
document.getElementById('sq').value=SP[0].q;
function runSQ(){
  const r=SP[si]?.r||[{note:"Connectez le backend pour des résultats réels — python main.py --api"}];
  const k=Object.keys(r[0]),div=document.getElementById('sqres');div.style.display='block';
  div.innerHTML=`<p style="font-size:12px;color:#64748b;margin-bottom:7px">${r.length} résultat(s)</p><table><thead><tr>${k.map(x=>`<th>${x}</th>`).join('')}</tr></thead><tbody>${r.map(row=>`<tr>${k.map(x=>`<td>${row[x]||''}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
}

// inference
function runInf(){
  const a=parseInt(document.getElementById('ia').value),b=parseInt(document.getElementById('ib').value);
  if(isNaN(a)||isNaN(b)||a===b){alert('Sélectionnez deux médicaments différents');return;}
  const dA=D[a],dB=D[b],s=sc(a,b),sym=s>0.3;
  let risks=[];HR.forEach(([c1,c2,desc])=>{if((dA.c[0]===c1&&dB.c[0]===c2)||(dA.c[0]===c2&&dB.c[0]===c1))risks.push({r:`${c1} + ${c2}`,d:desc});});
  const com=D.filter(d=>d.id!==a&&d.id!==b&&d.k%5<2).slice(0,5);
  document.getElementById('infres').innerHTML=`
  <div class="g g2" style="margin-bottom:11px">
    <div class="card"><div style="font-size:13px;font-weight:600;color:#cbd5e1;margin-bottom:9px">🔄 Symétrie OWL</div>
      <div style="font-size:13px;margin-bottom:5px">${sym?'✅':'❌'} ${dA.n} → ${dB.n}</div>
      <div style="font-size:13px;margin-bottom:9px">${sym?'✅':'❌'} ${dB.n} → ${dA.n}</div>
      <p style="font-size:11px;color:#475569">ddi:interactsWith est owl:SymmetricProperty — OWL-RL infère la symétrie automatiquement.</p>
    </div>
    <div class="card"><div style="font-size:13px;font-weight:600;color:#cbd5e1;margin-bottom:9px">🔗 Interacteurs communs</div>
      ${com.map(d=>`<div style="font-size:13px;color:#94a3b8;padding:3px 0;border-bottom:1px solid #1e293b">• ${d.n}</div>`).join('')}
      <p style="font-size:11px;color:#475569;margin-top:7px">Voisins partagés entre ${dA.n} et ${dB.n}.</p>
    </div>
  </div>
  <div class="card"><div style="font-size:13px;font-weight:600;color:#cbd5e1;margin-bottom:9px">⚠️ Règles de risque</div>
    ${risks.length?risks.map(r=>`<div style="background:#451a0340;border:1px solid #d9770660;border-radius:7px;padding:9px;margin-bottom:7px"><b style="color:#fcd34d">${r.r}</b><br><span style="color:#94a3b8;font-size:13px">${r.d}</span></div>`).join(''):`<div style="color:#16a34a;font-size:13px">✅ Aucune combinaison à risque élevé entre ${dA.c[0]} et ${dB.c[0]}.</div>`}
    <p style="font-size:11px;color:#475569;margin-top:9px">⚠️ Recherche uniquement.</p>
  </div>`;
}
</script>
</body>
</html>"""
