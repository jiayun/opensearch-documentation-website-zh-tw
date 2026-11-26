---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "使用 OpenAI 的語意搜尋"
parent: Semantic search
grand_parent: Vector search
nav_order: 20
redirect_from:
  - /vector-search/tutorials/semantic-search/semantic-search-openai/
---

# 使用 OpenAI 嵌入模型的語意搜尋

本教學說明如何在 [Amazon OpenSearch Service](https://docs.aws.amazon.com/opensearch-service/) 中使用 [OpenAI 嵌入模型](https://platform.openai.com/docs/guides/embeddings) 實作語意搜尋。如需詳細資訊，請參閱 [語意搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/semantic-search/)。

如果使用 Python，您可以使用 [`opensearch-py-ml`](https://github.com/opensearch-project/opensearch-py-ml) 用戶端 CLI 建立 OpenAI 連接器並測試模型。CLI 會自動化許多組態步驟，加快設定速度並降低出錯的機會。如需使用 CLI 的詳細資訊，請參閱 [CLI 說明文件](https://opensearch-project.github.io/opensearch-py-ml/cli/index.html#)。
{: .tip}

如果使用自行管理的 OpenSearch，而不是 Amazon OpenSearch Service，請使用 [藍圖](https://github.com/opensearch-project/ml-commons/blob/main/docs/remote_inference_blueprints/openai_connector_embedding_blueprint.md) 建立連至 OpenAI 模型的連接器。

或者，您可以使用 [AIConnectorHelper 筆記本](https://github.com/opensearch-project/ml-commons/blob/main/docs/tutorials/aws/AIConnectorHelper.ipynb) 設定嵌入模型。
{: .tip}

請將前綴為 `your_` 的預留位置替換為您自己的值。
{: .note}

## 先決條件：建立 OpenSearch 叢集

前往 [Amazon OpenSearch Service 主控台](https://console.aws.amazon.com/aos/home) 並建立 OpenSearch 網域。

請記下網域的 Amazon Resource Name (ARN)；您會在後續步驟中使用它。

## 步驟 1：將 API 金鑰儲存在 AWS Secrets Manager

將您的 OpenAI API 金鑰儲存在 [AWS Secrets Manager](https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html)：

1. 開啟 AWS Secrets Manager。
1. 選取 **Store a new secret**。
1. 選取 **Other type of secret**。
1. 建立鍵值組，以 **my_openai_key** 作為鍵，並以您的 OpenAI API 金鑰作為值。
1. 將秘密命名為 `my_test_openai_secret`。

請記下秘密 ARN；您會在後續步驟中使用它。

## 步驟 2：建立 IAM 角色

若要使用步驟 1 建立的秘密，您必須建立具備該秘密讀取權限的 AWS Identity and Access Management (IAM) 角色。此 IAM 角色會設定在連接器中，並允許連接器讀取該秘密。

前往 IAM 主控台，建立名為 `my_openai_secret_role` 的新 IAM 角色，並新增下列信任政策與權限：

- 自訂信任政策：

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Principal": {
                "Service": "es.amazonaws.com"
            },
            "Action": "sts:AssumeRole"
        }
    ]
}
```
{% include copy.html %}

- 權限：

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Action": [
                "secretsmanager:GetSecretValue",
                "secretsmanager:DescribeSecret"
            ],
            "Effect": "Allow",
            "Resource": "your_secret_arn_created_in_step1"
        }
    ]
}
```
{% include copy.html %}

請記下角色 ARN；您會在後續步驟中使用它。

## 步驟 3：在 Amazon OpenSearch Service 中設定 IAM 角色

請依照下列步驟，在 Amazon OpenSearch Service 中設定 IAM 角色。

### 步驟 3.1：建立用於簽署連接器請求的 IAM 角色

產生一個專門用於簽署 Create Connector API 請求的新 IAM 角色。

建立名為 `my_create_openai_connector_role` 的 IAM 角色，並使用下列信任政策與權限：

- 自訂信任政策： 

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Principal": {
                "AWS": "your_iam_user_arn"
            },
            "Action": "sts:AssumeRole"
        }
    ]
}
```
{% include copy.html %}

您會使用 `your_iam_user_arn` IAM 使用者在步驟 4 中擔任此角色。

- 權限：

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": "iam:PassRole",
            "Resource": "your_iam_role_arn_created_in_step2"
        },
        {
            "Effect": "Allow",
            "Action": "es:ESHttpPost",
            "Resource": "your_opensearch_domain_arn_created/*"
        }
    ]
}
```
{% include copy.html %}

請記下此角色 ARN；您會在後續步驟中使用它。

### 步驟 3.2：對應後端角色

請依照下列步驟對應後端角色：

1. 登入 OpenSearch Dashboards，並在頂端選單選取 **Security**。
2. 選取 **Roles**，然後選取 **ml_full_access** 角色。 
3. 在 **ml_full_access** 角色詳細資料頁面上，選取 **Mapped users**，然後選取 **Manage mapping**。 
4. 在 **Backend roles** 欄位中輸入步驟 3.1 建立的 IAM 角色 ARN，如下圖所示。
    ![對應後端角色]({{site.url}}{{site.baseurl}}/images/vector-search-tutorials/mapping_iam_role_arn.png)
5. 選取 **Map**。 

IAM 角色現已成功設定在您的 OpenSearch 叢集中。

## 步驟 4：建立連接器

請依照下列步驟，為 OpenAI 模型建立連接器。如需建立連接器的詳細資訊，請參閱 [連接器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/)。

使用從 AWS 取得的暫時認證資訊執行下列 Python 程式碼。
 
```python
import boto3
import requests 
from requests_aws4auth import AWS4Auth

host = 'your_amazon_opensearch_domain_endpoint_created'
region = 'your_amazon_opensearch_domain_region'
service = 'es'

assume_role_response = boto3.Session().client('sts').assume_role(
  RoleArn="your_iam_role_arn_created_in_step3.1",
  RoleSessionName="your_session_name"
)
credentials = assume_role_response["Credentials"]
awsauth = AWS4Auth(credentials["AccessKeyId"], credentials["SecretAccessKey"], region, service, session_token=credentials["SessionToken"])

path = '/_plugins/_ml/connectors/_create'
url = host + path

payload = {
  "name": "OpenAI embedding model connector",
  "description": "Connector for OpenAI embedding model",
  "version": "1.0",
  "protocol": "http",
  "credential": {
    "secretArn": "your_secret_arn_created_in_step1",
    "roleArn": "your_iam_role_arn_created_in_step2"
  },
  "parameters": {
    "model": "text-embedding-ada-002"
  },
  "actions": [
    {
      "action_type": "predict",
      "method": "POST",
      "url": "https://api.openai.com/v1/embeddings",
      "headers": {
        "Authorization": "Bearer ${credential.secretArn.my_openai_key}"
      },
      "request_body": "{ \"input\": ${parameters.input}, \"model\": \"${parameters.model}\" }",
      "pre_process_function": "connector.pre_process.openai.embedding",
      "post_process_function": "connector.post_process.openai.embedding"
    }
  ]
}

headers = {"Content-Type": "application/json"}

r = requests.post(url, auth=awsauth, json=payload, headers=headers)
print(r.text)
```
{% include copy.html %}

此指令碼會輸出連接器 ID：

```json
{"connector_id":"OBUSRI0BTaDH9c7tUxfU"}
```

請記下連接器 ID；您會在下一個步驟中使用它。

## 步驟 5：建立並測試模型

登入 OpenSearch Dashboards，開啟 Dev Tools 主控台，然後執行下列請求以建立並測試模型。

1. 建立模型群組：

    ```json
    POST /_plugins/_ml/model_groups/_register
    {
        "name": "OpenAI_embedding_model",
        "description": "Test model group for OpenAI embedding model"
    }
    ```
    {% include copy-curl.html %}

    回應包含模型群組 ID：

    ```json
    {
      "model_group_id": "ORUSRI0BTaDH9c7t9heA",
      "status": "CREATED"
    }
    ```

2. 註冊模型：

    ```json
    POST /_plugins/_ml/models/_register
    {
      "name": "OpenAI embedding model",
      "function_name": "remote",
      "description": "test embedding model",
      "model_group_id": "ORUSRI0BTaDH9c7t9heA",
      "connector_id": "OBUSRI0BTaDH9c7tUxfU"
    }
    ```
    {% include copy-curl.html %}

    回應包含模型 ID：

    ```json
    {
      "task_id": "OhUTRI0BTaDH9c7tLhcv",
      "status": "CREATED",
      "model_id": "OxUTRI0BTaDH9c7tLhdE"
    }
    ```

3. 部署模型：

    ```json
    POST /_plugins/_ml/models/OxUTRI0BTaDH9c7tLhdE/_deploy
    ```
    {% include copy-curl.html %}

    回應包含部署作業的工作 ID：

    ```json
    {
      "task_id": "PkoTRI0BOhavBOmfkCmF",
      "task_type": "DEPLOY_MODEL",
      "status": "COMPLETED"
    }
    ```

4. 測試模型：

    ```json
    POST /_plugins/_ml/models/OxUTRI0BTaDH9c7tLhdE/_predict
    {
      "parameters": {
        "input": ["hello world", "how are you"]
      }
    }
    ```
    {% include copy-curl.html %}

    回應包含模型產生的嵌入：

    ```json
    {
      "inference_results": [
        {
          "output": [
            {
              "name": "sentence_embedding",
              "data_type": "FLOAT32",
              "shape": [
                1536
              ],
              "data": [
                -0.014907048,
                0.0013432145,
                -0.01851529,
                ...]
            },
            {
              "name": "sentence_embedding",
              "data_type": "FLOAT32",
              "shape": [
                1536
              ],
              "data": [
                -0.014011521,
                -0.0067330617,
                -0.011700075,
                ...]
            }
          ],
          "status_code": 200
        }
      ]
    }
    ```

## 步驟 6：設定語意搜尋

請依照下列步驟設定語意搜尋。

### 步驟 6.1：建立資料匯入管線

首先，建立使用模型從輸入文字產生嵌入的 [資料匯入管線]({{site.url}}{{site.baseurl}}/ingest-pipelines/)：

```json
PUT /_ingest/pipeline/my_openai_embedding_pipeline
{
    "description": "text embedding pipeline",
    "processors": [
        {
            "text_embedding": {
                "model_id": "your_embedding_model_id_created_in_step5",
                "field_map": {
                    "text": "text_knn"
                }
            }
        }
    ]
}
```
{% include copy-curl.html %}

### 步驟 6.2：建立向量索引

接著，建立用於儲存輸入文字與所產生嵌入的向量索引：

```json
PUT my_index
{
  "settings": {
    "index": {
      "default_pipeline": "my_openai_embedding_pipeline",
      "knn": "true"
    }
  },
  "mappings": {
    "properties": {
      "text_knn": {
        "type": "knn_vector",
        "dimension": 1536,
        "space_type": "cosinesimil"
      }
    }
  }
}
```
{% include copy-curl.html %}

### 步驟 6.3：匯入資料

將範例文件匯入索引：

```json
POST /my_index/_doc/1000001
{
    "text": "hello world."
}
```
{% include copy-curl.html %}

### 步驟 6.4：搜尋索引

執行向量搜尋，以從向量索引擷取文件：

```json
POST /my_index/_search
{
  "query": {
    "neural": {
      "text_knn": {
        "query_text": "hello",
        "model_id": "your_embedding_model_id_created_in_step5",
        "k": 100
      }
    }
  },
  "size": "1",
  "_source": ["text"]
}
```
{% include copy-curl.html %}

## 相關說明文件

- [語意搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/semantic-search/)
- [第三方機器學習平台的連接器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/)
- [文字嵌入處理器]({{site.url}}{{site.baseurl}}/ingest-pipelines/processors/text-embedding/)
- [神經查詢]({{site.url}}{{site.baseurl}}/query-dsl/specialized/neural/)
