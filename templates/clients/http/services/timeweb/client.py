import json
import logging

from templates.clients.http.http.client import HttpClient
from templates.clients.http.http.models.response import HttpResponse

from config.settings import (ML_SERVICE_TOKEN, TIMEWEB_URL)
from shared.schemas import (FaceResultDTO, SaleResultDTO)


logger = logging.getLogger(__name__)


FACE_RESULT_PATH = ("/internal/v1/backend/results/face")
SALE_RESULT_PATH = ("/internal/v1/backend/results/sale")


class TimewebClient:
    """
    Purpose:
        Provide HTTP communication from Mercury ML egress to Timeweb.
    Ingress:
        : Face or sale ML result
        : Configured HttpClient
    Egress:
        : HTTP response from Timeweb.
    """

    def __init__(self, http_client: HttpClient) -> None:
        self._http = http_client


    async def send_face_result(self, message: FaceResultDTO) -> HttpResponse:
        """
        Purpose:
            Send face ML result to Timeweb.
        Ingress:
            : FaceResultDTO.
        Egress:
            : HTTP response from Timeweb.
        """

        payload = message.model_dump(mode="json",)
        payload_bytes = json.dumps(
            payload,
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode("utf-8")

        logger.info(
            "Sending face result to Timeweb",
            extra={
                "url": (
                    f"{self._http.base_url.rstrip('/')}"
                    f"{FACE_RESULT_PATH}"
                ),
                "payload_size_bytes": len(payload_bytes),
                "payload_size_mib": round(len(payload_bytes) / 1024 / 1024, 2),
                "task_id": message.id,
                "device_id": str(message.device_id),
                "company_id": str(message.company_id),
                "sel_point_id": str(message.sel_point_id),
                "employee_id": message.employee_id,
            },
        )

        response = await self._http.post(
            FACE_RESULT_PATH,
            content=payload_bytes,
            headers={
                "Authorization": (f"Bearer {ML_SERVICE_TOKEN}"),
                "Content-Type": "application/json",
            },
        )

        logger.info(
            "Face result accepted by Timeweb",
            extra={
                "status_code": response.status_code,
                "task_id": message.id,
                "device_id": str(message.device_id),
            },
        )

        return response


    async def send_sale_result(self, message: SaleResultDTO) -> HttpResponse:
        """
        Purpose:
            Send sale ML result to Timeweb
        Ingress:
            : SaleResultDTO
        Egress:
            : HTTP response from Timeweb
        """

        payload = message.model_dump(mode="json")

        payload_bytes = json.dumps(
            payload,
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode("utf-8")

        logger.info(
            "Sending sale result to Timeweb",
            extra={
                "url": (
                    f"{self._http.base_url.rstrip('/')}"
                    f"{SALE_RESULT_PATH}"
                ),
                "payload_size_bytes": len(payload_bytes),
                "payload_size_mib": round(len(payload_bytes) / 1024 / 1024, 2),
                "task_id": message.id,
                "device_id": str(message.device_id),
                "sel_point_id": str(message.sel_point_id),
            },
        )

        response = await self._http.post(
            SALE_RESULT_PATH,
            content=payload_bytes,
            headers={
                "Authorization": (f"Bearer {ML_SERVICE_TOKEN}"),
                "Content-Type": "application/json",
            },
        )

        logger.info(
            "Sale result accepted by Timeweb",
            extra={
                "status_code": response.status_code,
                "task_id": message.id,
                "device_id": str(message.device_id),
            },
        )

        return response


def create_timeweb_client(http_client: HttpClient) -> TimewebClient:
    """
    Purpose:
        Create Timeweb service client from configured HttpClient.
    Ingress:
        : HttpClient
    Egress:
        : TimewebClient
    """

    logger.info(
        "Timeweb ML egress configured",
        extra={
            "base_url": TIMEWEB_URL,
            "face_result_path": FACE_RESULT_PATH,
            "sale_result_path": SALE_RESULT_PATH,
        },
    )

    return TimewebClient(http_client)