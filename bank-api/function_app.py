import azure.functions as func
import logging
import json

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

# In-memory database (simulation)
DB = {
    "beneficiaries": [
        {"id": "101", "name": "Alice Silva", "bank": "Nubank"},
        {"id": "102", "name": "Bob Santos", "bank": "Inter"},
        {"id": "103", "name": "Carlos Oliveira", "bank": "Itau"}
    ]
}

@app.route(route="beneficiaries", methods=["GET"])
def list_beneficiaries(req: func.HttpRequest) -> func.HttpResponse:
    return func.HttpResponse(
        json.dumps(DB["beneficiaries"]),
        mimetype="application/json",
        status_code=200
    )

@app.route(route="transfer", methods=["POST"])
def perform_transfer(req: func.HttpRequest) -> func.HttpResponse:
    try:
        body = req.get_json()
        beneficiary_id = body.get('beneficiary_id')
        amount = body.get('amount')

        # Simple validation
        beneficiary = next((f for f in DB["beneficiaries"] if f["id"] == beneficiary_id), None)

        if not beneficiary:
            return func.HttpResponse(json.dumps({"error": "Beneficiary not found"}), status_code=404)

        # Simulate processing
        receipt = {
            "status": "success",
            "message": f"Transfer of ${amount} performed to {beneficiary['name']}",
            "protocol": "TX-99999"
        }

        return func.HttpResponse(json.dumps(receipt), mimetype="application/json", status_code=200)
    except ValueError:
        return func.HttpResponse("Invalid JSON", status_code=400)
