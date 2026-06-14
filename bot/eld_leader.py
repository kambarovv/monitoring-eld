import aiohttp
import logging
from typing import Optional
from urllib.parse import quote
from eld_providers import BaseELDClient

logger = logging.getLogger(__name__)


class LeaderELDClient(BaseELDClient):

    def __init__(self, api_key: str, base_url: str = "https://api.leadereld.com"):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")

    def _headers(self, company_key: str) -> dict:
        return {
            "X-API-Provider-Key": self.api_key,
            "X-API-Company-Key": company_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    async def get_latest_driver_status(self, company_key: str) -> list:
        url = f"{self.base_url}/v2/latest-driver-status"
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    url,
                    headers=self._headers(company_key),
                    params={"limit": 1000},
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        return data.get("data", []) if isinstance(data, dict) else data
                    else:
                        text = await resp.text()
                        logger.error(f"Leader ELD latest-driver-status error {resp.status}: {text[:300]}")
                        return []
        except Exception as e:
            logger.error(f"Leader ELD latest-driver-status exception: {e}")
            return []

    async def get_drivers_list(self, company_key: str) -> dict:
        url = f"{self.base_url}/v2/drivers"
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    url,
                    headers=self._headers(company_key),
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        return {d["driver_id"]: d for d in (data.get("data") or [])}
                    else:
                        text = await resp.text()
                        logger.error(f"Leader ELD drivers list error {resp.status}: {text[:300]}")
                        return {}
        except Exception as e:
            logger.error(f"Leader ELD get_drivers_list exception: {e}")
            return {}

    async def get_vehicle_statuses(self, company_key: str) -> set:
        url = f"{self.base_url}/v2/latest-vehicle-status"
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    url,
                    headers=self._headers(company_key),
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        return {r["driver_id"] for r in (data.get("data") or []) if r.get("driver_id")}
                    else:
                        text = await resp.text()
                        logger.error(f"Leader ELD vehicle statuses error {resp.status}: {text[:300]}")
                        return set()
        except Exception as e:
            logger.error(f"Leader ELD get_vehicle_statuses exception: {e}")
            return set()

    def get_logbook_url(self, driver_id: str, company_id: str = "", driver_name: str = "") -> str:
        name_encoded = quote(driver_name)
        return (
            f"https://app.leadereld.com/{company_id}/driver/hos/graphs"
            f"?driverId={driver_id}&driverName={name_encoded}"
        )

    def parse_hos_minutes(self, driver_data: dict) -> dict:
        result = {
            "drive": None, "break": None,
            "shift": None, "cycle": None,
            "driver_name": None, "driver_id": None,
            "company_id": None, "company_name": None,
            "status": None,
        }

        if not driver_data:
            return result

        result["driver_id"] = str(driver_data.get("driver_id") or driver_data.get("id") or "")
        result["driver_name"] = (
            driver_data.get("driver_name") or
            driver_data.get("username") or
            driver_data.get("name") or "Unknown"
        )
        result["username"] = driver_data.get("username") or ""
        result["company_id"] = str(driver_data.get("company_id") or "")
        result["company_name"] = str(driver_data.get("company_id") or "")
        result["status"] = driver_data.get("current_status") or ""

        def seconds_to_minutes(val) -> Optional[int]:
            if val is None:
                return None
            try:
                return int(float(val)) // 60
            except:
                return None

        result["drive"]  = seconds_to_minutes(driver_data.get("drive"))
        result["break"]  = seconds_to_minutes(driver_data.get("break"))
        result["shift"]  = seconds_to_minutes(driver_data.get("shift"))
        result["cycle"]  = seconds_to_minutes(driver_data.get("cycle"))

        return result