---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "連接器工具"
has_children: false
has_toc: false
nav_order: 20
parent: Tools
grand_parent: Agents and tools
---

<!-- vale off -->
# 連接器工具
**於 2.15 版推出**
{: .label .label-purple }
<!-- vale on -->

`ConnectorTool` 會使用外部服務的 REST API 向該服務傳送請求。例如，您可以使用 `ConnectorTool` 呼叫 AWS Lambda 函式。

## 步驟 1：建立包含 `execute` 動作的連接器

若要使用 `ConnectorTool`，您必須建立包含 `execute` 動作的[連接器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/)。在此範例中，您將為一個 Lambda 函式建立連接器，該函式接受兩個整數並傳回其總和。請在 `url` 欄位中提供函式 URL。如需詳細資訊，請參閱 [Lambda 函式 URL](https://docs.aws.amazon.com/lambda/latest/dg/lambda-urls.html)。`request_body` 定義傳送至函式的請求範本，並包含 `${parameters.number1}` 和 `${parameters.number2}` 預留位置：

```json
POST _plugins/_ml/connectors/_create
{
  "name": "Lambda connector of simple calculator",
  "description": "Demo connector of lambda function",
  "version": 1,
  "protocol": "aws_sigv4",
  "parameters": {
    "region": "<YOUR AWS REGION>",
    "service_name": "lambda"
  },
  "credential": {
    "access_key": "<YOUR ACCESS KEY>",
    "secret_key": "<YOUR SECRET KEY>",
    "session_token": "<YOUR SESSION TOKEN>"
  },
  "actions": [
    {
      "action_type": "execute",
      "method": "POST",
      "url": "<YOUR LAMBDA FUNCTION URL>",
      "headers": {
        "content-type": "application/json"
      },
      "request_body": "{ \"number1\":\"${parameters.number1}\", \"number2\":\"${parameters.number2}\" }"
    }
  ]
}
```
{% include copy-curl.html %} 

OpenSearch 會傳回連接器 ID：

```json
{
  "connector_id": "Zz1XEJABXWrLmr4mewEF"
}
```

## 步驟 2：註冊執行 `ConnectorTool` 的流程代理程式

在此範例中，Lambda 函式會將兩個輸入數字相加，並在 `result` 欄位中傳回其總和：

```json
{
  "result": 5
}
```

依預設，`ConnectorTool` 預期 Lambda 函式會傳回名為 `response` 的欄位。若要改為從 `result` 欄位擷取結果，請在 `response_filter` 參數中指定該欄位的 [JSON 路徑](https://github.com/json-path/JsonPath) (`$.result`)。`ConnectorTool` 會使用此路徑擷取結果。

若要執行 `ConnectorTool`，請建立流程代理程式（flow agent）。流程代理程式會依序執行一系列工具，並傳回最後一個工具的輸出。若要建立流程代理程式，請傳送下列註冊代理程式請求。請提供上一個步驟中傳回的連接器 ID 以及 `response_filter`：

```json
POST /_plugins/_ml/agents/_register
{
  "name": "Demo agent of Lambda connector",
  "type": "flow",
  "description": "This is a demo agent",
  "app_type": "demo",
  "tools": [
    {
      "type": "ConnectorTool",
      "name": "lambda_function",
      "parameters": {
        "connector_id": "Zz1XEJABXWrLmr4mewEF",
        "response_filter": "$.result"
      }
    }
  ]
}
```
{% include copy-curl.html %} 

如需參數說明，請參閱[註冊參數](#register-parameters)。

OpenSearch 會傳回代理程式 ID：

```json
{
  "agent_id": "az1XEJABXWrLmr4miAFj"
}
```

## 步驟 3：執行代理程式

傳送下列請求以執行代理程式。OpenSearch 會將 `${parameters.number1}` 和 `${parameters.number2}` 預留位置取代為請求中的 `number1` 和 `number2` 值：

```json
POST /_plugins/_ml/agents/az1XEJABXWrLmr4miAFj/_execute
{
  "parameters": {
    "number1": 2,
    "number2": 3
  }
}
```
{% include copy-curl.html %} 

在回應中，`result` 欄位包含 Lambda 函式傳回的值：

```json
{
  "inference_results": [
    {
      "output": [
        {
          "name": "response",
          "result": 5
        }
      ]
    }
  ]
}
```

## 註冊參數

下表列出註冊代理程式時可用的所有工具參數。

參數 | 類型 | 必要/選用 | 說明
:--- | :--- | :--- | :---
`connector_id` | 字串 | 必要 | 包含 `execute` 動作的連接器 ID。
`response_filter` | 字串 | 選用 | 回應欄位的 [JSON 路徑](https://github.com/json-path/JsonPath)，該欄位包含叫用 API 的結果。如果未指定 `response_filter`，則 `ConnectorTool` 預期 API 回應位於名為 `response` 的欄位中。

## 執行參數

執行代理程式時傳遞的參數，會對應至連接器 `execute` 動作之 `request_body` 中的預留位置。請在執行請求中，為每個 `${parameters.<name>}` 預留位置提供 `<name>` 參數。在此範例中，參數為 `number1` 和 `number2`。

## 測試工具

您可以在代理程式工作流程中執行此工具，也可以使用 [Execute Tool API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/execute-tool/) 單獨執行。使用 Execute Tool API 可測試個別工具或執行獨立操作。