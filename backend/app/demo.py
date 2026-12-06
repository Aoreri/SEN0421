"""Demo modu (PLN-38): demo hesapları, demo verisi ve gece sıfırlaması.

DEMO_MODE=1 değilse hiçbir şey eklenmez; kurulum boş gelir ve ilk Admin hesabı
ADMIN_USERNAME/ADMIN_PASSWORD ile açılır. Demo verisi önceden migration'lardaydı (0001, 0002,
0004); demo dışı kurulumlar boş gelsin diye buraya taşındı.
"""
import os
import sys

import bcrypt
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from .db import SessionLocal, engine
from .models import (
    Defect,
    DefectHistory,
    Project,
    Requirement,
    TestCase,
    User,
    project_members,
)

DEMO_PASSWORD = "demo1234"
# bcrypt("demo1234"); eski 0002 migration'ındaki değerle aynı, mevcut demo tokenları bozulmaz.
DEMO_HASH = "$2b$12$SprgTF7gPXa1GnXin3t49.S5LO2udixOI8mEKMn/mBKaPlRbh1VnK"
DEMO_USERS = [("admin", "Admin"), ("testlead", "Test Lead"), ("tester", "Tester"),
              ("developer", "Developer")]
DEMO_CASES = [
    ("TC-001", "Test planı oluşturulur ve onaya gönderilir", "R1", "Passed"),
    ("TC-002", "Onaylı test planının yeni sürümü açılır", "R1", "Passed"),
    ("TC-003", "Test özet raporu PDF olarak üretilir", "R3", "Failed"),
    ("TC-004", "Defect durum geçişi kuralları", "R4", "Passed"),
    ("TC-005", "JUnit sonuç içe aktarımı", "R6", "Not Run"),
    ("TC-006", "Sürüm çıkış kriterleri değerlendirilir", "R7", "Blocked"),
]
# Başlıklar bağlı oldukları R1–R8 gereksinimini anlatır; ID, bağlantı ve durumlar testlerin dayanağıdır.
# main.require_verification_passed, defect #3 / TC-005 için belgelenmiş bir istisna içerir.
DEMO_DEFECTS = [
    (1, "Test özet raporu PDF'inde Türkçe karakterler bozuk", "High", "Open", "TC-003"),
    (2, "Dashboard grafiği yavaş yükleniyor", "Medium", "In Progress", None),
    (3, "JUnit içe aktarımında eşleşmeyen testler listelenmiyor", "Low", "Resolved", "TC-005"),
]


def demo_mode() -> bool:
    return os.getenv("DEMO_MODE") == "1"


# R1–R8: SDS-06 araştırma raporu §2'deki özgün gereksinim metinleri (22.10.2026).
COURSE_REQUIREMENTS = {
    "R1": ("Test planı oluşturma, sürümleme ve onay",
           "Create, version and approve test plans containing scope, items, approach, schedule, responsibilities and risks."),
    "R2": ("Test vakası / suite yazımı ve koşumda yürütme",
           "Author test cases and suites with steps, expected results, priority and requirement links; execute them in test runs and record results."),
    "R3": ("IEEE 829 test planı ve test özet raporu üretimi",
           "Generate a test plan and a test summary report as PDF/HTML following the IEEE 829 outline."),
    "R4": ("Defect yaşam döngüsü (Open → In Progress → Resolved → Closed, Reopen)",
           "Manage defects through Open, In Progress, Resolved, Closed (plus Reopen) with enforced transitions, roles and an audit trail."),
    "R5": ("Test kapsamı ve başarı metrikleri (sürüm / sprint bazında)",
           "Display test coverage and success metrics (pass rate, requirement coverage, defect trends, code coverage) per release and per sprint."),
    "R6": ("CI'dan otomatik test sonucu içe aktarma",
           "Import automated test results from CI pipelines and link them to test cases."),
    "R7": ("Sürüm yönetimi ve çıkış kriterleri",
           "Manage releases: define a release, check exit criteria (open critical defects, pass rate threshold) and record the release decision."),
    "R8": ("Rol tabanlı erişim ve değişiklik geçmişi",
           "Role-based access control and full history of changes to plans, cases, runs and defects."),
}


def seed_demo(db: Session) -> None:
    project = Project(name="SDS-06", description="")
    db.add(project)
    db.flush()
    requirements = {key: Requirement(id=key, project_id=project.id, title=title, description=text)
                    for key, (title, text) in COURSE_REQUIREMENTS.items()}
    db.add_all(requirements.values())
    db.add_all(TestCase(id=key, title=title, requirement=req, status=status,
                        requirements=[requirements[req]]) for key, title, req, status in DEMO_CASES)
    users = [User(username=name, role=role, password_hash=DEMO_HASH) for name, role in DEMO_USERS]
    db.add_all(users)
    db.flush()
    for defect_id, title, severity, status, case in DEMO_DEFECTS:
        db.add(Defect(id=defect_id, title=title, severity=severity, status=status, test_case=case))
        db.flush()
        db.add(DefectHistory(defect_id=defect_id, from_status=None, to_status=status))
    db.execute(project_members.insert(), [{"project_id": project.id, "user_id": u.id}
                                           for u in users if u.role in ("Tester", "Developer")])
    if db.get_bind().dialect.name == "postgresql":
        # Elle verilen defect id'lerinden sonra sequence'i ilerlet.
        db.execute(text("SELECT setval('defects_id_seq', (SELECT MAX(id) FROM defects))"))


def bootstrap() -> None:
    """Migration'lardan sonra çağrılır: demo verisini veya ilk Admin hesabını ekler."""
    with SessionLocal() as db:
        if db.scalar(select(func.count()).select_from(User)):
            return
        if demo_mode():
            seed_demo(db)
        elif os.getenv("ADMIN_USERNAME") and os.getenv("ADMIN_PASSWORD"):
            password = os.environ["ADMIN_PASSWORD"].encode()
            if len(password) < 8 or len(password) > 72:
                raise SystemExit("ADMIN_PASSWORD 8-72 bayt olmalıdır")
            db.add(User(username=os.environ["ADMIN_USERNAME"], role="Admin",
                        password_hash=bcrypt.hashpw(password, bcrypt.gensalt()).decode()))
        db.commit()


def reset() -> None:
    """Demo veritabanını silip yeniden kurar. Yalnızca DEMO_MODE=1 iken çalışır."""
    if not demo_mode():
        raise SystemExit("Sıfırlama yalnızca DEMO_MODE=1 iken çalışır")
    from alembic import command
    from alembic.config import Config

    config = Config("alembic.ini")
    command.downgrade(config, "base")
    command.upgrade(config, "head")  # env.py, head'e ulaşınca bootstrap() çağırır
    engine.dispose()


if __name__ == "__main__":
    if sys.argv[1:] != ["reset"]:
        raise SystemExit("Kullanım: python -m app.demo reset")
    reset()
