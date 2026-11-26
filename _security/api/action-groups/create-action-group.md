---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "建立或更新動作群組"
parent: Action group APIs
grand_parent: Security APIs
nav_order: 10
---

# 建立或更新動作群組 API
**1.0 版推出**
{: .label .label-purple }

建立或取代一個或多個動作群組。每個提供的動作群組定義都會完整取代既有定義。如需指定多個動作群組的相關資訊，請參閱 [建立或更新多個動作群組](#creating-or-updating-multiple-action-groups)。若要更新動作群組的個別屬性，請使用 [Patch Action Groups API]({{site.url}}{{site.baseurl}}/security/api/action-groups/patch-action-groups/)。

## 端點

```json
PUT /_plugins/_security/api/actiongroups
PUT /_plugins/_security/api/actiongroups/{action_group}
```

## 路徑參數

下表列出可用的路徑參數。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `action_group` | 字串 | 要建立或取代的動作群組名稱。選用。 |

## 請求本文欄位

請求本文為必要項目。當您指定動作群組名稱時，本文是包含下列欄位的 JSON 物件。

| 欄位 | 資料類型 | 說明 | 必要 |
| :--- | :--- | :--- | :--- |
| `allowed_actions` | 字串陣列 | 此動作群組允許的動作。指定個別動作（例如 `indices:data/write/index`）或其他動作群組的名稱。 | 是 |
| `type` | 字串 | 動作群組的範圍。有效值為 `cluster`、`index` 與 `kibana`。若省略，此動作群組可用於任何層級。 | 否 |
| `description` | 字串 | 動作群組的說明。 | 否 |
| `hidden` | 布林值 | 動作群組是否對 API 與 OpenSearch Dashboards 隱藏。預設為 `false`。 | 否 |
| `reserved` | 布林值 | 動作群組是否為唯讀且無法修改。預設為 `false`。 | 否 |

## 範例請求：建立一個動作群組

```json
PUT _plugins/_security/api/actiongroups/custom_action_group
{
  "allowed_actions": [
    "indices:data/write/index*",
    "indices:data/write/update*",
    "indices:admin/mapping/put",
    "indices:data/write/bulk*",
    "read",
    "write"
  ]
}
```
{% include copy-curl.html security=true %}

## 範例回應

成功的請求對新的動作群組會傳回 HTTP 狀態 `201`，對已取代的動作群組則傳回 `200`：

```json
{
  "status": "CREATED",
  "message": "'custom_action_group' created."
}
```

## 建立或更新多個動作群組
**3.10 版推出**
{: .label .label-purple }

若要在單一請求中建立或取代多個動作群組，請從路徑中省略動作群組名稱。請求本文是非空的 JSON 物件，其中每個索引鍵都是動作群組名稱，每個值都是包含 [請求本文欄位](#request-body-fields) 中欄位的動作群組定義。未包含在請求中的動作群組維持不變。

若動作群組名稱或定義無效，或不允許變更，則請求中的動作群組都不會寫入。請求中的每個動作群組都受到與單一動作群組請求相同的權限與限制。這些限制包括修改保留或隱藏的動作群組、以既有角色的名稱命名動作群組、在動作群組自身的 `allowed_actions` 中列出該動作群組，以及建立包含 REST API 管理員權限的動作群組。如需 API 存取需求，請參閱 [安全性 REST API 權限]({{site.url}}{{site.baseurl}}/security/access-control/api/)。

動作群組可以在 `allowed_actions` 中以任意順序列出其他動作群組，包括在同一請求中定義的動作群組。參照會在評估權限時解析，因此被參照的動作群組在驗證請求時不必已經存在。

單一請求中的動作群組數量受 `plugins.security.restapi.bulk_max_entries` 叢集設定限制。預設為 `1000`。如需詳細資訊，請參閱 [安全性設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/security-settings/#rest-management-api-settings)。

### 範例請求：建立多個動作群組

下列請求會建立或取代兩個動作群組。第二個動作群組會參照第一個：

```json
PUT /_plugins/_security/api/actiongroups
{
  "movies_read": {
    "allowed_actions": [
      "indices:data/read/search*",
      "indices:data/read/get*"
    ],
    "type": "index"
  },
  "movies_write": {
    "allowed_actions": [
      "movies_read",
      "indices:data/write/index*",
      "indices:data/write/update*"
    ],
    "type": "index"
  }
}
```
{% include copy-curl.html security=true %}

### 範例回應

成功的請求會傳回 HTTP 狀態 `200`，所有提供的動作群組皆為新建時亦然：

```json
{
  "status": "OK",
  "message": "Resources updated."
}
```
