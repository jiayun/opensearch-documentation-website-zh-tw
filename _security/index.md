---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "關於安全性"
nav_order: 1
has_children: false
has_toc: false
nav_exclude: true
permalink: /security/
redirect_from:
  - /security-plugin/
  - /security-plugin/index/
  - /security/index/
  - /troubleshoot/
  - /troubleshoot/index/
---

# OpenSearch 中的安全性

OpenSearch 中的安全性以四項共同運作的主要功能為基礎，用來保護資料並追蹤叢集內的活動。這四項功能分別是：

* 加密。
* 驗證。
* 存取控制。
* 稽核記錄與法規遵循。

搭配使用時，這些功能會將敏感資料置於多層防禦之後，並在 OpenSearch 資料結構的不同層級授予或限制對資料的存取，藉此有效保護敏感資料。大多數實作會組合這些功能的選項，以滿足特定的安全性需求。

## 功能概覽

下列主題概述定義 OpenSearch 安全性的各項功能。

### 加密

加密通常同時處理靜態資料與傳輸中資料的保護。OpenSearch Security 負責管理傳輸中的加密。

在傳輸過程中，Security 會加密往返叢集以及在叢集內部移動的資料。OpenSearch 使用 TLS 通訊協定，同時涵蓋用戶端到節點的加密（REST 層）與節點到節點的加密（傳輸層）。這組傳輸中加密有助於確保對 OpenSearch 的請求，以及不同節點之間的資料移動，都不會遭到竄改。

您可以在[設定 TLS 憑證]({{site.url}}{{site.baseurl}}/security/configuration/tls/)一節進一步了解如何設定 TLS。

另一方面，靜態加密會保護儲存在叢集中的資料，包括索引、記錄檔、置換檔案、自動快照，以及應用程式目錄中的所有資料。此類加密由每個 OpenSearch 節點上的作業系統管理。若要在大多數 Linux 發行版中啟用靜態加密，請使用 `cryptsetup` 命令：

```bash
cryptsetup luksFormat --key-file <key> <partition>
```
{% include copy.html %}

如需此命令的完整文件，請參閱 [cryptsetup(8) — Linux 手冊頁](https://man7.org/linux/man-pages/man8/cryptsetup.8.html)。

### 驗證

驗證用來確認使用者身分，做法是依據後端組態核對終端使用者的認證資訊。這些認證資訊可以是簡單的名稱與密碼、JSON Web Token (JWT)，或 TLS 憑證。驗證網域從使用者的請求中擷取這些認證資訊之後，即可對照驗證後端檢查其有效性。

用於驗證的後端可以是 OpenSearch 內建的內部使用者資料庫（用於儲存使用者與角色組態以及雜湊後的密碼），也可以是多種業界標準身分識別通訊協定之一，例如 LDAP、Active Directory、SAML 或 OpenID Connect。常見的做法是將一種以上的驗證方法串接在一起。例如，可能先使用 HTTP 基本驗證，再接上指定 LDAP 通訊協定的後端組態。請參閱[設定 Security 後端]({{site.url}}{{site.baseurl}}/security/configuration/configuration/)一節，進一步了解如何設定後端。

### 存取控制

存取控制（或授權）通常是選擇性地將權限指派給使用者，讓他們能執行特定工作，例如清除特定索引的快取，或為叢集建立快照。不過，OpenSearch 不會直接把個別權限指派給使用者，而是先把這些權限指派給角色，再將角色對應到使用者。如需進一步了解如何設定這些關係，請參閱[使用者與角色]({{site.url}}{{site.baseurl}}/security/access-control/users-roles/)。因此，角色定義使用者可以執行的動作，包括可以讀取的資料、可以修改的叢集設定、可以寫入的索引等等。角色可供多位使用者重複使用，一位使用者也能擁有多個角色。

OpenSearch 存取控制的另一項顯著特性，是能依逐漸提高的精細度層級指派使用者存取權。精細存取控制 (FGAC) 表示角色不僅能在叢集層級控制使用者的權限，也能在索引層級、文件層級，甚至欄位層級控制權限。例如，某個角色可以讓使用者取得某些叢集層級權限，同時阻止該使用者存取特定的一組索引。同樣地，該角色可以授予某些類型文件的存取權而不授予其他類型，甚至可以包含文件內特定欄位的存取權，並排除其他敏感欄位。欄位遮罩進一步延伸 FGAC，提供遮罩特定類型資料的選項，例如一份電子郵件清單；這些資料仍可進行彙總，但不會讓該角色檢視。

如需進一步了解此功能，請參閱安全性文件的[存取控制]({{site.url}}{{site.baseurl}}/security/access-control/index/)一節。

### 稽核記錄與法規遵循

最後，稽核記錄與法規遵循是指可用來追蹤並分析叢集內活動的機制。這在資料外洩（未經授權的存取）之後，或資料遭受非預期暴露時很重要，例如資料留在未受保護的位置而處於易受攻擊狀態。不過，稽核記錄在評估叢集承受的過度負載，或調查特定工作的趨勢時，同樣是很有價值的工具。此功能可讓您檢視叢集中任何位置所做的變更，並追蹤各種存取模式與 API 請求，不論這些請求有效或無效。

OpenSearch 封存記錄的方式可在多種詳細程度上設定，而且這些記錄檔的存放位置也有多種選項。法規遵循功能也會確保在需要進行法規遵循稽核時，所有資料都可供使用。在此情況下，可以將記錄自動化，使其聚焦於與那些法規遵循要求特別相關的資料。

請參閱安全性文件的[稽核記錄檔]({{site.url}}{{site.baseurl}}/security/audit-logs/index/)一節，進一步了解此功能。

## 其他功能

OpenSearch 還包含其他能補強安全性基礎架構的功能。

### Dashboards 多租用戶

其中一項功能是 OpenSearch Dashboards 多租用戶。租用戶是包含視覺化、索引模式及其他 Dashboards 物件的工作區。多租用戶可讓 Dashboards 的使用者共用租用戶，並使用 OpenSearch 角色來管理對租用戶的存取，以及安全地將租用戶提供給其他人。
如需建立租用戶的詳細資訊，請參閱 [OpenSearch Dashboards 多租用戶]({{site.url}}{{site.baseurl}}/security/multi-tenancy/tenant-index/)。

### 跨叢集搜尋

另一項重要功能是跨叢集搜尋。此功能讓使用者能夠從叢集中的一個節點，對已設定為協調此類搜尋的其他叢集執行搜尋。與其他功能相同，跨叢集搜尋由 OpenSearch 存取控制基礎架構支援，該基礎架構會定義使用者使用此功能時所擁有的權限。
如需進一步了解，請參閱[跨叢集搜尋]({{site.url}}{{site.baseurl}}/search-plugins/cross-cluster-search/)。

## 後續步驟

- 若要開始使用 OpenSearch 安全性，請閱讀[入門指南]({{site.url}}{{site.baseurl}}/security/getting-started/)。

- 若要取得實務建議，請遵循[OpenSearch 安全性最佳做法]({{site.url}}{{site.baseurl}}/security/configuration/best-practices/)，其中包含 10 項關鍵考量。

- 若要在您的 OpenSearch 實作中設定安全性，請使用[安全性組態概觀]({{site.url}}{{site.baseurl}}/security/configuration/index/)，以取得逐步指示，以及您環境可用的自訂選項連結。