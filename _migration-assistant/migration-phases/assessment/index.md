---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "評估"
nav_order: 10
parent: Migration workflows
has_children: false
has_toc: false
permalink: /migration-assistant/migration-phases/assessment/
redirect_from:
  - /migration-assistant/migration-phases/planning-your-migration/
  - /migration-assistant/migration-phases/planning-your-migration/assessing-your-cluster-for-migration/
---

# 遷移評估

在此階段，您將為您的使用案例決定遷移類型。目標是在開始搬移資料之前，找出會影響工作流程組態、切換計畫及應用程式行為的問題。

遷移類型共有三種：

- **簡單** -- 以快照為基礎，從來源到目標執行一次回填。您可以規劃暫停寫入，只需要遷移文件資料與基本中繼資料，且沒有需要轉換的重大變更。操作複雜度最低。
- **分階段** -- 多階段遷移：先遷移中繼資料並進行驗證，再執行回填，並可能分批遷移元件。當您有大量索引、複雜的對應，或有需要轉換或試行驗證的重大變更時，請使用此類型。
- **零停機** -- 在回填的同時使用 Capture and Replay。即時寫入會透過代理伺服器從來源擷取，緩衝於 Kafka 中，並在回填趕上進度後於目標上重新執行。僅在無法接受計畫性停機時才使用此類型。

## 遷移前需回答的問題

請先確認您能回答以下問題：

- 您的來源與目標路徑是否受支援？
- 您能否接受計畫性停機，還是需要 Capture and Replay？
- 來源是否能建立快照，且 Migration Assistant 是否能讀取這些快照？
- 來源與目標將使用何種驗證模型？
- 是否有您已知需要的對應或欄位轉換？
- 哪些元件需要另外手動遷移，例如安全性、ILM 或 ISM、管線或儀表板？

## 重大變更工具

建置工作流程之前，請檢閱您的來源與目標版本之間的重大變更。請使用下方的選取器，篩選出與您的遷移路徑相關的變更。

<link rel="stylesheet" href="{{site.url}}{{site.baseurl}}/migration-assistant/assets/css/breaking-changes-selector.css">

<div class="breaking-changes-selector">
  <h4>尋找您遷移路徑的重大變更清單</h4>
  
  <div>
    <label for="source-version">來源：</label>
    <select id="source-version">
      <option value="">選取</option>
      <!-- Source versions will be populated by JavaScript -->
    </select>
    
    <label for="target-version">目標：</label>
    <select id="target-version">
      <option value="">選取</option>
      <!-- Target versions will be populated by JavaScript -->
    </select>
  </div>
  
  <div>
    <label>包含選用元件：</label><br>
    <!-- Components will be populated by JavaScript -->
    <span id="component-checkboxes"></span>
  </div>
  
  <div id="breaking-changes-results"></div>
</div>

<div id="migration-data" 
     data-migration-paths="{{ site.data.migration-assistant.valid_migrations.migration_paths | jsonify | escape }}"
     data-breaking-changes="{{ site.data.migration-assistant.breaking-changes.breaking_changes | jsonify | escape }}"
     style="display:none;"></div>

<script type="module" src="{{site.url}}{{site.baseurl}}/migration-assistant/assets/js/breaking-changes-index.js"></script>

## 遷移風險類別

大多數遷移風險可歸入以下類別：

- **應用程式相容性**：查詢、彙總、索引名稱、別名或欄位名稱可能需要變更。
- **中繼資料相容性**：對應、範本與設定可能需要轉換。
- **資料搬移**：快照、快照儲存空間的存取（例如 Amazon S3 或 Google Cloud Storage）、目標的匯入輸送量及分片大小，都可能影響執行時間。
- **作業切換**：您需要決定是否可以接受暫停寫入，或是否需要 Capture and Replay。

## 決定是否需要轉換

Migration Assistant 已內建數種中繼資料轉換，可處理多種常見的相容性問題。請先檢查您的遷移是否屬於下列其中一種類別：

- [轉換類型對應]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/migrate-metadata/handling-type-mapping-deprecation/)
- [轉換欄位類型]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/migrate-metadata/handling-field-type-breaking-changes/)
- [將 `flattened` 欄位轉換為 `flat_object`]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/migrate-metadata/transform-flattened-flat-object/)
- [將 `string` 欄位轉換為 `text` 和 `keyword`]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/migrate-metadata/transform-string-text-keyword/)
- [將 `dense_vector` 欄位轉換為 `knn_vector`]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/migrate-metadata/transform-dense-vector-knn-vector/)

## 應用程式驗證

唯有應用程式在目標上運作正常，遷移才算完成。

切換之前，請規劃驗證以下項目：

- 具代表性的讀取與寫入
- 依賴對應的儀表板或已儲存的搜尋。
- 依賴確切欄位行為的彙總或排序。
- 用戶端對別名、索引名稱或欄位名稱所做的任何假設。

如果您使用自訂轉換，請務必先執行試行遷移。

## 平台考量

請決定您要使用受管理的雲端路徑來自動化平台組態，還是要自行營運 Kubernetes 平台：

- 如果您偏好遵循適用於您雲端環境的建議正式環境路徑，請使用受管理的雲端路徑；在此路徑中，身分識別、映像檔、快照與可觀測性整合均已為您準備好——AWS 上的 Amazon EKS，或 GCP 上的 Google Kubernetes Engine (GKE)。
- 如果您已在營運自己的 Kubernetes 平台，且能自行設定身分識別、映像檔、儲存空間與可觀測性，請使用其他 Kubernetes 平台。

如需完整比較，請參閱[選擇您的部署方式]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/)。

## 下一步

完成評估後，建議的下一步是選擇部署路徑，然後建置一個小型的試行工作流程。

{% include migration-phase-navigation.html %}
