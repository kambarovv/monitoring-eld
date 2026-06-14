import aiohttp
import logging
from typing import Optional
from eld_providers import BaseELDClient

logger = logging.getLogger(__name__)


class TTELDClient(BaseELDClient):

    def __init__(self, api_key: str, base_url: str = "https://api.tteld.com"):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    async def get_latest_driver_status(self, company_key: str) -> list:
        # TODO: implement when TT ELD API docs are available
        logger.warning("TT ELD: get_latest_driver_status not implemented yet")
        return []

    async def get_drivers_list(self, company_key: str) -> dict:
        logger.warning("TT ELD: get_drivers_list not implemented yet")
        return {}

    async def get_vehicle_statuses(self, company_key: str) -> set:
        logger.warning("TT ELD: get_vehicle_statuses not implemented yet")
        return set()

    def get_logbook_url(self, driver_id: str, company_id: str = "", driver_name: str = "") -> str:
        return ""

    def parse_hos_minutes(self, driver_data: dict) -> dict:
        # TODO: map TT ELD fields to our format when API docs are available
        result = {
            "drive": None, "break": None,
            "shift": None, "cycle": None,
            "driver_name": None, "driver_id": None,
            "company_id": None, "status": None,
        }
        return result
