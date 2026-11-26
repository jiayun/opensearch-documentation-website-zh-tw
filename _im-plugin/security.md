---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "索引管理安全性"
nav_order: 90
has_children: false
---

# 索引管理安全性

搭配索引管理使用 Security 外掛程式，可讓您將非管理員使用者限制為只能執行特定動作。例如，您可能想將安全性設定為讓某一組使用者只能讀取 ISM 政策，而其他使用者則可以建立、刪除或變更政策。

所有索引管理資料都以系統索引的形式受到保護，只有超級管理員或持有傳輸層安全性 (TLS) 憑證的管理員才能存取系統索引。如需詳細資訊，請參閱[系統索引]({{site.url}}{{site.baseurl}}/security/configuration/system-indices/)。

## 基本權限

Security 外掛程式內建一個提供索引管理完整存取權的角色：`index_management_full_access`。如需此角色權限的說明，請參閱[預先定義的角色]({{site.url}}{{site.baseurl}}/security/access-control/users-roles#predefined-roles)。

啟用安全性後，使用者不僅需要正確的索引管理權限，還需要對相關索引執行動作的權限。例如，如果使用者想使用 REST API 將執行彙總工作的政策附加到名為 `system-logs` 的索引，則需要附加政策及執行彙總工作的權限，以及 `system-logs` 的存取權。

最後，使用者還需要具備目標索引的 `indices:admin/opensearch/ism/managedindex` 權限，才能使用下列 [ISM API]({{site.url}}{{site.baseurl}}/im-plugin/ism/api/)：新增政策、從索引移除政策、更新受管理索引的政策、重試失敗的索引，以及說明索引。如果使用者對任何目標索引缺少此權限，移除、更新及重試操作就會失敗。新增政策及說明索引操作則會略過使用者缺少此權限的索引。

## （進階）依後端角色限制存取

您可以使用後端角色，為索引管理政策與動作設定精細的存取控制。例如，組織中不同部門的使用者可能會依據其被指派的角色與權限，檢視不同的政策。

首先，請確認您的使用者擁有適當的[後端角色]({{site.url}}{{site.baseurl}}/security/access-control/index/)。後端角色通常來自 [LDAP 伺服器]({{site.url}}{{site.baseurl}}/security/configuration/ldap/)或 [SAML 提供者]({{site.url}}{{site.baseurl}}/security/configuration/saml/)。不過，如果您使用內部使用者資料庫，則可以使用 REST API [手動新增後端角色]({{site.url}}{{site.baseurl}}/security/api/users/create-user/)。

使用 REST API 啟用下列設定：

```json
PUT _cluster/settings
{
  "transient": {
    "plugins.index_management.filter_by_backend_roles": "true"
  }
}
```
{% include copy-curl.html %}

請僅在已啟用 Security 外掛程式的叢集上啟用此設定。在已停用安全性的叢集上，系統會接受此設定，但之後每個索引管理寫入請求都會失敗並傳回 `403 Filter by user backend roles in IndexManagement is not supported with security disabled`。
{: .warning}

啟用安全性後，只有至少共用一個後端角色的使用者，才能查看及執行與其角色相關的政策與動作。

例如，假設有三位使用者：`John` 和 `Jill` 擁有後端角色 `helpdesk_staff`，而 `Jane` 擁有後端角色 `phone_operator`。`John` 想建立一個對名為 `airline_data` 的索引執行彙總工作的政策，因此 `John` 需要一個具備下列權限的後端角色：存取該索引、建立相關政策及執行相關動作；而 `Jill` 將能存取相同的索引、政策和工作。不過，`Jane` 無法存取或編輯這些資源或動作。
