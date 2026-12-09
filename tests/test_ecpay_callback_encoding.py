from fastapi.testclient import TestClient

from app.main import app
from app.services.ecpay_checkmac import generate_check_mac_value


def _signed_params() -> dict[str, str]:
    params = {
        "MerchantID": "3002607",
        "MerchantTradeNo": "DMTESTENCODING",
        "StoreID": "",
        "RtnCode": "1",
        "RtnMsg": "交易成功",
        "TradeNo": "2612091621388681",
        "TradeAmt": "499",
        "PaymentDate": "2026/12/09 16:22:18",
        "PaymentType": "Credit_CreditCard",
        "CustomField3": "alex@example.com",
    }
    params["CheckMacValue"] = generate_check_mac_value(params)
    return params


def test_callback_accepts_raw_utf8_body() -> None:
    """綠界實際送來的中文是未經網址編碼的 UTF-8 位元組，驗證碼仍要比對成功。"""
    body = "&".join(f"{key}={value}" for key, value in _signed_params().items()).encode("utf-8")
    response = TestClient(app).post(
        "/api/integrations/webhooks/ecpay/return",
        content=body,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert response.status_code == 200
    assert response.text == "1|OK"


def test_callback_accepts_percent_encoded_body() -> None:
    response = TestClient(app).post(
        "/api/integrations/webhooks/ecpay/return",
        data=_signed_params(),
    )
    assert response.status_code == 200
    assert response.text == "1|OK"


def test_callback_rejects_bad_check_mac_value() -> None:
    params = _signed_params()
    params["CheckMacValue"] = "BAD"
    response = TestClient(app).post("/api/integrations/webhooks/ecpay/return", data=params)
    assert response.status_code == 400
