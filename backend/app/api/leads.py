# from fastapi import APIRouter, Depends
# from sqlalchemy.orm import Session

# from backend.app.db.session import SessionLocal
# from backend.app.db.models import Company, Person, Lead
# from backend.app.core.states import LeadState

# router = APIRouter(prefix="/leads", tags=["Leads"])


# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()


# @router.post("/create_dummy")
# def create_dummy_lead(db: Session = Depends(get_db)):
#     company = Company(
#         name="Demo B2B SaaS",
#         website="https://demo.com",
#         industry="B2B SaaS",
#         employee_size=50
#     )
#     db.add(company)
#     db.commit()
#     db.refresh(company)

#     person = Person(
#         company_id=company.id,
#         name="Rahul Sharma",
#         role="Head of Sales",
#         email="rahul@demo.com",
#         role_priority=2
#     )
#     db.add(person)
#     db.commit()
#     db.refresh(person)

#     lead = Lead(
#         company_id=company.id,
#         person_id=person.id,
#         state=LeadState.SCRAPED.value
#     )
#     db.add(lead)
#     db.commit()

#     return {
#         "message": "Dummy lead created",
#         "lead_state": lead.state
#     }
