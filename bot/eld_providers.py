from abc import ABC, abstractmethod


class BaseELDClient(ABC):

    @abstractmethod
    async def get_latest_driver_status(self, company_key: str) -> list:
        pass

    @abstractmethod
    async def get_drivers_list(self, company_key: str) -> dict:
        pass

    @abstractmethod
    async def get_vehicle_statuses(self, company_key: str) -> set:
        pass

    def get_logbook_url(self, driver_id: str, company_id: str = "", driver_name: str = "") -> str:
        return ""

    def parse_hos_minutes(self, driver_data: dict) -> dict:
        return {}
