# Expose Legacy REST API as an MCP Server in Azure APIM

> And with this, enable the use of AI agents to consume this legacy API using natural language via the MCP protocol.

This lab is designed to demonstrate how to transform a traditional REST API into a tool consumable by AI Agents (MCP) without changing a single line of backend code, using the new feature of Azure API Management.

## The Scenario

You work at **Futurist Bank**. You already have a legacy transfer API that works perfectly. The challenge now is to allow the company's AI assistants to perform banking operations using natural language, reusing the existing infrastructure.

- **Act 1**: The Banking Core (REST API Deploy).
- **Act 2**: The Gateway (Exposing in APIM).
- **Act 3**: The Classic Method (Consuming via Curl).
- **Act 4**: The Evolution (REST to MCP Transformation).
- **Act 5**: The AI Test (Performing the transfer with natural language).


### Before: Standard REST Consumption

```mermaid
graph LR
    User((User))
    App[Client App / Curl]
    APIM[Azure APIM]
    Func[Legacy Backend API]

    User -- "(1) Click / Command" --> App
    App -- "(2) HTTP GET/POST" --> APIM
    APIM -- "(3) Proxy Request" --> Func
    Func -- "(4) JSON Response" --> APIM
    APIM -- "(5) JSON Response" --> App
    App -- "(6) UI Display" --> User

    style APIM fill:#0072C6,stroke:#fff,stroke-width:2px,color:#fff
    style Func fill:#F25022,stroke:#fff,stroke-width:2px,color:#fff
    style App fill:#107C10,stroke:#fff,stroke-width:2px,color:#fff
```

### After: AI Agent Consumption via MCP

```mermaid
graph LR
    User((User))
    Agent[AI Agent / Copilot]
    APIM["Azure APIM<br/>(MCP Server)"]
    Func[Legacy Backend API]

    User -- "(1) Natural Language" --> Agent
    Agent -- "(2) List Tools" --> APIM
    Agent -- "(3) Call Tool" --> APIM
    APIM -- "(4) Proxy to REST" --> Func
    Func -- "(5) JSON Response" --> APIM
    APIM -- "(6) Tool Result" --> Agent
    Agent -- "(7) Final Answer" --> User

    style APIM fill:#0072C6,stroke:#fff,stroke-width:2px,color:#fff
    style Func fill:#F25022,stroke:#fff,stroke-width:2px,color:#fff
    style Agent fill:#107C10,stroke:#fff,stroke-width:2px,color:#fff
```


## Prerequisites

- Azure CLI installed and logged in.
- Azure Functions Core Tools (`func`).
- Python 3.10+.
- Visual Studio Code (with GitHub Copilot extension or Claude Desktop App).

---

## Stage Preparation (Environment)

Let's configure the variables to ensure uniqueness.

1. Run the setup script (`env-setup.sh`) to obtain the variables:

   ```bash
   # Execute (source to keep variables in the current shell)
   source env-setup.sh
   ```


---

## Act 1: The Banking Core (The REST API)

Let's create a simple Python API (Azure Functions v2) that simulates the banking system. It will have two endpoints: **list accounts** and **perform transfer**.

### 1.1 Create the Infrastructure

```bash
# Resource Group
az group create --name $GRP --location $LOC

# Storage Account
az storage account create --name $STG --location $LOC --resource-group $GRP --sku Standard_LRS

# Function App (Python)
az functionapp create --name $FUNC --storage-account $STG --consumption-plan-location $LOC --resource-group $GRP --runtime python --runtime-version 3.11 --functions-version 4 --os-type Linux
```

### 1.2 The Application Code

The project is already initialized in the `bank-api` folder.

```bash
cd bank-api
```

The `function_app.py` contains the logic for the banking operations (listing beneficiaries and transfers). You can review the code in `bank-api/function_app.py`.

Deploy the application:

```bash
func azure functionapp publish $FUNC
```

---

## Act 2: The Gateway (Azure APIM)

For the MCP magic to happen via Azure, we need the API to be managed and documented in APIM.

### 2.1 Provision APIM

> **Note**: The Developer tier takes about 30-40 minutes. If you already have one, you can reuse it.

```bash
az apim create --name $APIM --resource-group $GRP --location $LOC --publisher-name "Bank Admin" --publisher-email "admin@bank.com" --sku-name Developer
```

### 2.2 Define the Specification (OpenAPI/Swagger)

APIM needs to know how your API works. The file `openapi.json` is located inside the `bank-api` folder.

**Edit the file** and change `<YOUR_FUNC_APP>` to the real name of your Function App (check with `echo $FUNC`).

### 2.3 Import into APIM

1. Go to **Azure Portal** > **API Management** (`$APIM`).
2. In the left menu, **APIs** > **+ Add API**.
3. Select **OpenAPI**.
4. Upload the `openapi.json` file you just created.
5. Display name: **Bank API**.
6. API URL suffix: `bank`.
7. Click **Create**.

---

## Act 3: The Classic Method (Consuming via Curl)

Before involving AI, let's prove the API works in the traditional way.

1. In the APIM Portal, go to the **Settings** tab of your new API and uncheck "**Subscription required**" (to simplify the lab).
2. **Save**.

### Test via terminal

**List Beneficiaries:**

```bash
curl -X GET "https://$APIM.azure-api.net/bank/beneficiaries"
```
*Expected output: JSON with Alice, Bob, and Carlos.*

**Make Transfer:**

```bash
curl -X POST "https://$APIM.azure-api.net/bank/transfer" \
     -H "Content-Type: application/json" \
     -d '{"beneficiary_id": "101", "amount": 500}'
```
*Expected output: "Transfer of $500 performed to Alice Silva".*

---

## Act 4: The Evolution (REST to MCP Transformation)

Now we will use the new APIM feature to "expose" this REST API as an MCP Server, without changing the Python code.

1. In **Azure Portal**, inside your APIM resource.
2. In the left menu, **APIs** > **MCP servers**.
3. Click **+ Create** > **Expose an API as an MCP server**.
4. Fill in:
    - **API**: Select *Bank API* (the one we imported in Act 2).
    - **API operations**: Select all available operations (`List registered beneficiaries` and `Perform financial transfer`).
    - **Display name**: `Bank MCP`.
    - **Name**: `bank-mcp`.
    - **Description**: Banking tools for AI.
5. Click **Create**.
6. Once created, click on the name `bank-mcp`.
7. In the **Overview** tab, copy the **MCP server URL**.

---

## Act 5: The AI Test (Performing the transfer with natural language)

Let's configure the client (VS Code) to use this new server.

1. Open your project in VS Code.
2. Create or edit the `.vscode/mcp.json` file at the root of your workspace.
3. Add the configuration using the **URL** you copied:

   ```json
   {
     "mcpServers": {
       "bank-mcp": {
         "url": "https://<YOUR_MCP_SERVER_URL>",
         "type": "sse"
       }
     }
   }
   ```

4. **Restart VS Code** (Reload Window).

### The "Grand Finale"

Now, open **GitHub Copilot Chat** (or your preferred MCP extension chat) and interact in natural language.

**Prompt 1 (Discovery):**
> "Which beneficiaries do I have registered in my bank?"

**What happens behind the scenes:**
1. The AI reads the description of the `listBeneficiaries` tool in APIM.
2. The AI sends the intent to APIM via MCP protocol.
3. APIM translates this to a `GET /bank/beneficiaries`.
4. The API returns the JSON.
5. The AI formats the answer: *"You have Alice Silva (ID 101), Bob Santos..."*

**Prompt 2 (Action):**
> "Transfer 150 dollars to Bob Santos."

**What happens behind the scenes:**
1. The AI identifies the name "Bob Santos" and associates it with ID 102 (based on previous context).
2. The AI decides to call the `performTransfer` tool.
3. APIM receives the MCP call and converts it to a `POST /bank/transfer` with the body `{"beneficiary_id": "102", "amount": 150}`.
4. The Python processes and returns the receipt.
5. The AI responds: *"Success! The transfer of $150 to Bob Santos was performed. Protocol: TX-99999."*

---

## Conclusion

Congratulations! You transformed a "dumb" REST API into a set of intelligent tools for AI Agents, using only configuration in Azure API Management.

### Cleanup

```bash
az group delete --name $GRP --yes --no-wait
```
