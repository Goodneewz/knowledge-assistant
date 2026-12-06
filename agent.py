import time
import requests
from chat import API_KEY, URL
from rag import SYSTEM, chunks
from search import top_k


def loyalty_points(amount_naira):
    return int(amount_naira // 1000)


def delivery_fee(area, order_total):
    if order_total > 50000:
        return 0
    if area.lower() == "island":
        return 4000
    return 2500


FUNCTIONS = {"loyalty_points": loyalty_points, "delivery_fee": delivery_fee}

TOOLS = [{"functionDeclarations": [
    {
        "name": "loyalty_points",
        "description": "Calculate how many Sweet Points a customer earns for an order. 1 point per N1,000 spent.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "amount_naira": {"type": "NUMBER", "description": "Total order amount in naira"}
            },
            "required": ["amount_naira"],
        },
    },
    {
        "name": "delivery_fee",
        "description": "Work out the delivery fee in naira. Mainland costs N2,500. Island costs N4,000. Delivery is free for orders above N50,000.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "area": {"type": "STRING", "description": "Either 'mainland' or 'island'"},
                "order_total": {"type": "NUMBER", "description": "Order total in naira"}
            },
            "required": ["area", "order_total"],
        },
    },
]}]

TOOL_RULE = """
8. For loyalty point or delivery fee calculations, always use the tools. Never calculate these yourself. Use the tool result as the fact."""

REFUSAL = "I don't have that information. Please message us on WhatsApp: +234 800 000 0000."


def post(messages):
    body = {
        "system_instruction": {"parts": [{"text": SYSTEM + TOOL_RULE}]},
        "contents": messages,
        "tools": TOOLS,
        "generationConfig": {"temperature": 0},
    }
    for attempt in range(3):
        try:
            r = requests.post(URL, json=body, headers={"x-goog-api-key": API_KEY}, timeout=60)
            if r.status_code in (429, 500, 503) and attempt < 2:
                time.sleep(3 * 2 ** attempt)
                continue
            r.raise_for_status()
            return r.json()["candidates"][0]["content"]
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
            if attempt == 2:
                raise
            time.sleep(3 * 2 ** attempt)


def answer_with_tools(question):
    hits = top_k(question, chunks, k=20)
    context = "\n".join(f"[{c['id']}] {c['text']}" for score, c in hits)
    messages = [{"role": "user", "parts": [{"text": f"CONTEXT:\n{context}\n\nQUESTION: {question}"}]}]
    for _ in range(3):
        reply = post(messages)
        call = next((p["functionCall"] for p in reply["parts"] if "functionCall" in p), None)
        if call is None:
            return "".join(p.get("text", "") for p in reply["parts"])
        if call["name"] not in FUNCTIONS:
            return REFUSAL
        result = FUNCTIONS[call["name"]](**call["args"])
        part = {"name": call["name"], "response": {"result": result}}
        if "id" in call:
            part["id"] = call["id"]
        messages.append(reply)
        messages.append({"role": "user", "parts": [{"functionResponse": part}]})
    return REFUSAL


if __name__ == "__main__":
    questions = [
        "I made an order worth N180,000. How many points do I get?",
        "My order is N30,000 and I live on Lagos Island. What is my delivery fee?",
        "Do you deliver to Abuja?",
        "Hello",
    ]
    for q in questions:
        print("\nQ:", q)
        print(answer_with_tools(q))