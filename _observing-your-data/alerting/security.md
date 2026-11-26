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

如果您搭配警示功能使用 Security 外掛程式，您可能會希望限制特定使用者只能執行特定動作。例如，您可能希望部分使用者只能檢視並確認警示，而其他使用者則可修改監視器與目的地。

若要使用資源共用來控制對個別監視器與工作流程的存取，請參閱[警示資源存取控制]({{site.url}}{{site.baseurl}}/observing-your-data/alerting/alerting-access-control/)。

## 基本權限

Security 外掛程式有三個內建角色，涵蓋大多數的警示使用案例：`alerting_read_access`、`alerting_ack_alerts` 與 `alerting_full_access`。如需各角色的說明，請參閱[預先定義的角色]({{site.url}}{{site.baseurl}}/security/access-control/users-roles#predefined-roles)。

如果這些角色不符合您的需求，您可以混合搭配個別的警示[權限]({{site.url}}{{site.baseurl}}/security/access-control/permissions/)，以符合您的使用案例。每個動作皆對應至 REST API 中的一項操作。例如，`cluster:admin/opendistro/alerting/monitor/delete` 權限可讓您刪除監視器。

## 監視器如何存取資料

監視器會以建立或最後修改該監視器的使用者權限來執行。例如，假設有一位在連鎖零售店工作的使用者 `jdoe`。`jdoe` 具有兩個角色。這兩個角色結合起來，允許對三個索引進行讀取存取：`store1-returns`、`store2-returns` 與 `store3-returns`。

`jdoe` 建立了一個監視器，只要這三個索引的退貨總數超過每小時 40 筆，就會傳送電子郵件給管理層。

之後，使用者 `psantos` 想要編輯該監視器，將其改為每兩小時執行一次，但 `psantos` 僅有權存取 `store1-returns`。若要進行這項變更，`psantos` 有兩個選項：

- 更新監視器，使其僅檢查 `store1-returns`。
- 向管理員要求另外兩個索引的讀取存取權。

完成變更後，監視器現在會以與 `psantos` 相同的權限執行，包括任何[文件層級安全性]({{site.url}}{{site.baseurl}}/security/access-control/document-level-security/)查詢、[排除欄位]({{site.url}}{{site.baseurl}}/security/access-control/field-level-security/)與[遮罩欄位]({{site.url}}{{site.baseurl}}/security/access-control/field-masking/)。如果您使用擷取查詢來定義監視器，請使用 **Run** 按鈕，以確保回應包含您所需的欄位。

監視器一旦建立，即使建立該監視器的使用者權限遭移除，OpenSearch 仍會繼續執行該監視器。只有具備正確叢集權限的使用者，才能手動停用或刪除監視器以停止其執行：

- 停用監視器：`cluster:admin/opendistro/alerting/monitor/write`
- 刪除監視器：`cluster:admin/opendistro/alerting/monitor/delete`

如果您的監視器觸發條件已設定通知，無論目的地類型為何，OpenSearch 都會繼續傳送通知。若要停止通知，使用者必須在觸發條件的動作中手動將其刪除。

### 關於警示與細粒度存取控制的注意事項

當觸發條件產生警示時，監視器組態、警示本身，以及傳送至頻道的任何通知，都可能包含描述受查詢索引的詮釋資料。根據設計，警示功能必須擷取資料，並將其作為詮釋資料儲存在索引之外。[文件層級安全性]({{site.url}}{{site.baseurl}}/security/access-control/document-level-security/)（DLS）與[欄位層級安全性]({{site.url}}{{site.baseurl}}/security/access-control/field-level-security/)（FLS）存取控制旨在保護索引中的資料。但資料一旦作為詮釋資料儲存在索引之外，有權存取監視器組態、警示及其通知的使用者，就能檢視此詮釋資料，並可能推斷出索引中資料的內容與品質，而這些資訊原本會由 DLS 與 FLS 存取控制加以隱藏。

為了降低非預期使用者檢視到可能描述索引之詮釋資料的機率，我們建議管理員啟用角色型存取控制，並在為目標使用者群組指派權限時留意這類設計因素。如需詳細資訊，請參閱[依後端角色限制存取](#advanced-limit-access-by-backend-role)。

## （進階）依後端角色限制存取

預設情況下，警示功能沒有所有權的概念。例如，如果您具備 `cluster:admin/opensearch/alerting/monitor/write` 權限，無論監視器是否由您建立，您都可以編輯*所有*監視器。如果是由少數受信任的使用者管理您的監視器與目的地，這種缺乏所有權的機制通常不成問題。較大型的組織則可能需要依後端角色來區隔存取權。

首先，請確保您的使用者具備適當的[後端角色]({{site.url}}{{site.baseurl}}/security/access-control/index/)。後端角色通常來自 [LDAP 伺服器]({{site.url}}{{site.baseurl}}/security/configuration/ldap/)或 [SAML 提供者]({{site.url}}{{site.baseurl}}/security/configuration/saml/)。不過，如果您使用的是內部使用者資料庫，則可使用 REST API，透過建立使用者操作手動新增這些角色。若要在建立使用者請求中新增後端角色，請遵循 Security 外掛程式 API 文件中的[建立使用者]({{site.url}}{{site.baseurl}}/security/api/users/create-user/)說明。

接著，啟用下列設定：

```json
PUT _cluster/settings
{
  "transient": {
    "plugins.alerting.filter_by_backend_roles": "true"
  }
}
```

現在，當使用者在 OpenSearch Dashboards 中檢視警示資源（或進行 REST API 呼叫）時，只會看到由與其共用*至少一個*後端角色的使用者所建立的監視器與目的地。例如，假設有三位皆具備警示完整存取權的使用者：`jdoe`、`jroe` 與 `psantos`。

`jdoe` 與 `jroe` 在工作中屬於同一個團隊，且皆具備 `analyst` 後端角色。`psantos` 則具備 `human-resources` 後端角色。

如果 `jdoe` 建立了一個監視器，`jroe` 可以檢視並修改它，但 `psantos` 則不行。如果該監視器產生了警示，情況也是如此：`jroe` 可以檢視並確認該警示，但 `psantos` 則不行。如果 `psantos` 建立了一個目的地，`jdoe` 與 `jroe` 將無法檢視或修改它。

### 設定後端角色存取

`plugins.alerting.filter_by_backend_roles_access_strategy` 設定會控制如何比較使用者的後端角色與監視器關聯的後端角色，以決定使用者是否能存取該監視器。

此設定支援下列值：

- `intersect`（預設）-- 如果使用者與建立通知物件的使用者共用至少一個後端角色，即可存取該物件。
- `exact` -- 如果使用者具備與建立通知物件的使用者完全相同（且無額外）的後端角色，即可存取該物件。
- `all` -- 如果使用者的後端角色包含建立通知物件之使用者的所有後端角色，即可存取該物件。

下列範例使用關聯至 `analyst` 與 `human-resources` 後端角色的監視器，以及四位具備不同後端角色的使用者：

- 使用者 `jdoe` 具備後端角色 `analyst`。
- 使用者 `jroe` 具備後端角色 `analyst` 與 `supervisor`。
- 使用者 `psantos` 具備後端角色 `analyst` 與 `human-resources`。
- 使用者 `bwayne` 具備後端角色 `analyst`、`human-resources` 與 `batman`。

下表顯示在各個設定值下，每位使用者是否能存取該監視器。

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

當您使用 Alerting API 建立或更新監視器時，可以指定角色型存取控制（RBAC）後端角色。

在建立監視器的情境中，請遵循下列準則來指定角色：

使用者類型 | 使用者是否指定角色（是／否） | 如何使用 RBAC 角色
:--- | :--- | :---
管理員使用者 | 是 | 使用所有指定的後端角色與監視器建立關聯。
一般使用者 | 是 | 從使用者有權使用的後端角色清單中，使用所有指定的後端角色與監視器建立關聯。
一般使用者 | 否 | 複製使用者的後端角色，並將其與監視器建立關聯。

在更新監視器的情境中，請遵循下列準則來指定角色：

使用者類型 | 使用者是否指定角色（是／否） | 如何使用 RBAC 角色
:--- | :--- | :---
管理員使用者 | 是 | 移除與監視器關聯的所有後端角色，然後將所有指定的後端角色與監視器建立關聯。
一般使用者 | 是 | 移除與監視器關聯且使用者有權存取但未指定的後端角色。接著，從使用者有權使用的後端角色清單中，將所有其他指定的後端角色新增至監視器。
一般使用者 | 否 | 不更新監視器上的後端角色。

- 對於管理員使用者而言，空清單等同於移除使用者擁有的所有權限。如果非管理員使用者傳入空清單，將會擲回例外狀況，因為非管理員使用者不允許執行此操作。
- 如果使用者嘗試關聯其無權使用的角色，將會擲回例外狀況。
{: .note }

若要建立 RBAC 角色，請遵循 Security 外掛程式 API 文件中的說明來[建立角色]({{site.url}}{{site.baseurl}}/security/api/roles/create-role/)。

### 建立具有 RBAC 角色的監視器

當您使用 Alerting API 建立監視器時，可以在請求本文底部指定 RBAC 角色。請使用 `rbac_roles` 參數。

下列範例顯示由 RBAC 參數指定的 RBAC 角色：

```json
...
  "rbac_roles": ["role1", "role2"]
}
```

如需完整的請求範例，請參閱[建立查詢層級監視器]({{site.url}}{{site.baseurl}}/observing-your-data/alerting/api/#create-a-query-level-monitor)。
