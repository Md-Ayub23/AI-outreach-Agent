from backend.app.db.session import SessionLocal
from backend.app.db.person import Person
from backend.app.db.company import Company
from backend.app.db.lead import Lead

db = SessionLocal()

try:
    # Delete all dummy leads (e.g., where email is 'rahul@demo.com')
    leads_to_delete = db.query(Lead).join(Person).filter(Person.email=="rahul@demo.com").all()
    for lead in leads_to_delete:
        db.delete(lead)

    # Optionally delete corresponding people
    people_to_delete = db.query(Person).filter(Person.email=="rahul@demo.com").all()
    for person in people_to_delete:
        db.delete(person)

    # Optionally delete dummy companies
    companies_to_delete = db.query(Company).filter(Company.name=="Demo B2B SaaS").all()
    for company in companies_to_delete:
        db.delete(company)

    db.commit()
    print("✅ Dummy FIATA data deleted")

finally:
    db.close()
