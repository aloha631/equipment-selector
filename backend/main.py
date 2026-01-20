from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai
import json
import os
import re
from typing import Optional, List, Dict, Any
from pathlib import Path
from dotenv import load_dotenv

# 載入 .env 檔案
load_dotenv()

app = FastAPI(
    title="設備選型查詢 API",
    description="台灣元成機械 - 三大機型自然語言查詢系統",
    version="2.0.0",
)

# CORS 設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 載入設備資料
DATA_PATH = Path(__file__).parent / "data" / "equipment_specs.json"
with open(DATA_PATH, "r", encoding="utf-8") as f:
    EQUIPMENT_DATA = json.load(f)

# 設定 Gemini API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)


class QueryRequest(BaseModel):
    query: str
    equipment_type: Optional[str] = None
    language: Optional[str] = "zh"  # "zh" or "en"


class QueryResponse(BaseModel):
    success: bool
    query: str
    response: str
    recommendations: Optional[List[dict]] = None
    equipment_type: Optional[str] = None


# ============================================================
# 第一步：LLM 只負責提取參數（不做數值判斷）
# ============================================================


def get_parameter_extraction_prompt():
    """讓 LLM 只提取參數，不做任何數值篩選"""
    return """你是一個參數提取助手。你的任務是從用戶的問題中提取結構化參數。

## 設備類型
- SMG：超級混合造粒機（用於混合、造粒）
- FBD：流動床乾燥機（用於乾燥）
- SC：包衣機（用於包衣、膜衣）

## 你必須輸出 JSON 格式，包含以下欄位：

```json
{
  "query_type": "selection" | "info" | "list",
  "equipment_type": "SMG" | "FBD" | "SC" | null,
  "max_weight": 數字或null,
  "min_weight": 數字或null,
  "max_volume": 數字或null,
  "min_volume": 數字或null,
  "specific_model": "型號名稱" 或 null,
  "needs_interchangeable_pan": true | false
}
```

## 欄位說明：
- query_type:
  - "selection": 用戶想選擇適合的機型
  - "info": 用戶想查詢特定型號的資訊
  - "list": 用戶想列出所有型號
- equipment_type: 設備類型，根據用途判斷
- max_weight: 用戶需要處理的「最大」產量（公斤）
- min_weight: 用戶需要處理的「最小」產量（公斤）
- specific_model: 如果用戶提到特定型號（如 SMG-100、SC-150）
- needs_interchangeable_pan: 如果用戶提到需要處理多種產量範圍，或提到「可換膜衣鍋」

## 重要規則：
1. 只提取參數，不要做任何推薦或判斷
2. 如果用戶說「300公斤，也能支援200、100公斤」，則 max_weight=300, min_weight=100, needs_interchangeable_pan=true
3. 如果用戶只提到一個數字，判斷是最大還是最小產量
4. 只輸出 JSON，不要有其他文字

## 範例：

用戶：「我需要一台可處理 300 kg，也能支援 200 kg、100 kg 的 SC」
輸出：
```json
{
  "query_type": "selection",
  "equipment_type": "SC",
  "max_weight": 300,
  "min_weight": 100,
  "max_volume": null,
  "min_volume": null,
  "specific_model": null,
  "needs_interchangeable_pan": true
}
```

用戶：「SMG-100 可以處理多少公斤？」
輸出：
```json
{
  "query_type": "info",
  "equipment_type": "SMG",
  "max_weight": null,
  "min_weight": null,
  "max_volume": null,
  "min_volume": null,
  "specific_model": "SMG-100",
  "needs_interchangeable_pan": false
}
```

用戶：「我要做 50 公斤的錠劑包衣」
輸出：
```json
{
  "query_type": "selection",
  "equipment_type": "SC",
  "max_weight": 50,
  "min_weight": null,
  "max_volume": null,
  "min_volume": null,
  "specific_model": null,
  "needs_interchangeable_pan": false
}
```
"""


def extract_parameters(user_query: str) -> dict:
    """使用 LLM 從用戶問題中提取參數"""
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=500, detail="Gemini API Key 未設定")

    model = genai.GenerativeModel("gemini-2.0-flash")
    prompt = f"{get_parameter_extraction_prompt()}\n\n用戶問題：{user_query}\n\n請輸出 JSON："

    response = model.generate_content(prompt)
    response_text = response.text.strip()

    # 清理 JSON（移除 markdown 標記）
    if "```json" in response_text:
        response_text = response_text.split("```json")[1].split("```")[0].strip()
    elif "```" in response_text:
        response_text = response_text.split("```")[1].split("```")[0].strip()

    try:
        params = json.loads(response_text)
        return params
    except json.JSONDecodeError:
        # 如果解析失敗，返回預設值
        return {
            "query_type": "selection",
            "equipment_type": None,
            "max_weight": None,
            "min_weight": None,
            "max_volume": None,
            "min_volume": None,
            "specific_model": None,
            "needs_interchangeable_pan": False,
        }


# ============================================================
# 第二步：程式邏輯精確篩選（100% 準確）
# ============================================================


def find_exact_model_for_weight(equipment_type: str, target_weight: float) -> dict:
    """
    找到「剛好」能處理指定重量的最小型號
    邏輯：max_weight >= target_weight 的最小型號
    """
    if equipment_type not in EQUIPMENT_DATA["equipment_types"]:
        return None

    models = EQUIPMENT_DATA["equipment_types"][equipment_type]["models"]

    # 找出所有 max_weight >= target_weight 的型號
    candidates = [m for m in models if m["max_weight"] >= target_weight]

    if not candidates:
        # 如果沒有符合的，返回最大的型號
        return models[-1] if models else None

    # 返回 max_weight 最小的那個（剛好超過）
    return min(candidates, key=lambda m: m["max_weight"])


def find_sc_interchangeable_combination_v2(
    max_weight: float, min_weight: float
) -> dict:
    """
    SC 可換膜衣鍋的精確演算法（修正版）

    邏輯：
    1. 找到「剛好」能處理 max_weight 的最小型號（作為主機）
    2. 從主機型號往下找，找到能涵蓋 min_weight 的膜衣鍋
    3. 最多 3 個尺寸
    """
    sc_models = EQUIPMENT_DATA["equipment_types"]["SC"]["models"]

    # 步驟 1：找到能處理 max_weight 的最小型號（主機）
    main_machine = None
    main_machine_index = -1

    for i, model in enumerate(sc_models):
        if model["max_weight"] >= max_weight:
            main_machine = model
            main_machine_index = i
            break

    if main_machine is None:
        # 沒有型號能處理這麼大的產量
        return {
            "success": False,
            "message": f"沒有 SC 型號能處理 {max_weight} 公斤的產量。最大型號 SC-200 最大工作重量為 759 公斤。",
            "main_machine": None,
            "combination": [],
        }

    # 步驟 2：從主機往下找，找到能涵蓋 min_weight 的組合
    combination = [main_machine]

    # 往下找最多 2 個尺寸（總共最多 3 個）
    for i in range(main_machine_index - 1, max(main_machine_index - 3, -1), -1):
        if i < 0:
            break
        smaller_model = sc_models[i]
        combination.insert(0, smaller_model)

        # 檢查是否已經涵蓋 min_weight
        if smaller_model["min_weight"] <= min_weight:
            break

    # 檢查組合是否能涵蓋 min_weight
    combo_min = min(m["min_weight"] for m in combination)
    combo_max = max(m["max_weight"] for m in combination)

    if combo_min > min_weight:
        return {
            "success": False,
            "message": f"無法用 3 個連續尺寸涵蓋 {min_weight}-{max_weight} 公斤的範圍。建議的組合最小只能到 {combo_min} 公斤。",
            "main_machine": main_machine,
            "combination": combination,
            "actual_coverage": {"min": combo_min, "max": combo_max},
        }

    return {
        "success": True,
        "main_machine": main_machine,
        "combination": combination,
        "actual_coverage": {"min": combo_min, "max": combo_max},
        "query_range": {"min": min_weight, "max": max_weight},
    }


def find_single_model_for_weight(equipment_type: str, weight: float) -> dict:
    """
    找到能處理指定重量的單一型號（剛好超過）
    """
    if equipment_type not in EQUIPMENT_DATA["equipment_types"]:
        return None

    models = EQUIPMENT_DATA["equipment_types"][equipment_type]["models"]

    # 找出 min_weight <= weight <= max_weight 的型號
    exact_match = [m for m in models if m["min_weight"] <= weight <= m["max_weight"]]
    if exact_match:
        # 返回最小的那個
        return min(exact_match, key=lambda m: m["max_weight"])

    # 如果沒有精確匹配，找 max_weight >= weight 的最小型號
    candidates = [m for m in models if m["max_weight"] >= weight]
    if candidates:
        return min(candidates, key=lambda m: m["max_weight"])

    return None


def get_model_info(equipment_type: str, model_name: str) -> dict:
    """取得特定型號的資訊"""
    if equipment_type not in EQUIPMENT_DATA["equipment_types"]:
        return None

    models = EQUIPMENT_DATA["equipment_types"][equipment_type]["models"]

    # 標準化型號名稱
    model_name_upper = model_name.upper()
    if not model_name_upper.startswith(equipment_type):
        model_name_upper = f"{equipment_type}-{model_name_upper.replace(equipment_type + '-', '').replace(equipment_type, '')}"

    for model in models:
        if model["model"].upper() == model_name_upper:
            return model

    # 嘗試只匹配數字部分
    number_match = re.search(r"\d+", model_name)
    if number_match:
        target_number = number_match.group()
        for model in models:
            if target_number in model["model"]:
                return model

    return None


# ============================================================
# 第三步：格式化輸出
# ============================================================


def format_response(params: dict, result: dict, language: str = "zh") -> str:
    """將查詢結果格式化為自然語言回覆"""
    if not GEMINI_API_KEY:
        return json.dumps(result, ensure_ascii=False, indent=2)

    model = genai.GenerativeModel("gemini-2.0-flash")

    if language == "en":
        format_prompt = f"""You are an equipment selection assistant for Yenchen Machinery Co. Ltd. Please respond to the customer based on the following query results in English.

## Customer Query Parameters
{json.dumps(params, ensure_ascii=False, indent=2)}

## System Query Results
{json.dumps(result, ensure_ascii=False, indent=2)}

## Response Requirements
1. Use English
2. Clearly explain the recommended model and reasons
3. For SC interchangeable pan solutions, explain:
   - Main machine model (the one that handles maximum production)
   - Pan combination (list from large to small)
   - Working weight range for each pan
4. Do NOT use markdown tables (| --- | format)
5. Use simple list format, for example:
   - SC-170: min 215 kg, max 359 kg
   - SC-160: min 170 kg, max 284 kg
6. Do not list irrelevant models

Please respond to the customer directly:"""
    else:
        format_prompt = f"""你是台灣元成機械的設備選型助手。請根據以下查詢結果，用繁體中文回覆客戶。

## 客戶查詢參數
{json.dumps(params, ensure_ascii=False, indent=2)}

## 系統查詢結果
{json.dumps(result, ensure_ascii=False, indent=2)}

## 回覆要求
1. 使用繁體中文
2. 清楚說明推薦的型號和原因
3. 如果是 SC 可換膜衣鍋方案，說明：
   - 主機型號（能處理最大產量的那個）
   - 膜衣鍋組合（從大到小列出）
   - 各膜衣鍋的工作重量範圍
4. 禁止使用 markdown 表格（| --- | 這種格式）
5. 使用簡潔的列表格式，例如：
   - SC-170：最小 215 kg，最大 359 kg
   - SC-160：最小 170 kg，最大 284 kg
6. 不要列出不相關的型號

請直接回覆客戶："""

    response = model.generate_content(format_prompt)
    return response.text


# ============================================================
# API 端點
# ============================================================


@app.get("/")
async def root():
    return {"message": "台灣元成機械 - 設備選型查詢 API", "version": "2.0.0"}


@app.get("/api/equipment")
async def get_all_equipment():
    """取得所有設備資料"""
    return EQUIPMENT_DATA


@app.get("/api/equipment/{equipment_type}")
async def get_equipment_by_type(equipment_type: str):
    """取得特定類型的設備資料"""
    equipment_type = equipment_type.upper()
    if equipment_type not in EQUIPMENT_DATA["equipment_types"]:
        raise HTTPException(status_code=404, detail=f"設備類型 {equipment_type} 不存在")
    return EQUIPMENT_DATA["equipment_types"][equipment_type]


@app.post("/api/query")
async def natural_language_query(request: QueryRequest) -> QueryResponse:
    """
    自然語言查詢設備型號（新版：程式邏輯篩選）

    流程：
    1. LLM 提取參數
    2. 程式邏輯精確篩選
    3. LLM 格式化回覆
    """
    try:
        # 步驟 1：提取參數
        params = extract_parameters(request.query)

        # 如果有指定設備類型，覆蓋 LLM 的判斷
        if request.equipment_type:
            params["equipment_type"] = request.equipment_type.upper()

        # 步驟 2：根據參數類型執行不同的查詢邏輯
        result = {}

        if params["query_type"] == "info" and params["specific_model"]:
            # 查詢特定型號資訊
            equipment_type = params["equipment_type"]
            if not equipment_type:
                # 從型號名稱推斷設備類型
                model_upper = params["specific_model"].upper()
                if "SMG" in model_upper:
                    equipment_type = "SMG"
                elif "FBD" in model_upper:
                    equipment_type = "FBD"
                elif "SC" in model_upper:
                    equipment_type = "SC"

            if equipment_type:
                model_info = get_model_info(equipment_type, params["specific_model"])
                if model_info:
                    result = {
                        "type": "model_info",
                        "equipment_type": equipment_type,
                        "model": model_info,
                        "density_basis": EQUIPMENT_DATA["equipment_types"][
                            equipment_type
                        ]["density_basis"],
                    }
                else:
                    result = {
                        "type": "error",
                        "message": f"找不到型號 {params['specific_model']}",
                    }
            else:
                result = {"type": "error", "message": "無法判斷設備類型"}

        elif params["query_type"] == "list":
            # 列出所有型號
            equipment_type = params["equipment_type"]
            if equipment_type and equipment_type in EQUIPMENT_DATA["equipment_types"]:
                result = {
                    "type": "list",
                    "equipment_type": equipment_type,
                    "models": EQUIPMENT_DATA["equipment_types"][equipment_type][
                        "models"
                    ],
                }
            else:
                result = {
                    "type": "list_all",
                    "equipment_types": list(EQUIPMENT_DATA["equipment_types"].keys()),
                }

        elif params["equipment_type"] == "SC" and params["needs_interchangeable_pan"]:
            # SC 可換膜衣鍋查詢
            max_weight = params["max_weight"] or 100
            min_weight = params["min_weight"] or (
                max_weight * 0.3
            )  # 預設最小為最大的 30%

            result = find_sc_interchangeable_combination_v2(max_weight, min_weight)
            result["type"] = "sc_interchangeable"

        elif params["max_weight"] or params["min_weight"]:
            # 單一產量查詢
            equipment_type = params["equipment_type"]
            target_weight = params["max_weight"] or params["min_weight"]

            if equipment_type:
                model = find_single_model_for_weight(equipment_type, target_weight)
                if model:
                    result = {
                        "type": "single_recommendation",
                        "equipment_type": equipment_type,
                        "target_weight": target_weight,
                        "recommended_model": model,
                        "density_basis": EQUIPMENT_DATA["equipment_types"][
                            equipment_type
                        ]["density_basis"],
                    }
                else:
                    result = {
                        "type": "error",
                        "message": f"找不到適合 {target_weight} 公斤的 {equipment_type} 型號",
                    }
            else:
                # 推薦所有適合的設備類型
                recommendations = {}
                for eq_type in ["SMG", "FBD", "SC"]:
                    model = find_single_model_for_weight(eq_type, target_weight)
                    if model:
                        recommendations[eq_type] = model

                result = {
                    "type": "multi_recommendation",
                    "target_weight": target_weight,
                    "recommendations": recommendations,
                }

        else:
            # 一般查詢，讓 LLM 直接回答
            result = {"type": "general_query"}

        # 步驟 3：格式化回覆
        language = request.language or "zh"

        if result.get("type") == "general_query":
            # 對於一般查詢，直接使用 LLM
            model = genai.GenerativeModel("gemini-2.0-flash")
            equipment_info = json.dumps(EQUIPMENT_DATA, ensure_ascii=False, indent=2)

            if language == "en":
                prompt = f"""You are an equipment selection assistant for Yenchen Machinery Co. Ltd.

Equipment Data:
{equipment_info}

Please answer the following question in English:
{request.query}"""
            else:
                prompt = f"""你是台灣元成機械的設備選型助手。

設備資料：
{equipment_info}

請用繁體中文回答以下問題：
{request.query}"""
            response = model.generate_content(prompt)
            response_text = response.text
        else:
            response_text = format_response(params, result, language)

        return QueryResponse(
            success=True,
            query=request.query,
            response=response_text,
            recommendations=[result] if result else None,
            equipment_type=params.get("equipment_type"),
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/search")
async def search_equipment(
    equipment_type: str,
    min_weight: Optional[float] = None,
    max_weight: Optional[float] = None,
    min_volume: Optional[float] = None,
    max_volume: Optional[float] = None,
):
    """結構化查詢設備型號"""
    equipment_type = equipment_type.upper()
    if equipment_type not in EQUIPMENT_DATA["equipment_types"]:
        raise HTTPException(status_code=404, detail=f"設備類型 {equipment_type} 不存在")

    models = EQUIPMENT_DATA["equipment_types"][equipment_type]["models"]
    results = []

    for model in models:
        match = True

        if min_weight is not None and model["max_weight"] < min_weight:
            match = False
        if max_weight is not None and model["min_weight"] > max_weight:
            match = False
        if min_volume is not None and model["max_volume"] < min_volume:
            match = False
        if max_volume is not None and model["min_volume"] > max_volume:
            match = False

        if match:
            results.append(model)

    return {
        "equipment_type": equipment_type,
        "query_params": {
            "min_weight": min_weight,
            "max_weight": max_weight,
            "min_volume": min_volume,
            "max_volume": max_volume,
        },
        "results": results,
        "count": len(results),
    }


@app.get("/api/sc/interchangeable")
async def sc_interchangeable_pan(
    min_weight: float, max_weight: float, language: str = "zh"
):
    """
    SC 包衣機可換膜衣鍋方案查詢（精確版）

    邏輯：
    1. 找到「剛好」能處理 max_weight 的最小型號（作為主機）
    2. 從主機往下找，涵蓋到 min_weight
    """
    result = find_sc_interchangeable_combination_v2(max_weight, min_weight)

    if not result["success"]:
        return result

    combination = result["combination"]
    main_machine = result["main_machine"]

    if language == "en":
        recommendation = f"Recommended: {main_machine['model']} main machine with {', '.join(m['model'] for m in combination)} interchangeable pans"
    else:
        recommendation = f"建議購買 {main_machine['model']} 主機，搭配 {', '.join(m['model'] for m in combination)} 的膜衣鍋"

    return {
        "success": True,
        "query_range": {"min": min_weight, "max": max_weight},
        "actual_coverage": result["actual_coverage"],
        "main_machine": main_machine,
        "combination": combination,
        "pan_count": len(combination),
        "recommendation": recommendation,
    }


@app.get("/health")
async def health_check():
    """健康檢查端點"""
    return {
        "status": "healthy",
        "gemini_configured": bool(GEMINI_API_KEY),
        "version": "2.0.0",
    }


if __name__ == "__main__":
    import uvicorn
    import os

    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
