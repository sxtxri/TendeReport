from enum import StrEnum

TenderId = int
DivisionId = int
DivisionName = str
SearchQueryId = int
TagQueryId = int


class IntegrationStatus(StrEnum):
    STARTED = "started"
    ALREADY_STARTED = "already_started"
