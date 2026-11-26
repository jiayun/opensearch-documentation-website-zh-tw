---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "文件層級安全性"
parent: Access control
nav_order: 90
redirect_from:
- /security-plugin/access-control/document-level-security/
---

# 文件層級安全性

文件層級安全性（DLS）決定角色在讀取作業（例如搜尋與 get）中可以擷取哪些文件。預設不會限制寫入作業。如果角色具有在索引中為文件編製索引或刪除文件的權限，仍可覆寫或移除被 DLS 隱藏的文件。更新作業是例外：套用 DLS 時，Security 外掛程式會拒絕這些作業。如需詳細資訊，請參閱 [DLS 與寫入權限](#dls-and-write-permissions) 與 [更新文件](#updating-documents)。

若要開始使用 DLS，請開啟 OpenSearch Dashboards 並選擇 **Security**。接著選取 **Roles**，建立新角色，並檢視下圖所示的 **Index permissions** 區段。

![OpenSearch Dashboards 中的文件與欄位層級安全性畫面]({{site.url}}{{site.baseurl}}/images/security-dls.png)

當您使用 REST API 或 OpenSearch Dashboards 定義角色時，每個 DLS 查詢都會受到 `plugins.security.restapi.max_string_length` 設定的限制，預設為 4,096 個字元。此限制不適用於在 `roles.yml` 中定義並使用 `securityadmin.sh` 上傳的角色。如需詳細資訊，請參閱 [REST 管理 API 設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/security-settings/#rest-management-api-settings)。
{: .warning}

## 簡單角色

DLS 使用 OpenSearch 查詢領域特定語言（DSL）來定義角色可擷取的文件。在 OpenSearch Dashboards 中，選擇索引模式，並在 **Document-level security** 區段提供查詢：

```json
{
  "bool": {
    "must": {
      "match": {
        "genres": "Comedy"
      }
    }
  }
}
```

此查詢指定：角色若要存取文件，其 `genres` 欄位必須包含 `Comedy`。

傳送到 `_search` API 的典型請求會在查詢外層包含 `{ "query": { ... } }`，但在此情況下，您只需指定查詢本身。

## 透過存取 REST API 更新角色 

在 REST API 中，您以字串形式提供查詢，因此必須跳脫引號。此角色允許使用者讀取任何符合 `pub*` 模式的索引中，欄位 `public` 設為 `true` 的任何文件：

```json
PUT _plugins/_security/api/roles/public_data
{
  "cluster_permissions": [
    "cluster_composite_ops_ro"
  ],
  "index_permissions": [{
    "index_patterns": [
      "pub*"
    ],
    "dls": "{\"term\": { \"public\": true}}",
    "allowed_actions": [
      "read"
    ]
  }]
}
```

這些查詢可以依您的需求寫得任意複雜，但我們建議保持簡單，以盡量降低文件層級安全性功能對叢集的效能影響。
{: .warning }

### 關於 text 欄位中 Unicode 特殊字元的注意事項

由於與 Unicode 特殊字元相關的字詞邊界，當 [text 欄位類型]({{site.url}}{{site.baseurl}}/opensearch/supported-field-types/text/) 的值包含其中一個特殊字元時，Unicode 標準分析器無法將該值作為完整值編製索引。因此，包含特殊字元的 text 欄位值會被標準分析器剖析為以該特殊字元分隔的多個值，實際上是將其兩側的不同元素斷詞。這可能導致非預期地篩選文件，並可能削弱對這些文件存取的控制。

下列範例說明包含特殊字元、且會被標準分析器不當剖析的值。在此範例中，值裡的連字號／減號會使分析器無法區分 `user.id` 的兩位不同使用者，並將他們視為同一人：

```json
{
  "bool": {
    "must": {
      "match": {
        "user.id": "User-1"
      }
    }
  }
}
```

```json
{
  "bool": {
    "must": {
      "match": {
        "user.id": "User-2"
      }
    }
  }
}
```

使用 Query DSL 或 REST API 時，若要避免此情況，您可以使用自訂分析器，或將欄位對應為 `keyword`，以執行完全相符搜尋。關於後者，請參閱 [Keyword 欄位類型]({{site.url}}{{site.baseurl}}/opensearch/supported-field-types/keyword/)。

當欄位類型為 `text` 時，應避免的字元清單請參閱 [字詞邊界](https://unicode.org/reports/tr29/#Word_Boundaries)。


## 參數替換

有多個變數可供您根據使用者的特性來強制執行規則。例如，`${user.name}` 會替換為目前使用者的名稱。

此規則允許使用者讀取任何文件，只要使用者名稱是 `readable_by` 欄位的其中一個值：

```json
PUT _plugins/_security/api/roles/user_data
{
  "cluster_permissions": [
    "cluster_composite_ops_ro"
  ],
  "index_permissions": [{
    "index_patterns": [
      "pub*"
    ],
    "dls": "{\"term\": { \"readable_by\": \"${user.name}\"}}",
    "allowed_actions": [
      "read"
    ]
  }]
}
```

下表列出可用的替換項目。

詞彙 | 替換為
:--- | :---
`${user.name}` | 使用者名稱。
`${user.roles}` | 以逗號分隔、加上引號的使用者後端角色清單。
`${user.securityRoles}` | 以逗號分隔、加上引號的使用者安全性角色清單。
`${attr.<TYPE>.<NAME>}` | 為使用者定義、名稱為 `<NAME>` 的屬性。`<TYPE>` 為 `internal`、`jwt`、`proxy` 或 `ldap`。

如果變數不存在，請求會失敗並產生錯誤。

### 後援值
**自 3.7.0 導入**
{: .label .label-purple }

您可以為可能不存在的變數指定後援值。後援值可以是常值，也可以是另一個變數。

在下列範例中，`notexists` 屬性未定義，且 `attr1` 設為 `foo`。

 詞彙                                           | 替換結果
:-----------------------------------------------|:--------------
 `${attr.proxy.notexists:-bar}`                 | `bar`
 `${attr.proxy.notexists:-${attr.proxy.attr1}}` | `foo`

## 屬性型安全性

您可以搭配 `terms_set` 查詢使用角色與參數替換，以啟用屬性型安全性。在下列範例中，只有當使用者的 `permissions` 屬性包含文件 `security_attributes` 欄位中的每個值時，使用者才能讀取該文件。

索引中的 `security_attributes` 欄位類型必須為 `keyword`。
{: .note}

首先，建立使用者並指定使用者的屬性：

```json
PUT _plugins/_security/api/internalusers/user1
{
  "password": "<password>",
  "backend_roles": ["abac"],
  "attributes": {
    "permissions": "\"att1\", \"att2\", \"att3\""
  }
}
```

然後建立角色，將 `permissions` 屬性代入 DLS 查詢：

```json
PUT _plugins/_security/api/roles/abac
{
  "index_permissions": [{
    "index_patterns": [
      "*"
    ],
    "dls": "{\"terms_set\": {\"security_attributes\": {\"terms\": [${attr.internal.permissions}], \"minimum_should_match_script\": {\"source\": \"doc['security_attributes'].length\"}}}}",
    "allowed_actions": [
      "read"
    ]
  }]
}
```

最後，將角色對應至使用者的後端角色：

```json
PUT _plugins/_security/api/rolesmapping/abac
{
  "backend_roles": ["abac"]
}
```

## 搭配 DLS 使用詞彙層級查閱查詢 (TLQ)

DLS 查詢可以包含詞彙層級查閱查詢 (term-level lookup query，TLQ)，例如 `terms` 查詢會從另一個索引中的文件擷取其詞彙。若要進一步了解 OpenSearch 查詢，請參閱 [詞彙層級查詢]({{site.url}}{{site.baseurl}}/query-dsl/term/index/)。

下列角色允許使用者讀取 `movies` 文件，其中 `genres` 欄位包含該使用者在 `user-acl` 索引中之文件的 `allowed_genres` 欄位所儲存的其中一個值。使用者在 `user-acl` 中的文件 ID 即為使用者名稱：

```json
PUT _plugins/_security/api/roles/genre_acl
{
  "index_permissions": [{
    "index_patterns": [
      "movies"
    ],
    "dls": "{\"terms\": {\"genres\": {\"index\": \"user-acl\", \"id\": \"${user.name}\", \"path\": \"allowed_genres\"}}}",
    "allowed_actions": [
      "read"
    ]
  }]
}
```

Security 外掛程式會以兩種模式之一評估 DLS，並在執行階段根據 DLS 查詢是否包含 TLQ 自動選擇模式。下表說明這些評估模式。

| 評估模式 | 使用時機 | 說明 |
| :--- | :--- | :--- |
| Lucene 層級 DLS | DLS 查詢不包含 TLQ。 | Lucene 層級 DLS 會直接修改 Lucene 查詢與資料結構。這是效率最高的模式，但不允許 DLS 查詢使用某些進階結構，包括 TLQ。 |
| 篩選層級 DLS | DLS 查詢包含 TLQ。 | 在此模式下，OpenSearch 會透過修改所接收的查詢來套用 DLS。這允許在 DLS 查詢中使用詞彙層級查閱查詢，但您只能使用 `get`、`search`、`mget` 與 `msearch` 作業，從受保護的索引擷取資料。此外，此模式會限制跨叢集搜尋。 |

## DLS 與多個角色

OpenSearch 會使用邏輯 `OR` 運算子結合所有 DLS 查詢。不過，當使用 DLS 的角色與另一個未使用 DLS 的安全性角色結合時，查詢結果會經過篩選，只顯示符合第一個角色之 DLS 的文件。當 `plugins.security.dfm_empty_overrides_all` 為 `true` 時，只要沒有 DLS 的角色之任一索引權限適用於該索引，即使那些權限不包含讀取存取（例如只在該索引上授予 `write` 或 `indices:monitor/*` 權限的角色），沒有 DLS 的角色也會移除 DLS 限制。

### DLS 與寫入權限

請確認擁有已設定 DLS 之角色的使用者沒有寫入權限。若加入寫入權限，使用者可以將 DLS 使其無法擷取的文件編製索引，也可以刪除 DLS 對其隱藏的文件。

若要針對在目標索引上套用 DLS、欄位層級安全性或欄位遮罩的使用者，拒絕所有文件寫入作業（例如索引與刪除作業），請將 `plugins.security.dls.write_blocked` 設為 `true`。此設定預設為 `false`。您可以在 `opensearch.yml` 中設定，或使用 [Cluster Settings API]({{site.url}}{{site.baseurl}}/api-reference/cluster-api/cluster-settings/) 動態更新：

```json
PUT _cluster/settings
{
  "persistent": {
    "plugins.security.dls.write_blocked": true
  }
}
```
{% include copy-curl.html %}

### 何時啟用 `plugins.security.dfm_empty_overrides_all`

是否啟用 `plugins.security.dfm_empty_overrides_all` 設定，取決於您是否要在沒有 DLS 的情況下限制使用者對文件的存取。

若要確保存取不受限制，您可以在 `opensearch.yml` 中設定下列組態：

```yml
plugins.security.dfm_empty_overrides_all: true
```
{% include copy.html %}

下列範例顯示，當使用者同時對應到具有 DLS 的角色與沒有 DLS 的角色時，該使用者擁有的存取層級。這些範例可協助您決定何時啟用 `plugins.security.dfm_empty_overrides_all` 設定。

第一個範例說明，若您需要特定使用者即使屬於存取受限的較大群組，仍能不受限制地存取文件，啟用 `plugins.security.dfm_empty_overrides_all` 會有幫助。角色 A 授予廣大的使用者群組，並包含 DLS 以限制對特定文件的存取，如下列權限集所示：

```json
{
  "index_permissions": [
    {
      "index_patterns": ["example-index"],
      "dls": "[.. some DLS here ..]",
      "allowed_actions": ["indices:data/read/search"]
    }
  ]
}
```

角色 B 專門授予特定使用者（例如管理員），且不包含 DLS，如下列權限集所示：

```json
{
  "index_permissions" : [
    {
      "index_patterns" : ["*"],
      "allowed_actions" : ["indices:data/read/search"]
    }
  ]
}
```

將 `plugins.security.dfm_empty_overrides_all` 設為 `true`，可確保獲派角色 B 的管理員能夠覆寫角色 A 所施加的任何 DLS 限制。這讓特定的角色 B 使用者能夠存取所有文件，不受角色 A 之 DLS 限制所套用的限制影響。

第二個範例使用相同的角色 A，並搭配一個不使用 DLS、且只授予搜尋範本存取權限的角色 B：

```json
{
  "index_permissions" : [
    {
      "index_patterns" : [ "*" ],
      "allowed_actions" : [ "indices:data/read/search/template" ]
    }
  ]
}
```

當使用者同時擁有角色 A 與角色 B 的權限時，即使角色 B 不使用 DLS，查詢結果仍會依據角色 A 的 DLS 進行篩選。DLS 設定會予以保留，傳回的存取也會受到適當限制。

當使用者同時獲派角色 A 與角色 B，且已啟用 `plugins.security.dfm_empty_overrides_all` 設定時，角色 B 的權限會覆寫角色 A 的限制，讓該使用者能夠存取所有文件。這可確保沒有 DLS 的角色在搜尋查詢回應中優先適用。

## 更新文件

當欄位層級安全性、文件層級安全性或欄位遮罩作用中時，Security 外掛程式會拒絕更新作業 (`POST <index>/_update/<id>`)，包括大量請求中的更新作業。這同時適用於文件的部分更新，以及透過指令碼進行的更新。若要更新文件，請使用索引作業 (`PUT <index>/_doc/<id>`)。
