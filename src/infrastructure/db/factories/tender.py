__all__ = ["TenderFactory"]

from infrastructure.db.models import TenderDivisionModel, TenderModel
from infrastructure.db.factories.base import BaseFactory
from queries.entities import Tender, TenderDivisionMatch


class TenderFactory(BaseFactory):
    @classmethod
    def orm_to_domain(cls, orm_model: TenderModel) -> Tender:
        return Tender(
            id=orm_model.id,
            title=orm_model.title,
            company=orm_model.company,
            city=orm_model.city,
            description=orm_model.description,
            estimated_price=orm_model.estimated_price,
            divisions=[
                TenderDivisionMatch(
                    division_id=tender_division.division_id,
                    division_name=tender_division.division.division_name,
                    scoring=tender_division.scoring,
                )
                for tender_division in orm_model.divisions
            ],
            published_at=orm_model.published_at,
            application_deadline=orm_model.application_deadline,
            contract_deadline=orm_model.contract_deadline,
            summary_deadline=orm_model.summary_deadline,
            platform_url=orm_model.platform_url,
            created_at=orm_model.created_at,
            updated_at=orm_model.updated_at,
        )

    @classmethod
    def domain_to_orm(cls, domain_model: Tender) -> TenderModel:
        # id/created_at/updated_at генерируются БД (autoincrement/server_default),
        # поэтому не передаём их, пока тендер ещё не сохранён (значения None)
        generated_fields = {
            field: value
            for field, value in (
                ("id", domain_model.id),
                ("created_at", domain_model.created_at),
                ("updated_at", domain_model.updated_at),
            )
            if value is not None
        }

        return TenderModel(
            title=domain_model.title,
            company=domain_model.company,
            city=domain_model.city,
            description=domain_model.description,
            estimated_price=domain_model.estimated_price,
            divisions=[
                TenderDivisionModel(division_id=match.division_id, scoring=match.scoring)
                for match in domain_model.divisions
            ],
            published_at=domain_model.published_at,
            application_deadline=domain_model.application_deadline,
            contract_deadline=domain_model.contract_deadline,
            summary_deadline=domain_model.summary_deadline,
            platform_url=domain_model.platform_url,
            **generated_fields,
        )
