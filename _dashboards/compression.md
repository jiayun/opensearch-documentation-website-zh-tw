---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "網路壓縮"
parent: Settings and administration
nav_order: 50
---

# 網路壓縮
**於 1.0 版推出**
{: .label .label-purple }

OpenSearch Dashboards 支援自動壓縮 JavaScript 與 CSS 套件組合 (bundle)，以縮減網路傳輸大小。若您將 OpenSearch Dashboards 部署在有回應大小限制的 Proxy、閘道或負載平衡器後方，這項功能特別實用。

## 壓縮方法

OpenSearch Dashboards 會使用下列壓縮演算法，為所有外掛程式套件組合產生預先壓縮的版本：

- **Brotli (`br`)**：新式壓縮演算法，提供最佳壓縮率
- **gzip (`gz`)**：獲廣泛支援的壓縮演算法，相容性良好

當用戶端請求套件組合檔案時，若用戶端傳送了適當的 `Accept-Encoding` 標頭，OpenSearch Dashboards 會自動提供壓縮版本。若未指定壓縮編碼，OpenSearch Dashboards 會提供未壓縮的檔案。

## 壓縮成效

下表以 Observability 外掛程式為例，列出大型外掛程式套件組合的典型壓縮率。

| 壓縮方法 | 檔案大小 | 壓縮率 |
|:---|:---|:---|
| Brotli (`br`) | 約 1.8 MB | 約減少 86% |
| gzip (`gz`) | 約 2.5 MB | 約減少 80% |
| 未壓縮 | 約 12.6 MB | 基準 |

實際壓縮率會因外掛程式及其相依項目而異。

## 組態

壓縮功能預設為啟用。您可以使用 `opensearch_dashboards.yml` 中的下列設定來控制壓縮行為。

### `server.compression.enabled`

啟用或停用所有回應的 HTTP 壓縮。設為 `false` 時，無論用戶端標頭為何，OpenSearch Dashboards 都只會提供未壓縮的內容。

- **類型**：布林值
- **預設**：`true`
- **範例**：

  ```yaml
  server:
    compression:
      enabled: true
  ```
  {% include copy.html %}

### `server.compression.referrerWhitelist`

將壓縮限制在來自特定參照來源 (referrer) 主機名稱的請求。設定此項目後，OpenSearch Dashboards 只會壓縮來自指定參照來源之請求的回應。此設定僅在 `server.compression.enabled` 為 `true` 時有效。

- **類型**：字串陣列
- **預設**：未設定（對所有參照來源啟用壓縮）
- **範例**：

  ```yaml
  server:
    compression:
      enabled: true
      referrerWhitelist:
        - trusted-proxy.example.com
        - api-gateway.example.com
  ```
  {% include copy.html %}

## 搭配 Proxy 使用壓縮

將 OpenSearch Dashboards 部署在 Proxy、閘道或負載平衡器後方時，請設定您的 Proxy 在上游請求中加入 `Accept-Encoding` 標頭，以請求壓縮內容。

### 範例：請求 Brotli 壓縮

```bash
curl -H 'Accept-Encoding: br' \
  https://your-dashboards-host/bundles/plugin/observabilityDashboards/observabilityDashboards.plugin.js
```
{% include copy.html %}

回應中包含 `Content-Encoding: br` 標頭，表示已套用 Brotli 壓縮：

```bash
HTTP/1.1 200 OK
content-type: application/javascript; charset=utf-8
cache-control: max-age=31536000
content-encoding: br
osd-name: dashboards-opensearch-dashboards-55cf49965-9bcwz
vary: accept-encoding
Date: Wed, 08 May 2024 00:01:14 GMT
Connection: keep-alive
Keep-Alive: timeout=120
Transfer-Encoding: chunked
```

### 範例：請求 zip 壓縮

```bash
curl -H 'Accept-Encoding: gzip' \
  https://your-dashboards-host/bundles/plugin/observabilityDashboards/observabilityDashboards.plugin.js
```
{% include copy.html %}

回應中包含 `Content-Encoding: gzip` 標頭：

```bash
HTTP/1.1 200 OK
content-type: application/javascript; charset=utf-8
cache-control: max-age=31536000
content-encoding: gzip
osd-name: dashboards-opensearch-dashboards-55cf49965-9bcwz
vary: accept-encoding
Date: Wed, 08 May 2024 00:01:14 GMT
Connection: keep-alive
Keep-Alive: timeout=120
Transfer-Encoding: chunked
```

### 範例：不壓縮

若您未指定 `Accept-Encoding` 標頭（或已停用壓縮），OpenSearch Dashboards 會提供未壓縮的檔案：

```bash
curl https://your-dashboards-host/bundles/plugin/observabilityDashboards/observabilityDashboards.plugin.js
```
{% include copy.html %}

### Proxy 組態範例

下列範例說明如何設定不同的 Proxy 伺服器以請求壓縮內容。

#### NGINX

設定 NGINX 向 OpenSearch Dashboards 請求壓縮內容：

```json
location / {
    proxy_pass http://opensearch-dashboards:5601;
    proxy_set_header Accept-Encoding "br, gzip";
    proxy_set_header Host $host;
}
```
{% include copy.html %}

#### Apache

設定 Apache 向 OpenSearch Dashboards 請求壓縮內容：

```xml
<Location />
    ProxyPass http://opensearch-dashboards:5601/
    ProxyPassReverse http://opensearch-dashboards:5601/
    RequestHeader set Accept-Encoding "br, gzip"
</Location>
```
{% include copy.html %}

## Proxy 回應大小限制

若您的 Proxy 或閘道有回應大小限制（例如 10 MB），請依照下列步驟處理：

1. 設定您的 Proxy 優先請求 Brotli 壓縮（壓縮率最佳）：
   ```
   Accept-Encoding: br, gzip
   ```
   {% include copy.html %}

2. 確認壓縮後的套件組合大小在您的 Proxy 限制範圍內。大多數 OpenSearch Dashboards 外掛程式套件組合以 Brotli 壓縮後都小於 3 MB。

3. 若問題仍然存在，請考慮提高 Proxy 的回應大小限制，或將大型外掛程式拆分為較小的元件。

## 瀏覽器支援

所有新式瀏覽器都會自動在請求中加入 `Accept-Encoding` 標頭，並以透明方式解壓縮回應。壓縮會自動處理，瀏覽器端不需要任何設定。

瀏覽器對各壓縮方法的支援：

- **Brotli**：所有新式瀏覽器皆支援（Chrome、Firefox、Safari、Edge）
- **gzip**：所有瀏覽器皆普遍支援
