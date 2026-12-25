# AGENTS.md

給維護這個專案的人與 AI 編碼工具看的說明。對外介紹寫在 `README.md`。

這是公開 repo，本檔也看得到：不要寫金鑰、token、個人資料或本機路徑。

## 專案概要

FastAPI 後端 demo：收訂單、開啟綠界測試環境結帳、驗證付款回呼、把狀態存進 SQLite，付款確認後可選擇發 Slack 通知。

## 檔案

| 檔案 | 用途 |
| --- | --- |
| `app/main.py` | 應用程式入口、首頁 HTML、`/health` |
| `app/core/config.py` | 所有環境變數與預設值 |
| `app/routers/integrations.py` | 建立訂單、綠界回呼、事件查詢 |
| `app/routers/payments_ecpay.py` | 結帳轉址頁與付款結果頁 |
| `app/services/ecpay_checkmac.py` | CheckMacValue 產生與驗證 |
| `app/services/processor.py` | 事件狀態流程 |
| `app/services/store.py` | SQLite 存取 |
| `app/services/slack_service.py` | Slack 通知 |
| `app/routers/payments.py`、`app/services/stripe_gateway.py` | Stripe 版本，目前沒有掛進 `app/main.py` |

## 指令

套件裝在虛擬環境。

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload      # http://127.0.0.1:8000
python -m pytest -q                # 測試
```

環境變數名稱見 `.env.example`；程式直接讀環境變數，不會自動載入 `.env`。

## 修改時注意

- 程式裡的特店編號 3002607 與對應的 HashKey、HashIV 是綠界官方公開的**測試環境**金鑰，掃描工具會標出來，不是外洩。正式金鑰只能放在部署平台的環境變數。
- 綠界回呼要讀原始內容、用 UTF-8 解析，不要改回 `request.form()`：框架會用 Latin-1 解讀中文，造成驗證碼不符。對應測試是 `tests/test_ecpay_callback_encoding.py`。
- 回呼先驗證 CheckMacValue 才能更新狀態；成功要回傳 `1|OK`。
- 記錄回呼內容時，敏感欄位要遮蔽（見 `_MASKED_FIELDS`）。
- `PUBLIC_BASE_URL` 要是外部連得到的網址，綠界才送得到回呼。
- SQLite 檔放在 `DATA_DIR`，`data/*.db` 不進 git。
- `README.md` 與 `README.en.md` 內容要一起改。
- 推到 `main` 可能觸發線上 demo 重新部署；部署設定在 Railway 後台，不在 repo 裡。
