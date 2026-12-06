import requests
from chat import API_KEY, URL


def loyalty_points(amount_naira):
    # 1 Sweet Point for every N1,000 spent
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


def post(messages):
    body = {"contents": messages, "tools": TOOLS}
    r = requests.post(URL, json=body, headers={"x-goog-api-key": API_KEY}, timeout=60)
    r.raise_for_status()
    return r.json()["candidates"][0]["content"]


QUESTION = "My order is N180,000 and I live on the mainland. What is my delivery fee?"

messages = [{"role": "user", "parts": [{"text": QUESTION}]}]
reply = post(messages)

call = next((p["functionCall"] for p in reply["parts"] if "functionCall" in p), None)

if call:
    print("AI ASKED FOR:", call["name"], call["args"])
    result = FUNCTIONS[call["name"]](**call["args"])
    print("TOOL RESULT:", result)

    response_part = {"name": call["name"], "response": {"result": result}}
    if "id" in call:
        response_part["id"] = call["id"]

    messages.append(reply)
    messages.append({"role": "user", "parts": [{"functionResponse": response_part}]})

    final = post(messages)
    print("FINAL:", "".join(p.get("text", "") for p in final["parts"]))
else:
    print("No tool call.")