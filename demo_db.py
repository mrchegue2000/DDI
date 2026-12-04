"""
demo_db.py — Démonstration base de données DDI
----------------------------------------------
Ce script :
  1. Crée les tables dans SQLite (pas besoin de MySQL installé)
  2. Crée un nouvel utilisateur interactif
  3. Affiche le contenu complet de la base (users, sessions, search_history)

Lancer : python demo_db.py
"""
import asyncio
import sys
import os
import uuid
from datetime import datetime, timedelta
from pathlib import Path

# ── Ajoute le dossier backend au path pour trouver les modules ─────────────────
sys.path.insert(0, str(Path(__file__).parent))

# Force SQLite (pas besoin de MySQL pour cette démo)
os.environ.setdefault("MYSQL_HOST", "")          # chaîne vide → SQLite
os.environ.setdefault("DATA_DIR",   "./data")
os.environ.setdefault("BASE_DIR",   ".")
os.environ.setdefault("MODELS_DIR", "./models")
os.environ.setdefault("ONTOLOGY_PATH", "./app/ontology/ddi_ontology.ttl")
os.environ.setdefault("SHACL_PATH",    "./app/ontology/ddi_shacl.ttl")

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy import select, func

# ── Modèles ORM ────────────────────────────────────────────────────────────────
from app.db.models import Base, User, Session as DBSession, SearchHistory
from app.db.crud import (
    hash_password, verify_password,
    create_user, get_user_by_username, list_users,
    create_session, count_active_sessions,
    add_history, get_history, count_total_predictions,
)

# ── SQLite en mémoire pour la démo (ou fichier si tu veux persister) ───────────
DB_PATH = Path("./data/demo_ddi.db")
DB_PATH.parent.mkdir(exist_ok=True)
DATABASE_URL = f"sqlite+aiosqlite:///{DB_PATH}"

engine = create_async_engine(DATABASE_URL, echo=False)
SessionLocal = async_sessionmaker(bind=engine, class_=AsyncSession,
                                  expire_on_commit=False, autoflush=False)

# ── Couleurs terminal ──────────────────────────────────────────────────────────
G  = "\033[92m"   # vert
B  = "\033[94m"   # bleu
Y  = "\033[93m"   # jaune
C  = "\033[96m"   # cyan
R  = "\033[91m"   # rouge
W  = "\033[97m"   # blanc
D  = "\033[2m"    # sombre
RS = "\033[0m"    # reset
BOLD = "\033[1m"


def sep(char="─", n=70, color=D):
    print(f"{color}{char * n}{RS}")


def header(title: str):
    sep("═", 70, C)
    print(f"{BOLD}{C}  {title}{RS}")
    sep("═", 70, C)


def table_header(*cols, widths):
    row = ""
    for col, w in zip(cols, widths):
        row += f"{BOLD}{Y}{col:<{w}}{RS}"
    print(row)
    sep("─", 70, D)


# ══════════════════════════════════════════════════════════════════════════════
async def setup_db():
    """Crée les tables (idempotent)."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print(f"{G}✅  Tables SQLite créées / vérifiées : {DB_PATH}{RS}\n")


async def seed_demo_users(db: AsyncSession):
    """Insère des utilisateurs démo s'ils n'existent pas."""
    defaults = [
        ("admin",     "admin123",     "admin",      "Administrateur",  "admin@ddi.org"),
        ("medecin",   "medecin123",   "analyst",    "Dr. Martin",      "martin@hopital.fr"),
        ("chercheur", "chercheur123", "researcher", "Alice Dupont",    "dupont@univ.fr"),
    ]
    for username, pwd, role, full_name, email in defaults:
        if not await get_user_by_username(db, username):
            await create_user(db, username, pwd, role, full_name, email)
    await db.commit()


async def seed_demo_history(db: AsyncSession):
    """Ajoute quelques prédictions d'exemple."""
    admin = await get_user_by_username(db, "admin")
    chercheur = await get_user_by_username(db, "chercheur")
    if admin:
        await add_history(db, admin.id, {
            "id": uuid.uuid4().hex[:8],
            "drug_a": 0, "drug_a_name": "Aspirin",   "drug_a_categories": ["NSAID"],
            "drug_b": 11,"drug_b_name": "Warfarin",  "drug_b_categories": ["Anticoagulant"],
            "interaction_probability": 0.921,
            "predicted_interaction": True,
            "known_interaction": True,
            "explanation": "Risque hémorragique majeur — NSAID + Anticoagulant.",
            "risk_rules": [{"rule": "NSAID + Anticoagulant", "severity": "high"}],
        })
        await add_history(db, admin.id, {
            "id": uuid.uuid4().hex[:8],
            "drug_a": 3, "drug_a_name": "Atorvastatin","drug_a_categories": ["Statin"],
            "drug_b": 17,"drug_b_name": "Amoxicillin", "drug_b_categories": ["Antibiotic"],
            "interaction_probability": 0.643,
            "predicted_interaction": True,
            "known_interaction": False,
            "explanation": "Risque de myopathie (inhibition CYP3A4).",
            "risk_rules": [{"rule": "Statin + Antibiotic", "severity": "medium"}],
        })
    if chercheur:
        await add_history(db, chercheur.id, {
            "id": uuid.uuid4().hex[:8],
            "drug_a": 15,"drug_a_name": "Sertraline", "drug_a_categories": ["SSRI"],
            "drug_b": 28,"drug_b_name": "Alprazolam", "drug_b_categories": ["Benzodiazepine"],
            "interaction_probability": 0.312,
            "predicted_interaction": False,
            "known_interaction": False,
            "explanation": "Faible probabilité d'interaction structurelle.",
            "risk_rules": [],
        })
    await db.commit()


async def create_new_user(db: AsyncSession):
    """Dialogue interactif pour créer un nouvel utilisateur."""
    header("🆕  CRÉER UN NOUVEL UTILISATEUR")
    print()

    username  = input(f"{W}  Nom d'utilisateur  : {RS}").strip()
    if not username:
        print(f"{R}  ✗ Nom vide — annulé.{RS}")
        return None

    existing = await get_user_by_username(db, username)
    if existing:
        print(f"{R}  ✗ L'utilisateur '{username}' existe déjà.{RS}")
        return None

    password  = input(f"{W}  Mot de passe       : {RS}").strip()
    full_name = input(f"{W}  Nom complet        : {RS}").strip() or username
    email     = input(f"{W}  Email              : {RS}").strip() or f"{username}@ddi.org"

    print(f"\n{W}  Rôle disponibles : {C}admin{W} | {C}researcher{W} | {C}analyst{W} | {C}guest{RS}")
    role = input(f"{W}  Rôle               : {RS}").strip().lower() or "guest"
    if role not in {"admin", "researcher", "analyst", "guest"}:
        print(f"{Y}  ⚠  Rôle inconnu — 'guest' appliqué.{RS}")
        role = "guest"

    user = await create_user(db, username, password, role, full_name, email)

    # Crée aussi une session
    session = await create_session(db, user.id)
    await db.commit()

    print()
    sep("─", 70, G)
    print(f"{G}{BOLD}  ✅  Utilisateur créé avec succès !{RS}")
    sep("─", 70, G)
    print(f"  {D}ID          :{RS} {user.id}")
    print(f"  {D}Username    :{RS} {B}{user.username}{RS}")
    print(f"  {D}Nom complet :{RS} {user.full_name}")
    print(f"  {D}Email       :{RS} {user.email}")
    print(f"  {D}Rôle        :{RS} {Y}{user.role}{RS}")
    print(f"  {D}Token sess. :{RS} {C}{session.token}{RS}")
    print(f"  {D}Expire le   :{RS} {session.expires_at.strftime('%Y-%m-%d %H:%M')}")
    sep("─", 70, G)
    print()
    return user


async def display_database(db: AsyncSession):
    """Affiche tout le contenu de la base de données."""

    # ── TABLE USERS ───────────────────────────────────────────────────────────
    header("📋  TABLE : users")
    users = await list_users(db)
    print()
    table_header("ID (8c)", "USERNAME", "ROLE", "NOM COMPLET", "EMAIL", "ACTIF",
                 widths=[10, 14, 12, 18, 24, 6])

    ROLE_COLOR = {
        "admin": R, "researcher": G, "analyst": B, "guest": D
    }
    for u in users:
        rc = ROLE_COLOR.get(u.role, W)
        uid_short = u.id[:8] if u.id else "?"
        active = f"{G}✓{RS}" if u.is_active else f"{R}✗{RS}"
        print(
            f"  {D}{uid_short}{RS}  "
            f"{W}{u.username:<12}{RS}  "
            f"{rc}{u.role:<10}{RS}  "
            f"{u.full_name or '':<16}  "
            f"{D}{(u.email or ''):<22}{RS}  "
            f"{active}"
        )
    print()
    print(f"  {BOLD}Total : {G}{len(users)} utilisateur(s){RS}")
    print()

    # ── TABLE SESSIONS ─────────────────────────────────────────────────────────
    header("🔑  TABLE : sessions")
    result = await db.execute(
        select(DBSession, User.username)
        .join(User, DBSession.user_id == User.id)
    )
    rows = result.all()
    print()
    table_header("TOKEN (8c)", "USERNAME", "CRÉÉE LE", "EXPIRE LE", "STATUT",
                 widths=[12, 14, 20, 20, 10])
    now = datetime.utcnow()
    for sess, uname in rows:
        expired = sess.expires_at < now
        status = f"{R}expiré{RS}" if expired else f"{G}actif{RS}"
        tok_short = sess.token[:8]
        print(
            f"  {C}{tok_short}…{RS}  "
            f"{W}{uname:<12}{RS}  "
            f"{D}{sess.created_at.strftime('%Y-%m-%d %H:%M'):<18}{RS}  "
            f"{D}{sess.expires_at.strftime('%Y-%m-%d %H:%M'):<18}{RS}  "
            f"{status}"
        )
    active_count = await count_active_sessions(db)
    print()
    print(f"  {BOLD}Total : {len(rows)} session(s) | {G}{active_count} active(s){RS}")
    print()

    # ── TABLE SEARCH_HISTORY ───────────────────────────────────────────────────
    header("🔬  TABLE : search_history")
    result = await db.execute(
        select(SearchHistory, User.username)
        .join(User, SearchHistory.user_id == User.id)
        .order_by(SearchHistory.created_at.desc())
    )
    hist_rows = result.all()
    print()
    table_header("ID (8c)", "PAR", "MÉDICAMENT A", "MÉDICAMENT B", "PROB.", "RÉSULTAT",
                 widths=[10, 12, 16, 16, 7, 10])

    for h, uname in hist_rows:
        prob = h.interaction_probability
        if prob > 0.8:
            prob_str = f"{R}{prob:.0%}{RS}"
            result_str = f"{R}INTERACTION{RS}"
        elif prob > 0.5:
            prob_str = f"{Y}{prob:.0%}{RS}"
            result_str = f"{Y}probable{RS}"
        else:
            prob_str = f"{G}{prob:.0%}{RS}"
            result_str = f"{G}faible{RS}"
        hid_short = h.id[:8]
        print(
            f"  {D}{hid_short}{RS}  "
            f"{W}{uname:<10}{RS}  "
            f"{B}{(h.drug_a_name or ''):<14}{RS}  "
            f"{B}{(h.drug_b_name or ''):<14}{RS}  "
            f"{prob_str:<7}  "
            f"{result_str}"
        )

    total_pred = await count_total_predictions(db)
    print()
    print(f"  {BOLD}Total : {G}{total_pred} prédiction(s) enregistrée(s){RS}")
    print()

    # ── RÉSUMÉ ─────────────────────────────────────────────────────────────────
    sep("═", 70, C)
    print(f"{BOLD}{C}  📊  RÉSUMÉ DE LA BASE DE DONNÉES{RS}")
    sep("═", 70, C)
    print(f"  {D}Fichier SQLite  :{RS}  {DB_PATH.resolve()}")
    print(f"  {D}Utilisateurs    :{RS}  {G}{len(users)}{RS}")
    print(f"  {D}Sessions actives:{RS}  {G}{active_count}{RS}")
    print(f"  {D}Prédictions     :{RS}  {G}{total_pred}{RS}")
    sep("═", 70, C)
    print()


# ══════════════════════════════════════════════════════════════════════════════
async def main():
    sep("═", 70, C)
    print(f"{BOLD}{C}   DDI PREDICTION — DÉMONSTRATION BASE DE DONNÉES{RS}")
    print(f"{D}   SQLite : {DB_PATH.resolve()}{RS}")
    sep("═", 70, C)
    print()

    # 1. Créer les tables
    await setup_db()

    async with SessionLocal() as db:
        # 2. Seed utilisateurs de base
        await seed_demo_users(db)
        await seed_demo_history(db)

        # 3. Créer un nouvel utilisateur (interactif)
        await create_new_user(db)

        # 4. Afficher toute la base
        await display_database(db)

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
