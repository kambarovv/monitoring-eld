import logging
from eld_client import FactorELDClient
from eld_leader import LeaderELDClient
from eld_tt import TTELDClient

logger = logging.getLogger(__name__)


def get_eld_client(provider: str, company_key: str = None):
    """Returns the right ELD client based on provider name"""
    provider = (provider or "factor").lower().strip()

    if provider in ("factor", "factor eld", "drivehos"):
        from config import PROVIDER_KEY
        return FactorELDClient(provider_key=PROVIDER_KEY)

    elif provider in ("leader", "leader eld"):
        import os
        api_key = os.getenv("LEADER_API_KEY", "")
        base_url = os.getenv("LEADER_BASE_URL", "https://api.leadereld.com")
        return LeaderELDClient(api_key=api_key, base_url=base_url)

    elif provider in ("tt", "tt eld", "tteld"):
        import os
        api_key = os.getenv("TT_API_KEY", "")
        base_url = os.getenv("TT_BASE_URL", "https://api.tteld.com")
        return TTELDClient(api_key=api_key, base_url=base_url)

    else:
        logger.warning(f"Unknown provider '{provider}', falling back to Factor ELD")
        from config import PROVIDER_KEY
        return FactorELDClient(provider_key=PROVIDER_KEY)
