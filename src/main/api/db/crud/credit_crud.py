from sqlalchemy.orm import Session
from src.main.api.db.models.credit_table import Credit

class CreditCrudDb:
    @staticmethod
    def get_credit_by_account_id_and_amount(db: Session, account_id: int, amount: float) -> Credit | None:
        return db.query(Credit).filter_by(account_id=account_id, amount=amount).first()

    @staticmethod
    def get_credit_by_credit_id(db: Session, credit_id: int) -> Credit | None:
        return db.query(Credit).filter_by(id=credit_id).first()