---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "建立或更新角色"
parent: Role APIs
grand_parent: Security APIs
nav_order: 10
---

# 建立或更新角色 API
**1.0 版導入**
{: .label .label-purple }

建立或取代一個或多個角色。每個提供的角色定義會完整取代現有定義。如需指定多個角色的資訊，請參閱[建立或更新多個角色](#creating-or-updating-multiple-roles)。若要更新角色的個別屬性，請使用 [Patch Roles API]({{site.url}}{{site.baseurl}}/security/api/roles/patch-roles/)。

## 端點

```json
PUT /_plugins/_security/api/roles
PUT /_plugins/_security/api/roles/{role}
```

## 路徑參數

下表列出可用的路徑參數。

| 參數 | 資料類型 | 描述 |
| :--- | :--- | :--- |
| `role` | 字串 | 要建立或取代的角色名稱。選用。 |

## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 資料類型 | 描述 |
| :--- | :--- | :--- |
| `wait_for_completion` | 布林值 | 是否等待組態寫入與重新載入完成。當為 `false` 時，API 會在驗證後傳回任務 ID。預設為 `true`。 |

## 請求本文欄位

請求本文為必要。當您指定角色名稱時，本文是具有下列欄位的 JSON 物件。

| 欄位 | 資料類型 | 描述 | 必要 |
| :--- | :--- | :--- | :--- |
| `cluster_permissions` | 字串陣列 | 此角色允許的叢集層級動作。指定個別動作（例如 `indices:admin/create`）或動作群組（例如 `cluster_composite_ops`）。 | 否 |
| `index_permissions` | 物件陣列 | 此角色授予的索引層級權限。每個物件包含 `index_patterns`、`allowed_actions`，以及選用的 `dls`、`fls` 與 `masked_fields`。 | 否 |
| `tenant_permissions` | 物件陣列 | 此角色授予的租用戶層級權限。每個物件包含 `tenant_patterns` 與 `allowed_actions`。 | 否 |
| `description` | 字串 | 角色的描述。 | 否 |
| `hidden` | 布林值 | 是否對 API 與 OpenSearch Dashboards 隱藏此角色。預設為 `false`。 | 否 |
| `reserved` | 布林值 | 此角色是否為唯讀且無法修改。預設為 `false`。 | 否 |

`index_permissions` 物件包含下列欄位。

| 欄位 | 資料類型 | 描述 | 必要 |
| :--- | :--- | :--- | :--- |
| `index_patterns` | 字串陣列 | 套用權限的索引。支援萬用字元模式，例如 `movies*`。 | 是 |
| `allowed_actions` | 字串陣列 | 此角色允許的索引層級動作。指定個別動作（例如 `indices:data/read/search`）或動作群組（例如 `read`）。 | 是 |
| `dls` | 字串 | 以字串表示的查詢，用來限制此角色可以讀取的文件。如需詳細資訊，請參閱[文件層級安全性]({{site.url}}{{site.baseurl}}/security/access-control/document-level-security/)。 | 否 |
| `fls` | 字串陣列 | 此角色可以讀取的文件欄位。若要改為排除欄位，請在欄位前加上 `~`。如需詳細資訊，請參閱[欄位層級安全性]({{site.url}}{{site.baseurl}}/security/access-control/field-level-security/)。 | 否 |
| `masked_fields` | 字串陣列 | 要匿名化的文件欄位。如需詳細資訊，請參閱[欄位遮罩]({{site.url}}{{site.baseurl}}/security/access-control/field-masking/)。 | 否 |

`tenant_permissions` 物件包含下列欄位。

| 欄位 | 資料類型 | 描述 | 必要 |
| :--- | :--- | :--- | :--- |
| `tenant_patterns` | 字串陣列 | 套用權限的租用戶。支援萬用字元模式。 | 是 |
| `allowed_actions` | 字串陣列 | 此角色允許的租用戶層級動作。有效值為 `kibana_all_read` 與 `kibana_all_write`。 | 是 |

> 當文件層級或欄位層級安全性規則的目標是 [`text`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/text/) 欄位時，標準分析器會在 Unicode 特殊字元處分割欄位值，因此包含這類字元的值會被編製索引為多個詞元。
>
> 例如，值 `"user.id": "User-1"` 與 `"user.id": "User-2"` 都包含連字號，因此分析器無法區分這兩位使用者，並將兩者視為相同的值。這可能會無意間篩選文件，並授予對該規則原本要隱藏之文件的存取權。
>
> 若要避免此情況，請使用自訂分析器，或將欄位對應為 [`keyword`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/keyword/)，以執行完全相符搜尋。如需 `text` 欄位中應避免之字元的清單，請參閱[字詞邊界](https://unicode.org/reports/tr29/#Word_Boundaries)。
{: .warning}

## 範例請求：建立一個角色

```json
PUT _plugins/_security/api/roles/test-role
{
  "cluster_permissions": [
    "cluster_composite_ops",
    "indices_monitor"
  ],
  "index_permissions": [
    {
      "index_patterns": [
        "movies*"
      ],
      "dls": "",
      "fls": [],
      "masked_fields": [],
      "allowed_actions": [
        "read"
      ]
    }
  ],
  "tenant_permissions": [
    {
      "tenant_patterns": [
        "human_resources"
      ],
      "allowed_actions": [
        "kibana_all_read"
      ]
    }
  ]
}
```
{% include copy-curl.html security=true %}

## 範例回應

成功的請求會為新角色傳回 HTTP 狀態 `201`，或為已取代的角色傳回 `200`：

```json
{
  "status": "CREATED",
  "message": "'test-role' created."
}
```

若您將 `wait_for_completion` 設為 `false`，成功提交會傳回 HTTP 狀態 `200`，且回應包含任務 ID，而非完成的結果：

```json
{
  "task": "oTUltX4IQMOUUVeiohTt8A:1234"
}
```

使用 [Get Task API]({{site.url}}{{site.baseurl}}/api-reference/tasks/get-tasks/) 擷取任務的狀態與結果。如需詳細資訊，請參閱[使用 wait_for_completion 進行組態變更]({{site.url}}{{site.baseurl}}/security/api/index/#using-wait_for_completion-for-configuration-changes)。

## 建立或更新多個角色
**3.10 版導入**
{: .label .label-purple }

若要在單一請求中建立或取代多個角色，請省略路徑中的角色名稱。請求本文是非空的 JSON 物件，其中每個索引鍵是角色名稱，每個值是包含[請求本文欄位](#request-body-fields)中欄位的角色定義。未包含在請求中的角色不會變更。

若角色名稱或定義無效，或不允許變更，則請求中的角色都不會寫入。請求中的每個角色都受到與單一角色請求相同的權限與限制，包括修改保留或隱藏角色的限制。如需 API 存取需求，請參閱[安全性 REST API 權限]({{site.url}}{{site.baseurl}}/security/access-control/api/)。

單一請求中的角色數量受 `plugins.security.restapi.bulk_max_entries` 叢集設定限制。預設為 `1000`。如需詳細資訊，請參閱[安全性設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/security-settings/#rest-management-api-settings)。

### 範例請求：建立多個角色

下列請求會建立或取代兩個角色：

```json
PUT /_plugins/_security/api/roles
{
  "movies_reader": {
    "cluster_permissions": [],
    "index_permissions": [
      {
        "index_patterns": ["movies*"],
        "allowed_actions": ["read"]
      }
    ],
    "tenant_permissions": []
  },
  "cluster_observer": {
    "cluster_permissions": ["cluster_monitor"],
    "index_permissions": [],
    "tenant_permissions": []
  }
}
```
{% include copy-curl.html security=true %}

### 範例回應

成功的請求會傳回 HTTP 狀態 `200`，包括所有提供的角色皆為新角色的情況：

```json
{
  "status": "OK",
  "message": "Resources updated."
}
```
