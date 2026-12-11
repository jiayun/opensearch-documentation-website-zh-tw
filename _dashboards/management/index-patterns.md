---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "索引模式"
parent: Connecting data sources
nav_order: 10
---

# 索引模式

_索引模式_ (index pattern) 會參照一或多個索引、資料串流或索引別名。例如，索引模式可以比對單日的記錄檔索引，也可以比對您所有的記錄檔索引。

幾乎所有會查詢或顯示資料的 OpenSearch Dashboards 應用程式（包括 Discover、Visualize 與 Dashboards）都需要索引模式，因此在您將資料編製索引後，建立索引模式通常是第一個步驟。索引模式會定義要從哪些索引擷取資料，以及欄位的格式化方式。如果您將資料儲存在多個索引中，您的視覺化會從所有符合索引模式的索引擷取資料。

## 先決條件

您必須先將資料編製索引，才能建立索引模式。若要了解如何在 OpenSearch 中將資料編製索引，請參閱[管理索引]({{site.url}}{{site.baseurl}}/im-plugin/)。

若要在使用 Security 外掛程式的叢集中建立或修改索引模式，您的角色必須具備下列權限：

- `kibana_user` 角色（或同等角色），此角色會授予 OpenSearch Dashboards 的存取權。
- 針對索引模式所比對之索引的 `read` 索引權限。OpenSearch Dashboards 會使用此權限列出相符的索引並擷取其欄位。如需詳細資訊，請參閱[索引層級動作群組]({{site.url}}{{site.baseurl}}/security/access-control/default-action-groups/#index-level-action-groups)。
- 如果已啟用多租用戶，則需要您要在其中建立索引模式之租用戶的 `kibana_all_write` 租用戶權限。具有 `kibana_all_read` 租用戶權限的角色可以檢視該租用戶的索引模式，但無法建立或修改索引模式。如需詳細資訊，請參閱[授予角色租用戶存取權]({{site.url}}{{site.baseurl}}/security/multi-tenancy/multi-tenancy-config/#give-roles-access-to-tenants)。

如需 `kibana_user` 角色的詳細資訊，請參閱[預先定義的角色]({{site.url}}{{site.baseurl}}/security/access-control/users-roles/#predefined-roles)。如果您沒有這些權限，請聯絡您的管理員。

## 建立索引模式

如果您已新增範例資料，您就已有可用來分析該資料的索引模式。若要為您自己的資料建立索引模式，請依照下列步驟操作。

### 步驟 1：定義索引模式

1. 選取 {::nomarkdown}<img src="{{site.url}}{{site.baseurl}}/images/icons/menu-icon.png" class="inline-icon" alt="menu icon"/>{:/}（選單）圖示，然後前往 **Management** > **Dashboards Management** > **Index patterns**。
2. 選取 **Create index pattern**。
3. 在 **Index pattern name** 欄位中，輸入索引模式的名稱。當您開始輸入時，OpenSearch Dashboards 會在名稱結尾加上萬用字元（`*`），讓模式可以比對多個索引。符合該模式的索引、資料串流與別名會列在該欄位下方。若要排除部分相符的索引，請參閱[從索引模式中排除索引](#excluding-indexes-from-an-index-pattern)。
4. （選用）在 **Display name** 欄位中，輸入 OpenSearch Dashboards 要為此索引模式顯示的名稱。如果您將此欄位留空，OpenSearch Dashboards 會顯示索引模式名稱。
5. （選用）若要比對系統索引與隱藏索引，請開啟 **Include system and hidden indices**。
6. 選取 **Next step**。

下圖顯示索引模式 `security*`，此模式符合三個索引。

![索引模式步驟 1 使用者介面 ]({{site.url}}{{site.baseurl}}/images/dashboards/index-patterns-step1.png){: width="700" }

### 步驟 2：設定各項設定

1. 在 **Time field** 清單中，選取要用於時間篩選的日期欄位，例如 `@timestamp`。此清單包含相符索引中的日期欄位，因此如果您的索引沒有 `@timestamp` 欄位，請選取其他日期欄位，例如事件或訂單發生的時間。[時間篩選器]({{site.url}}{{site.baseurl}}/dashboards/discover/time-filter/)只會套用至此欄位。如果您的索引不包含日期欄位，或您不想依時間篩選，請選取 **I don't want to use the time filter**。OpenSearch Dashboards 接著會傳回相符索引中的所有資料。建立索引模式後，您就無法變更時間欄位。

2. （選用）若要為索引模式指派您自己的 ID，請選取 **Show advanced settings**，並在 **Custom index pattern ID** 欄位中輸入 ID。如果您將此欄位留空，OpenSearch Dashboards 會產生唯一的 ID。

3. 選取 **Create index pattern**。下圖顯示此步驟。

    ![索引模式步驟 2 使用者介面 ]({{site.url}}{{site.baseurl}}/images/dashboards/index-pattern-step2.png){: width="700" }

建立索引模式後，OpenSearch Dashboards 會開啟索引模式頁面，其中列出相符索引中的欄位及其資料類型與屬性，如下圖所示。

![索引模式表格使用者介面 ]({{site.url}}{{site.baseurl}}/images/dashboards/index-pattern-table.png){: width="700" }

## 從索引模式中排除索引

若要排除符合萬用字元的索引，請在索引模式名稱中加上逗號，後面接著減號（`-`）以及要排除的索引。例如，`logs-*,-logs-archive*` 索引模式會比對所有以 `logs-` 開頭的索引，但以 `logs-archive` 開頭的索引除外。

**Index pattern name** 欄位下方的相符索引清單不會包含已排除的索引，因此您可以在建立索引模式之前確認排除設定。

## 管理索引模式

若要管理現有的索引模式，請選取 {::nomarkdown}<img src="{{site.url}}{{site.baseurl}}/images/icons/menu-icon.png" class="inline-icon" alt="menu icon"/>{:/}（選單）圖示，前往 **Management** > **Dashboards Management** > **Index patterns**，然後選取該索引模式。

### 變更相符的索引

您無法編輯索引模式的名稱，因此無法變更其比對的索引。若要從索引模式中移除索引，請刪除該索引模式，並建立一個[排除這些索引](#excluding-indexes-from-an-index-pattern)的新索引模式。

視覺化、儀表板與已儲存的搜尋會依 ID 參照索引模式。若要在現有的視覺化、儀表板與已儲存的搜尋中使用新的索引模式，請在[設定各項設定](#step-2-configure-the-settings)時，於 **Custom index pattern ID** 欄位中為其指派與已刪除索引模式相同的 ID。索引模式的 ID 是其頁面 URL 中 `/patterns/` 之後的最後一部分。

### 刪除索引模式

若要刪除索引模式，請依照下列步驟操作：

1. 在索引模式頁面上，選取 {::nomarkdown}<img src="{{site.url}}{{site.baseurl}}/images/icons/trash-icon.png" class="inline-icon" alt="trash icon"/>{:/}（垃圾桶）圖示。
2. 在 **Delete index pattern?** 對話方塊中，選取 **Delete**。

刪除索引模式不會刪除其比對的索引或資料。使用已刪除索引模式的視覺化與已儲存的搜尋將無法開啟，直到您建立具有相同 ID 的索引模式為止。如需詳細資訊，請參閱[變更相符的索引](#changing-the-matched-indexes)。

若要一次刪除多個索引模式，請依照下列步驟操作：

1. 前往 **Management** > **Dashboards Management** > **Saved objects**。
2. 從 **Type** 清單中，選取 **index-pattern**。
3. 選取您要刪除之索引模式旁的核取方塊，然後選取 **Delete**。
4. 在 **Delete assets** 對話方塊中，檢閱清單並選取 **Delete**。

## 最佳實務

建立索引模式時，請考慮下列最佳實務：

- 讓您的索引模式具體明確。比對以特定前置詞（例如 `my-index-*`）開頭之所有索引的索引模式，會比比對所有索引的索引模式更容易查詢與分析。
- 謹慎使用萬用字元。萬用字元適合用來比對多個索引，但範圍過廣的萬用字元會讓您的索引模式更難管理。
- 測試您的索引模式。在步驟 1 中，檢查相符來源的清單，確保索引模式比對到正確的索引。

## 後續步驟

- [透過視覺效果了解您的資料]({{site.url}}{{site.baseurl}}/dashboards/visualize/visualize-app/)。
- [深入探索您的資料]({{site.url}}{{site.baseurl}}/dashboards/discover/index-discover/)。
