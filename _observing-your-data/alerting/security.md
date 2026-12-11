---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "警示安全性"
nav_order: 40
parent: Alerting
has_children: false
redirect_from:
  - /monitoring-plugins/alerting/security/
---

# 警示安全性

若您將 Security 外掛程式與警示功能搭配使用，可能會想將特定使用者限制為只能執行特定動作。例如，您可能希望部分使用者只能檢視和確認警示，而其他使用者則可以修改監視器和目的地。

若要使用資源共用來控制對個別監視器和工作流程的存取，請參閱[警示資源存取控制]({{site.url}}{{site.baseurl}}/observing-your-data/alerting/alerting-access-control/)。

## 基本權限

Security 外掛程式有三個內建角色，涵蓋大多數警示使用案例：`alerting_read_access`、`alerting_ack_alerts` 和 `alerting_full_access`。如需各角色的說明，請參閱[預先定義的角色]({{site.url}}{{site.baseurl}}/security/access-control/users-roles#predefined-roles)。

若這些角色不符合您的需求，您可以混搭個別的警示[權限]({{site.url}}{{site.baseurl}}/security/access-control/permissions/)，以符合您的使用案例。每個動作都對應到 REST API 中的一項操作。例如，`cluster:admin/opendistro/alerting/monitor/delete` 權限可讓您刪除監視器。

## 監視器如何存取資料

監視器會以建立或最後修改它的使用者的權限執行。例如，假設使用者 `jdoe` 任職於一家連鎖零售商店。`jdoe` 擁有兩個角色。這兩個角色合起來允許讀取三個索引：`store1-returns`、`store2-returns` 和 `store3-returns`。

`jdoe` 建立了一個監視器，每當三個索引的退貨數量合計每小時超過 40 筆時，就會寄送電子郵件給管理階層。

之後，使用者 `psantos` 想要編輯該監視器，改為每兩小時執行一次，但 `psantos` 只能存取 `store1-returns`。若要進行變更，`psantos` 有兩個選擇：

- 更新監視器，使其只檢查 `store1-returns`。
- 請管理員授予其他兩個索引的讀取權限。

變更完成後，監視器現在會以與 `psantos` 相同的權限執行，包括任何[文件層級安全性]({{site.url}}{{site.baseurl}}/security/access-control/document-level-security/)查詢、[排除的欄位]({{site.url}}{{site.baseurl}}/security/access-control/field-level-security/)和[遮罩的欄位]({{site.url}}{{site.baseurl}}/security/access-control/field-masking/)。若您使用擷取查詢來定義監視器，請使用 **Run** 按鈕確認回應包含您需要的欄位。

監視器建立後，即使建立監視器的使用者權限遭到移除，OpenSearch 仍會繼續執行該監視器。只有具備正確叢集權限的使用者，才能手動停用或刪除監視器以停止其執行：

- 停用監視器：`cluster:admin/opendistro/alerting/monitor/write`
- 刪除監視器：`cluster:admin/opendistro/alerting/monitor/delete`

若您的監視器觸發條件已設定通知，無論目的地類型為何，OpenSearch 都會繼續傳送通知。若要停止通知，使用者必須在觸發條件的動作中手動刪除這些通知。

### 關於警示與精細存取控制的注意事項

當觸發條件產生警示時，監視器組態、警示本身，以及傳送至頻道的任何通知，都可能包含描述所查詢索引的中繼資料。依設計，Alerting 必須擷取資料，並將其以中繼資料的形式儲存在索引之外。[文件層級安全性]({{site.url}}{{site.baseurl}}/security/access-control/document-level-security/)（DLS）和[欄位層級安全性]({{site.url}}{{site.baseurl}}/security/access-control/field-level-security/)（FLS）存取控制旨在保護索引中的資料。但一旦資料以中繼資料的形式儲存在索引之外，能存取監視器組態、警示及其通知的使用者，就能檢視這些中繼資料，並可能推斷出索引中資料的內容與品質，而這些資訊原本會受到 DLS 和 FLS 存取控制的隱藏。

為了降低非預期使用者檢視可能描述索引之中繼資料的機會，我們建議管理員啟用以角色為基礎的存取控制，並在將權限指派給預定的使用者群組時，將這類設計要素納入考量。如需詳細資訊，請參閱[依後端角色限制存取](#advanced-limit-access-by-backend-role)。

## （進階）依後端角色限制存取

根據預設，Alerting 沒有擁有權的概念。例如，若您擁有 `cluster:admin/opensearch/alerting/monitor/write` 權限，就可以編輯*所有*監視器，無論這些監視器是否由您建立。若由少數受信任的使用者管理您的監視器和目的地，這種缺乏擁有權的情況通常不成問題。較大型的組織可能需要依後端角色區隔存取權。

首先，請確認您的使用者擁有適當的[後端角色]({{site.url}}{{site.baseurl}}/security/access-control/index/)。後端角色通常來自 [LDAP 伺服器]({{site.url}}{{site.baseurl}}/security/configuration/ldap/)或 [SAML 提供者]({{site.url}}{{site.baseurl}}/security/configuration/saml/)。不過，若您使用內部使用者資料庫，可以使用 REST API 透過建立使用者操作手動新增後端角色。若要在建立使用者請求中新增後端角色，請依照 Security 外掛程式 API 文件中的[建立使用者]({{site.url}}{{site.baseurl}}/security/api/users/create-user/)說明操作。

接著，啟用下列設定：

```json
PUT _cluster/settings
{
  "transient": {
    "plugins.alerting.filter_by_backend_roles": "true"
  }
}
```

現在，當使用者在 OpenSearch Dashboards 中檢視警示資源（或發出 REST API 呼叫）時，只會看到由與其共用*至少一個*後端角色的使用者所建立的監視器和目的地。例如，假設有三位使用者都擁有警示功能的完整存取權：`jdoe`、`jroe` 和 `psantos`。

`jdoe` 和 `jroe` 在工作上屬於同一個團隊，兩人都擁有 `analyst` 後端角色。`psantos` 擁有 `human-resources` 後端角色。

若 `jdoe` 建立監視器，`jroe` 可以查看和修改它，但 `psantos` 不行。若該監視器產生警示，情況也相同：`jroe` 可以查看和確認該警示，但 `psantos` 不行。若 `psantos` 建立目的地，`jdoe` 和 `jroe` 都無法查看或修改它。

### 設定後端角色存取

`plugins.alerting.filter_by_backend_roles_access_strategy` 設定控制如何將使用者的後端角色與監視器所關聯的後端角色進行比較，以判斷使用者是否可以存取該監視器。

此設定支援下列值：

- `intersect`（預設）-- 若使用者與建立物件的使用者共用至少一個後端角色，即可存取通知物件。
- `exact` -- 若使用者擁有與建立物件的使用者完全相同（沒有額外）的後端角色，即可存取通知物件。
- `all` -- 若使用者的後端角色包含建立物件的使用者的所有後端角色，即可存取通知物件。

下列範例使用一個與 `analyst` 和 `human-resources` 後端角色相關聯的監視器，以及四位擁有不同後端角色的使用者：

- 使用者 `jdoe` 擁有後端角色 `analyst`。
- 使用者 `jroe` 擁有後端角色 `analyst` 和 `supervisor`。
- 使用者 `psantos` 擁有後端角色 `analyst` 和 `human-resources`。
- 使用者 `bwayne` 擁有後端角色 `analyst`、`human-resources` 和 `batman`。

下表顯示在每個設定值下，各使用者是否可以存取該監視器。

| 使用者 | `intersect` | `exact` | `all`
:-- | :-- | :-- | :--
`jdoe` | 有存取權 | 無存取權 | 無存取權
`jroe` | 有存取權 | 無存取權 | 無存取權
`psantos` | 有存取權 | 有存取權 | 有存取權
`bwayne` | 有存取權 | 無存取權 | 有存取權

<!-- ## (Advanced) Limit access by individual

If you only want users to be able to see and modify their own monitors and destinations, duplicate the `alerting_full_access` role and add the following [DLS query]({{site.url}}{{site.baseurl}}/security/access-control/document-level-security/) to it:

```json
{
  "bool": {
    "should": [{
      "match": {
        "monitor.created_by": "${user.name}"
      }
    }, {
      "match": {
        "destination.created_by": "${user.name}"
      }
    }]
  }
}
```

Then, use this new role for all alerting users. -->

### 指定 RBAC 後端角色

使用 Alerting API 建立或更新監視器時，您可以指定以角色為基礎的存取控制（RBAC）後端角色。

在建立監視器的情境中，請依照下列準則指定角色。

使用者類型  | 使用者是否指定角色 (Y/N) | 如何使用 RBAC 角色
:--- | :--- | :---
管理員使用者 | 是 | 使用所有指定的後端角色與監視器建立關聯。
一般使用者 | 是 | 從使用者有權使用的後端角色清單中，使用所有指定的後端角色與監視器建立關聯。
一般使用者 | 否 | 複製使用者的後端角色，並將其與監視器建立關聯。

在更新監視器的情境中，請依照下列準則指定角色。

使用者類型  | 使用者是否指定角色 (Y/N) | 如何使用 RBAC 角色
:--- | :--- | :---
管理員使用者 | 是 | 移除與監視器相關聯的所有後端角色，然後使用所有指定的後端角色與監視器建立關聯。
一般使用者 | 是 | 移除與監視器相關聯、使用者有權存取但未指定的後端角色。然後將使用者有權使用之後端角色清單中所有其他指定的後端角色新增至監視器。
一般使用者 | 否 | 不更新監視器上的後端角色。

- 對於管理員使用者，空白清單視同移除該使用者擁有的所有權限。若非管理員使用者傳入空白清單，將會擲回例外狀況，因為非管理員使用者不允許這麼做。
- 若使用者嘗試關聯其無權使用的角色，將會擲回例外狀況。
{: .note }

若要建立 RBAC 角色，請依照 Security 外掛程式 API 文件中的說明[建立角色]({{site.url}}{{site.baseurl}}/security/api/roles/create-role/)。

### 使用 RBAC 角色建立監視器

使用 Alerting API 建立監視器時，您可以在請求本文的底部指定 RBAC 角色。請使用 `rbac_roles` 參數。

下列範例顯示由 RBAC 參數指定的 RBAC 角色：

```json
...
  "rbac_roles": ["role1", "role2"]
}
```

如需完整的請求範例，請參閱[建立查詢層級監視器]({{site.url}}{{site.baseurl}}/observing-your-data/alerting/api/#create-a-query-level-monitor)。
