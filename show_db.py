"""
show_db.py — Crée un utilisateur + affiche la base de données DDI
Totalement autonome, pas d'import depuis app/
Lancer : python show_db.py  (depuis le dossier backend)
"""
import asyncio, uuid
from datetime import datetime, timedelta
from pathlib import Path

# ── Packages requis : sqlalchemy[asyncio] aiosqlite passlib bcrypt ────────────
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase, relationship
from sqlalchemy import (
    Boolean, Column, DateTime, Enum, Float, ForeignKey,
    Integer, JSON, String, Text, Index, select, func, delete,
)
import hashlib
def hp(pw): return hashlib.sha256(pw.encode()).hexdigest()  # SHA-256 pour la démo

# ═══════════════════════════════════════════════════════════════════════════════
# MODÈLES ORM (inline pour autonomie)
# ═══════════════════════════════════════════════════════════════════════════════
class Base(DeclarativeBase):
    pass

def _uid(): return str(uuid.uuid4())

class User(Base):
    __tablename__ = "users"
    id           = Column(String(36), primary_key=True, default=_uid)
    username     = Column(String(50), unique=True, nullable=False, index=True)
    password_hash= Column(String(255), nullable=False)
    role         = Column(Enum("admin","researcher","analyst","guest", name="user_role"),
                          nullable=False, default="guest")
    full_name    = Column(String(100))
    email        = Column(String(100))
    is_active    = Column(Boolean, default=True)
    created_at   = Column(DateTime, default=datetime.utcnow)
    sessions     = relationship("Session", back_populates="user", cascade="all, delete-orphan")
    history      = relationship("SearchHistory", back_populates="user", cascade="all, delete-orphan")

class Session(Base):
    __tablename__ = "sessions"
    token      = Column(String(36), primary_key=True, default=_uid)
    user_id    = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)
    user       = relationship("User", back_populates="sessions")

class SearchHistory(Base):
    __tablename__ = "search_history"
    id                     = Column(String(36), primary_key=True, default=_uid)
    user_id                = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"))
    drug_a_id              = Column(Integer)
    drug_a_name            = Column(String(100))
    drug_b_id              = Column(Integer)
    drug_b_name            = Column(String(100))
    interaction_probability= Column(Float)
    predicted_interaction  = Column(Boolean)
    known_interaction      = Column(Boolean)
    explanation            = Column(Text)
    risk_rules             = Column(JSON)
    created_at             = Column(DateTime, default=datetime.utcnow)
    user                   = relationship("User", back_populates="history")

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIG BD
# ═══════════════════════════════════════════════════════════════════════════════
DB_FILE = Path("./data/demo_ddi.db")
DB_FILE.parent.mkdir(exist_ok=True)
engine  = create_async_engine(f"sqlite+aiosqlite:///{DB_FILE}", echo=False)
MkSess  = async_sessionmaker(engine, class_=AsyncSession,
                              expire_on_commit=False, autoflush=False)

# ── couleurs ANSI ─────────────────────────────────────────────────────────────
GR="\033[92m"; BL="\033[94m"; YL="\033[93m"; CY="\033[96m"
RD="\033[91m"; W="\033[97m";  DM="\033[2m";  RS="\033[0m"; BD="\033[1m"

def hr(c="─",n=76,col=DM): print(f"{col}{c*n}{RS}")
def title(t):
    hr("═",76,CY); print(f"{BD}{CY}  {t}{RS}"); hr("═",76,CY)

# ═══════════════════════════════════════════════════════════════════════════════
async def main():
    # 1. Créer les tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with MkSess() as db:

        # ── 2. Seed utilisateurs de base ─────────────────────────────────────
        SEEDS = [
            ("admin",     hp("admin123"),     "admin",      "Administrateur",  "admin@ddi.org"),
            ("medecin",   hp("medecin123"),   "analyst",    "Dr. Martin",       "martin@hopital.fr"),
            ("chercheur", hp("chercheur123"), "researcher", "Alice Dupont",     "dupont@univ.fr"),
        ]
        for uname, phash, role, fn, em in SEEDS:
            ex = (await db.execute(select(User).where(User.username==uname))).scalar_one_or_none()
            if not ex:
                db.add(User(id=_uid(), username=uname, password_hash=phash,
                            role=role, full_name=fn, email=em))
        await db.commit()

        # ── 3. CRÉER LE NOUVEL UTILISATEUR ───────────────────────────────────
        NEW = "nouveau_test"
        ex  = (await db.execute(select(User).where(User.username==NEW))).scalar_one_or_none()
        if not ex:
            new_user = User(
                id=_uid(), username=NEW,
                password_hash=hp("test1234"),
                role="researcher",
                full_name="Testeur Nouveau",
                email="nouveau@test.org",
            )
            db.add(new_user)
            await db.flush()
            new_sess = Session(
                token=_uid(), user_id=new_user.id,
                expires_at=datetime.utcnow() + timedelta(hours=24),
            )
            db.add(new_sess)
            await db.commit()
            print(f"\n{GR}{BD}╔{'═'*52}╗")
            print(f"║  ✅  Utilisateur '{NEW}' créé avec succès !       ║")
            print(f"╚{'═'*52}╝{RS}")
            print(f"   {DM}ID         :{RS} {DM}{new_user.id}{RS}")
            print(f"   {DM}Username   :{RS} {W}{new_user.username}{RS}")
            print(f"   {DM}Rôle       :{RS} {GR}{new_user.role}{RS}")
            print(f"   {DM}Email      :{RS} {new_user.email}")
            print(f"   {DM}Token sess :{RS} {CY}{new_sess.token}{RS}")
            print(f"   {DM}Expire     :{RS} {new_sess.expires_at.strftime('%Y-%m-%d %H:%M')}\n")
        else:
            print(f"\n{YL}  ℹ  '{NEW}' existe déjà dans la DB — skipped{RS}\n")

        # ── 4. Seed quelques prédictions ─────────────────────────────────────
        total = (await db.execute(select(func.count()).select_from(SearchHistory))).scalar_one()
        if total == 0:
            users_map = {}
            for row in (await db.execute(select(User))).scalars():
                users_map[row.username] = row.id

            PREDS = [
                ("admin",     0, "Aspirin",      11,"Warfarin",    0.921,True, True,  "Risque hémorragique majeur.",  [{"rule":"NSAID+Anticoag","severity":"high"}]),
                ("admin",     3, "Atorvastatin", 17,"Amoxicillin", 0.643,True, False, "Risque myopathie (CYP3A4).",   [{"rule":"Statin+Antibio","severity":"medium"}]),
                ("chercheur", 15,"Sertraline",   28,"Alprazolam",  0.312,False,False, "Faible probabilité.",          []),
                (NEW,          5,"Amlodipine",    9,"Metoprolol",  0.874,True, True,  "Bradycardie et bloc AV.",      [{"rule":"CCB+BetaBlock","severity":"high"}]),
                ("medecin",    0,"Aspirin",        2,"Metformin",   0.188,False,False, "Pas d'interaction significative.",[]),
            ]
            for uname,aid,an,bid,bn,prob,pred,known,expl,risks in PREDS:
                uid = users_map.get(uname)
                if uid:
                    db.add(SearchHistory(
                        id=uuid.uuid4().hex[:8], user_id=uid,
                        drug_a_id=aid, drug_a_name=an,
                        drug_b_id=bid, drug_b_name=bn,
                        interaction_probability=prob,
                        predicted_interaction=pred,
                        known_interaction=known,
                        explanation=expl, risk_rules=risks,
                    ))
            await db.commit()

        # ════════════════════════════════════════════════════════════════════
        # AFFICHAGE COMPLET DE LA BASE
        # ════════════════════════════════════════════════════════════════════

        # ── TABLE users ───────────────────────────────────────────────────────
        print(); title("📋  TABLE : users")
        all_users = list((await db.execute(select(User).order_by(User.created_at))).scalars())
        print()
        print(f"  {BD}{YL}{'#':<4} {'ID':10} {'USERNAME':14} {'RÔLE':12} {'NOM COMPLET':20} {'EMAIL':26} {'ACT':3}{RS}")
        hr()
        RCOL={"admin":RD,"researcher":GR,"analyst":BL,"guest":DM}
        for i,u in enumerate(all_users,1):
            rc  = RCOL.get(u.role, W)
            act = f"{GR}✓{RS}" if u.is_active else f"{RD}✗{RS}"
            print(
                f"  {DM}{i:<3}{RS} {DM}{u.id[:8]}{RS}  "
                f"{W}{u.username:<13}{RS} "
                f"{rc}{u.role:<11}{RS} "
                f"{(u.full_name or ''):<20} "
                f"{DM}{(u.email or ''):<26}{RS}"
                f"{act}"
            )
        print()
        print(f"  {BD}Total : {GR}{len(all_users)} utilisateur(s){RS}")

        # ── TABLE sessions ────────────────────────────────────────────────────
        print(); title("🔑  TABLE : sessions")
        sess_rows = list((await db.execute(
            select(Session, User.username).join(User, Session.user_id==User.id)
        )).all())
        print()
        print(f"  {BD}{YL}{'TOKEN (8c)':11} {'USER':14} {'CRÉÉE':18} {'EXPIRE':18} {'STATUT':8}{RS}")
        hr()
        now = datetime.utcnow()
        for s, uname in sess_rows:
            stat = f"{RD}expiré{RS}" if s.expires_at<now else f"{GR}actif {RS}"
            print(
                f"  {CY}{s.token[:8]}…{RS}  "
                f"{W}{uname:<13}{RS} "
                f"{DM}{s.created_at.strftime('%Y-%m-%d %H:%M'):<17}{RS} "
                f"{DM}{s.expires_at.strftime('%Y-%m-%d %H:%M'):<17}{RS} "
                f"{stat}"
            )
        active = (await db.execute(
            select(func.count()).select_from(Session).where(Session.expires_at>now)
        )).scalar_one()
        print()
        print(f"  {BD}Total : {len(sess_rows)} session(s)  |  {GR}{active} active(s){RS}")

        # ── TABLE search_history ──────────────────────────────────────────────
        print(); title("🔬  TABLE : search_history  (prédictions d'interactions)")
        hist = list((await db.execute(
            select(SearchHistory, User.username)
            .join(User, SearchHistory.user_id==User.id)
            .order_by(SearchHistory.created_at.desc())
        )).all())
        print()
        print(f"  {BD}{YL}{'ID':10} {'PAR':13} {'MÉDICAMENT A':16} {'MÉDICAMENT B':16} {'PROB':7} {'RÉSULTAT':18} {'CONNU':5}{RS}")
        hr()
        for h, uname in hist:
            p  = h.interaction_probability
            pc = RD if p>0.8 else (YL if p>0.5 else GR)
            res= f"{RD}INTERACTION{RS}" if h.predicted_interaction else f"{GR}pas d'interaction{RS}"
            kn = f"{YL}✓ connu{RS}" if h.known_interaction else f"{DM}—{RS}"
            print(
                f"  {DM}{h.id[:8]}{RS}  "
                f"{W}{uname:<12}{RS} "
                f"{BL}{(h.drug_a_name or ''):<15}{RS} "
                f"{BL}{(h.drug_b_name or ''):<15}{RS} "
                f"{pc}{p:>5.1%}{RS}  "
                f"{res:<18}  {kn}"
            )
        total_pred = (await db.execute(select(func.count()).select_from(SearchHistory))).scalar_one()
        print()
        print(f"  {BD}Total : {GR}{total_pred} prédiction(s) enregistrée(s){RS}")

        # ── RÉSUMÉ ────────────────────────────────────────────────────────────
        print()
        hr("═",76,CY)
        print(f"{BD}{CY}  📊  RÉSUMÉ DE LA BASE DE DONNÉES{RS}")
        hr("═",76,CY)
        print(f"  {DM}Fichier SQLite   :{RS}  {DB_FILE.resolve()}")
        print(f"  {DM}Utilisateurs     :{RS}  {GR}{BD}{len(all_users)}{RS}")
        print(f"  {DM}Sessions actives :{RS}  {GR}{BD}{active}{RS}")
        print(f"  {DM}Prédictions      :{RS}  {GR}{BD}{total_pred}{RS}")
        hr("═",76,CY)
        print()

    await engine.dispose()

asyncio.run(main())
