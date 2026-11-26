---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "編製資料索引"
nav_order: 3
redirect_from:
  - /opensearch/index-data/
---

# 編製資料索引

當您第一次將文件新增至尚不存在的名稱時，OpenSearch 會自動建立索引；如果您未提供文件 ID，OpenSearch 也會自動產生一個。下列請求會建立 `movies` 索引，並將一份文件編製索引至其中：

```json
POST movies/_doc
{ "title": "Spirited Away" }
```
{% include copy-curl.html %}

如果您預期之後會更新或擷取該文件，請自行指定 ID。重複傳送下列請求時，索引中只會保留單一文件，並遞增其 `_version` 欄位；而重複傳送前一個請求則每次都會建立新文件：

```json
PUT movies/_doc/1
{ "title": "Spirited Away" }
```
{% include copy-curl.html %}

文件 ID 的大小必須在 512 位元組以內。

## 編製多份文件的索引

若要在一個請求中將多份文件編製索引，請使用 [Bulk API]({{site.url}}{{site.baseurl}}/api-reference/document-apis/bulk/)。每個動作都以一行中繼資料描述，後面接著文件本身，而且每一行（包括最後一行）都必須以換行字元（`\n`）結尾：

```json
POST _bulk
{ "index": { "_index": "movies", "_id": "2" } }
{ "title": "My Neighbor Totoro" }
{ "index": { "_index": "movies", "_id": "3" } }
{ "title": "Princess Mononoke" }
```
{% include copy-curl.html %}

處理大量文件時，大量請求的輸送量優於個別請求。如果大量請求中的某個動作失敗，OpenSearch 仍會執行其餘動作，並依您指定動作的順序，在回應的 `items` 陣列中回報每個動作的結果。

## 相關文件

- [新增與管理您的資料]({{site.url}}{{site.baseurl}}/getting-started/manage-data/)：一份教學，說明如何建立索引、在其中新增文件，並將文件讀取回來。
- [匯入資料]({{site.url}}{{site.baseurl}}/getting-started/ingest-data/)：將資料傳送至 OpenSearch 的其他方式，例如 OpenSearch Ingestion 與拉取式匯入（pull-based ingestion）。
- [Document API]({{site.url}}{{site.baseurl}}/api-reference/document-apis/index/)：擷取、更新及刪除文件。
