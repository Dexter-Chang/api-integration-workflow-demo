import logging
from urllib.parse import parse_qsl

from fastapi import APIRouter, Query, Request
from fastapi.responses import PlainTextResponse

from app.models import CreateOrderResponse, EventRecord, OrderRequest, RecentEventsResponse
from app.services.ecpay_checkmac import generate_check_mac_value, verify_check_mac_value
from app.services.processor import create_integration_event, get_event_status, handle_ecpay_return, list_recent_events

router = APIRouter(prefix="/api/integrations", tags=["integrations"])
logger = logging.getLogger("uvicorn.error")

_MASKED_FIELDS = {"CustomField3"}


@router.post("/orders", response_model=CreateOrderResponse)
def create_order_integration(order: OrderRequest) -> CreateOrderResponse:
    return create_integration_event(order)


@router.post("/webhooks/ecpay/return", response_class=PlainTextResponse)
async def ecpay_return_callback(request: Request) -> PlainTextResponse:
    # 綠界送來的中文（例如 RtnMsg「交易成功」）可能是未經網址編碼的 UTF-8 位元組；
    # 框架的表單解析會用 Latin-1 解讀而變成亂碼、導致驗證碼不符，所以自己用 UTF-8 解析。
    body = await request.body()
    form_data = dict(parse_qsl(body.decode("utf-8", errors="replace"), keep_blank_values=True))
    if not verify_check_mac_value(form_data):
        safe_fields = {
            key: ("***" if key in _MASKED_FIELDS else value)
            for key, value in sorted(form_data.items())
            if key != "CheckMacValue"
        }
        logger.warning(
            "ECPay callback CheckMacValue mismatch: provided=%s expected=%s content_type=%s fields=%r",
            form_data.get("CheckMacValue", ""),
            generate_check_mac_value(form_data),
            request.headers.get("content-type", ""),
            safe_fields,
        )
        return PlainTextResponse("0|CheckMacValue Error", status_code=400)

    handle_ecpay_return(form_data)
    return PlainTextResponse("1|OK")


@router.get("/events/{event_id}", response_model=EventRecord)
def get_integration_event(event_id: str) -> EventRecord:
    return get_event_status(event_id)


@router.get("/events", response_model=RecentEventsResponse)
def get_recent_integration_events(limit: int = Query(default=5, ge=1, le=20)) -> RecentEventsResponse:
    return RecentEventsResponse(events=list_recent_events(limit))
