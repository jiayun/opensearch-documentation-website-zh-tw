---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "建立與還原快照"
parent: Snapshots
nav_order: 10
has_toc: false
has_children: false
grand_parent: Availability and recovery
redirect_from: 
  - /opensearch/snapshots/snapshot-restore/
  - /upgrade-to/snapshot-migrate/
  - /opensearch/snapshot-restore/
  - /availability-and-recovery/snapshots/snapshot-restore/
---

# 建立與還原快照

快照不會瞬間完成。快照需要時間才能完成，且無法完美呈現叢集在某個時間點的狀態。在快照進行期間，您仍然可以將文件編製索引，並向叢集傳送其他請求，但新文件以及對現有文件的更新通常不會包含在快照中。快照所包含的主要分片，是 OpenSearch 啟動快照當下的狀態。視快照執行緒集區的大小而定，不同分片納入快照的時間可能略有不同。

在為分片建立快照之前，OpenSearch 會先[排清]({{site.url}}{{site.baseurl}}/api-reference/index-apis/flush/)該分片，然後複製所產生之 Lucene 提交 (commit) 的檔案。因此，分片的快照包含排清之前已編製索引到該分片的所有操作，包括尚未重新整理 (refresh)、因此尚無法搜尋的文件。

OpenSearch 快照是增量式的，也就是說，快照只會儲存自上次成功快照以來變更的資料。頻繁建立快照與不常建立快照之間的磁碟使用量差異通常很小。

換句話說，在一週內每小時建立一次快照（總共 168 個快照）所使用的磁碟空間，可能不會比在週末只建立一次快照多出太多。此外，您建立快照的頻率越高，每次快照完成所需的時間就越短。部分 OpenSearch 使用者甚至每 30 分鐘就建立一次快照。

如果您需要刪除快照，請務必使用 OpenSearch API，而不是前往儲存位置清除檔案。來自同一叢集的增量快照通常會共用大量相同的資料；當您使用 API 時，OpenSearch 只會移除沒有其他快照正在使用的資料。
{: .tip }

請勿透過複製節點的資料目錄來備份叢集。資料目錄的複本並不是一致的備份，從這類複本還原可能會失敗，或在沒有任何提示的情況下遺失資料。快照是備份叢集唯一可靠的方式。
{: .warning }

若要依排程建立快照並自動刪除舊快照，請使用[快照管理 (Snapshot Management)]({{site.url}}{{site.baseurl}}/tuning-your-cluster/availability-and-recovery/snapshots/snapshot-management/)。

---

<details markdown="block">
<summary>
    目錄
</summary>
{: .text-delta }
- TOC
{:toc}
</details>

---

## 註冊儲存庫

在建立快照之前，您必須先「註冊」快照儲存庫。快照儲存庫只是一個儲存位置：共用檔案系統、Amazon Simple Storage Service (Amazon S3)、Hadoop Distributed File System (HDFS) 或 Azure Storage。

### 節點層級儲存庫設定

下列節點層級設定會全域控制各自類型之所有儲存庫的行為。這些設定是在 `opensearch.yml` 中設定，修改後需要重新啟動叢集。

#### 檔案系統儲存庫設定

OpenSearch 支援下列檔案系統儲存庫設定：

- `repositories.fs.chunk_size`（靜態，位元組單位）：檔案系統儲存庫儲存大型 blob 時的預設區塊大小。此設定決定大型 blob 檔案在儲存期間如何分割成較小的區塊。較大的區塊大小可提升循序存取的效能，但可能會增加記憶體使用量和網路傳輸負擔。當儲存庫設定中未明確指定區塊大小時，會改用此設定作為備用值。預設為無限制（不分割區塊）。最小值為 `5` 位元組。

#### URL 儲存庫設定

OpenSearch 支援下列 URL 儲存庫設定：

- `repositories.url.allowed_urls`（靜態，清單）：指定允許用於存取 URL 儲存庫的 URL 模式清單。此安全性設定會限制建立 URL 儲存庫時可使用的 URL，以防止存取未經授權的資源或內部網路資源。URL 模式支援萬用字元（例如 `http://snapshot.example.com/*`）。當此值為空（預設）時，除非已設定 path.repo，否則不允許任何 URL 儲存庫。此設定有助於防止伺服器端請求偽造 (SSRF) 攻擊。預設為 `[]`（空清單）。

- `repositories.url.supported_protocols`（靜態，清單）：定義 URL 儲存庫支援哪些 URL 通訊協定。此設定控制存取 URL 儲存庫時可使用哪些通訊協定配置（例如 HTTP、HTTPS 或 FTP）。限制支援的通訊協定，可防止透過可能不安全或非預期的通訊協定進行存取，進而有助於提升安全性。預設為 `["http", "https", "ftp", "file", "jar"]`。

### 共用檔案系統

1. 若要使用共用檔案系統作為快照儲存庫，請將其新增至 `opensearch.yml`：

   ```yml
   path.repo: ["/mnt/snapshots"]
   ```

   檔案系統必須掛接在所有叢集管理員節點和資料節點的相同路徑上。若使用 RPM 和 Debian 安裝，接著即可掛接檔案系統。如果您使用 Docker 安裝，請在啟動叢集之前，將檔案系統新增至 `docker-compose.yml` 中的每個節點：

   ```yml
   volumes:
     - /Users/jdoe/snapshots:/mnt/snapshots
   ```

1. 接著使用 REST API 註冊儲存庫：

   ```json
   PUT /_snapshot/my-fs-repository
   {
     "type": "fs",
     "settings": {
       "location": "/mnt/snapshots"
     }
   }
   ```
  {% include copy-curl.html %}

如果 `location` 是相對路徑，OpenSearch 會以第一個 `path.repo` 目錄為基準解析該路徑。例如，若使用 `path.repo: ["/mnt/snapshots"]`，位置 `my-backups` 會解析為 `/mnt/snapshots/my-backups`。

除了 `location` 之外，您很可能不需要指定任何參數。如需允許使用的請求參數，請參閱[建立或更新快照儲存庫 API]({{site.url}}{{site.baseurl}}/api-reference/snapshots/create-repository/)。

### URL 儲存庫

URL 儲存庫可提供對儲存在某個 URL 之快照的唯讀存取，例如由另一個叢集寫入的共用檔案系統儲存庫。下列請求會為共用檔案系統位置註冊 URL 儲存庫。`file:` URL 必須指向 `path.repo` 中列出的位置：

```json
PUT /_snapshot/my-url-repository
{
  "type": "url",
  "settings": {
    "url": "file:/mnt/snapshots"
  }
}
```
{% include copy-curl.html %}

您可以列出並還原 URL 儲存庫中的快照，但無法在其中建立快照。

### Amazon S3

1. 若要使用 Amazon S3 儲存貯體作為快照儲存庫，請在所有節點上安裝 `repository-s3` 外掛程式：

   ```bash
   sudo ./bin/opensearch-plugin install repository-s3
   ```

   如果您使用 Docker 安裝，請參閱[使用外掛程式]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/docker/#working-with-plugins)。您的 `Dockerfile` 應與下列內容類似：

   ```
   FROM opensearchproject/opensearch:{{site.opensearch_version}}

   ENV AWS_ACCESS_KEY_ID <access-key>
   ENV AWS_SECRET_ACCESS_KEY <secret-key>

   # Optional
   ENV AWS_SESSION_TOKEN <optional-session-token>

   RUN /usr/share/opensearch/bin/opensearch-plugin install --batch repository-s3
   RUN /usr/share/opensearch/bin/opensearch-keystore create

   RUN echo $AWS_ACCESS_KEY_ID | /usr/share/opensearch/bin/opensearch-keystore add --stdin s3.client.default.access_key
   RUN echo $AWS_SECRET_ACCESS_KEY | /usr/share/opensearch/bin/opensearch-keystore add --stdin s3.client.default.secret_key

   # Optional
   RUN echo $AWS_SESSION_TOKEN | /usr/share/opensearch/bin/opensearch-keystore add --stdin s3.client.default.session_token
   ```

   Docker 叢集啟動後，請直接跳至步驟 7。

   如果您使用 [AWS IAM 執行個體設定檔](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_switch-role-ec2_instance-profiles.html)，讓 AWS EC2 執行個體上的 OpenSearch 節點在授予 AWS S3 儲存貯體存取權時繼承原則的角色，請直接跳至步驟 8。

1. 將您的 AWS 存取金鑰和秘密金鑰新增至 OpenSearch 金鑰庫 (keystore)：

   ```bash
   sudo ./bin/opensearch-keystore add s3.client.default.access_key
   sudo ./bin/opensearch-keystore add s3.client.default.secret_key
   ```

1. （選用）如果您使用自訂 S3 端點（例如 MinIO），請停用 Amazon EC2 中繼資料連線：

   ```bash
   export AWS_EC2_METADATA_DISABLED=true
   ```

   如果您使用 Helm 安裝 OpenSearch，請更新 values 檔案中的下列設定：

   ```yml
   extraEnvs:
     - name: AWS_EC2_METADATA_DISABLED
       value: "true"
   ```

1. （選用）如果您使用暫時性認證資訊，請新增您的工作階段權杖：

   ```bash
   sudo ./bin/opensearch-keystore add s3.client.default.session_token
   ```

1. （選用）如果您透過 Proxy 連線至網際網路，請新增該 Proxy 的認證資訊：

   ```bash
   sudo ./bin/opensearch-keystore add s3.client.default.proxy.username
   sudo ./bin/opensearch-keystore add s3.client.default.proxy.password
   ```

1. （選用）將其他設定新增至 `opensearch.yml`：

   ```yml
   s3.client.default.endpoint: s3.amazonaws.com # S3 has alternate endpoints, but you probably don't need to change this value.
   s3.client.default.max_retries: 3 # number of retries if a request fails
   s3.client.default.path_style_access: false # whether to use the deprecated path-style bucket URLs.
   # You probably don't need to change this value, but for more information, see https://docs.aws.amazon.com/AmazonS3/latest/dev/VirtualHosting.html#path-style-access.
   s3.client.default.protocol: https # http or https
   s3.client.default.proxy.host: my-proxy-host # the hostname for your proxy server
   s3.client.default.proxy.port: 8080 # port for your proxy server
   s3.client.default.read_timeout: 50s # the S3 connection timeout
   s3.client.default.use_throttle_retries: true # whether the client should wait a progressively longer amount of time (exponential backoff) between each successive retry
   s3.client.default.region: us-east-2 # AWS region to use. For non-AWS S3 storage, this value is required but has no effect.
   ```

1. （選用）如果您不想使用 AWS 存取金鑰和秘密金鑰，可以將 S3 外掛程式設定為使用服務帳戶的 AWS Identity and Access Management (IAM) 角色：

   ```bash
   sudo ./bin/opensearch-keystore add s3.client.default.role_arn
   sudo ./bin/opensearch-keystore add s3.client.default.role_session_name
   ```

   如果您不想設定 AWS 存取金鑰和秘密金鑰，請修改下列 `opensearch.yml` 設定。請確認 `repository-s3` 外掛程式可以存取該檔案：
   
   ```yml
   s3.client.default.identity_token_file: /usr/share/opensearch/plugins/repository-s3/token
   ```

   如果無法複製檔案，您可以在 `${OPENSEARCH_PATH_CONFIG}` 資料夾中建立指向 Web 身分識別權杖檔案的符號連結：

   ```
   ln -s $AWS_WEB_IDENTITY_TOKEN_FILE "${OPENSEARCH_PATH_CONFIG}/aws-web-identity-token-file"
   ```

   您可以在下列 `opensearch.yml` 設定中指定以 `${OPENSEARCH_PATH_CONFIG}` 為基準解析的相對路徑，藉此參照 Web 身分識別權杖檔案：

   ```yaml
   s3.client.default.identity_token_file: aws-web-identity-token-file
   ```

   IAM 角色至少需要上述其中一項設定。其他設定將從環境變數中取得（若有提供）：`AWS_ROLE_ARN`、`AWS_WEB_IDENTITY_TOKEN_FILE`、`AWS_ROLE_SESSION_NAME`。

1. 如果您變更了 `opensearch.yml`，則必須重新啟動叢集中的每個節點。否則，您只需要重新載入安全叢集設定：

   ```
   POST /_nodes/reload_secure_settings
   ```
  {% include copy-curl.html %}

1. 如果您還沒有 S3 儲存貯體，請建立一個。若要建立快照，您需要具備存取該儲存貯體的權限。下列 IAM 原則是這些權限的範例：

   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Action": [
           "s3:GetBucketLocation",
           "s3:ListBucket",
           "s3:ListBucketMultipartUploads",
           "s3:ListBucketVersions"
         ],
         "Effect": "Allow",
         "Resource": [
           "arn:aws:s3:::your-bucket"
         ]
       },
       {
         "Action": [
           "s3:AbortMultipartUpload",
           "s3:DeleteObject",
           "s3:GetObject",
           "s3:ListMultipartUploadParts",
           "s3:PutObject"
         ],
         "Effect": "Allow",
         "Resource": [
           "arn:aws:s3:::your-bucket/*"
         ]
       }
     ]
   }
   ```

1. 使用 REST API 註冊儲存庫：

   ```json
   PUT /_snapshot/my-s3-repository
   {
     "type": "s3",
     "settings": {
       "bucket": "my-s3-bucket",
       "base_path": "my/snapshot/directory"
     }
   }
   ```
   {% include copy-curl.html %}

除了 `bucket` 和 `base_path` 之外，您很可能不需要指定任何參數。如需允許的請求參數，請參閱[建立或更新快照儲存庫 API]({{site.url}}{{site.baseurl}}/api-reference/snapshots/create-repository/)。

### HDFS

若要使用 Hadoop Distributed File System (HDFS) 作為快照儲存庫，請依照下列步驟操作：

1. 為快照建立 HDFS 目錄（例如 `/opensearch/repositories/searchable_snapshots`），並確認 OpenSearch 使用者對該目錄具有讀取與寫入權限。

1. 在所有節點上安裝 `repository-hdfs` 外掛程式：

   ```bash
   sudo ./bin/opensearch-plugin install repository-hdfs
   ```

   如果您使用 Docker 安裝，請參閱[使用外掛程式]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/docker/#working-with-plugins)。您的 `Dockerfile` 應類似下列內容：

   ```
   FROM opensearchproject/opensearch:{{site.opensearch_version}}

   RUN /usr/share/opensearch/bin/opensearch-plugin install --batch repository-hdfs
   ```

1. （選用）如果您的 HDFS 叢集使用 Kerberos，您可能需要將 keytab 檔案分發到所有節點，並確認 OpenSearch 使用者具有讀取權限。

1. 重新啟動 OpenSearch 叢集中的所有節點。

1. 使用 OpenSearch Snapshot API 註冊儲存庫：

    不使用 HDFS 驗證：

    ```json
    PUT _snapshot/searchable_snapshots
    {
      "type": "hdfs",
      "settings": {
        "uri": "hdfs://namenode:8020/",
        "path": "/opensearch/repositories/searchable_snapshots",
        "conf.<key>": "<value>"
      }
    }
    ```
    {% include copy-curl.html %}

    使用 HDFS 驗證：

    ```json
    PUT _snapshot/searchable_snapshots
    {
      "type": "hdfs",
      "settings": {
        "uri": "hdfs://namenode:8020/",
        "path": "/opensearch/repositories/searchable_snapshots",
        "security.principal": "opensearch@YOURREALM",
        "conf.<key>": "<value>"
      }
    }
    ```
    {% include copy-curl.html %}

### 使用 Helm 註冊 Microsoft Azure 儲存體帳戶

請使用下列步驟，為使用 Helm 部署的 OpenSearch 叢集註冊以 Azure 儲存體帳戶作為後端的快照儲存庫。

1. 建立 Azure 儲存體帳戶，然後在該儲存體帳戶中建立容器。如需詳細資訊，請參閱 [Azure 儲存體簡介](https://learn.microsoft.com/en-us/azure/storage/common/storage-introduction)。

1. 使用 bash 指令碼建立 OpenSearch keystore 檔案。若要建立該 bash 指令碼，請將下列範例的內容複製到名為 `create-keystore.sh` 的檔案中：

   ```bash
   #!/bin/bash

   /usr/share/opensearch/bin/opensearch-keystore create
   echo $AZURE_SNAPSHOT_STORAGE_ACCOUNT | /usr/share/opensearch/bin/opensearch-keystore add --stdin azure.client.default.account
   echo $AZURE_SNAPSHOT_STORAGE_ACCOUNT_KEY | /usr/share/opensearch/bin/opensearch-keystore add --stdin azure.client.default.key
   cp /usr/share/opensearch/config/opensearch.keystore /tmp/keystore/opensearch.keystore
   ```

1. 建立 Docker 檔案。此檔案包含您的 keystore、OpenSearch 執行個體及 Azure 儲存庫的詳細資訊。若要建立此檔案，請複製下列範例並將其儲存為 `Dockerfile`： 

   ```docker
   FROM opensearchproject/opensearch:{{site.opensearch_version}}

   RUN /usr/share/opensearch/bin/opensearch-plugin install --batch repository-azure
   COPY --chmod=0775 create-keystore.sh create-keystore.sh
   ```

1. 使用下列 `docker build` 命令，從您的 Dockerfile 建置 OpenSearch 映像檔：

   ```
   docker build -t opensearch-custom:{{site.opensearch_version}} -f Dockerfile .
   ```

1. 使用下列資訊清單與命令，建立包含 Azure 儲存體帳戶金鑰的 Kubernetes Secret：

   ```yaml
   apiVersion: v1
   kind: Secret
   metadata:
     name: opensearch
   data:
     azure-snapshot-storage-account-key: ### Insert base64 encoded key
   ```

1. 使用下列額外的值[以 Helm 部署 OpenSearch]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/helm/)。請在 `AZURE_SNAPSHOT_STORAGE_ACCOUNT` 環境變數中指定儲存體帳戶的值：

   ```yaml
   extraInitContainers:
   - name: keystore-generator
     image: opensearch-custom:{{site.opensearch_version}}
     command: ["/bin/bash", "-c"]
     args: ["bash create-keystore.sh"]
     env:
     - name: AZURE_SNAPSHOT_STORAGE_ACCOUNT
       value: ### Insert storage account name
     - name: AZURE_SNAPSHOT_STORAGE_ACCOUNT_KEY
       valueFrom:
         secretKeyRef:
           name: opensearch
           key: azure-snapshot-storage-account-key
     volumeMounts:
     - name: keystore
       mountPath: /tmp/keystore

   extraVolumeMounts:
   - name: keystore
     mountPath: /usr/share/opensearch/config/opensearch.keystore
     subPath: opensearch.keystore
  
   extraVolumes:
   - name: keystore
     emptyDir: {}

   image:
     repository: "opensearch-custom"
     tag: {{site.opensearch_version}}
   ```

1. 使用 Snapshot API 註冊儲存庫。請將 `snapshot_container` 替換為您在步驟 1 中指定的名稱，如下列命令所示：
   ```json
   PUT /_snapshot/my-azure-snapshot
   {
     "type": "azure",
     "settings": {
       "client": "default",
       "container": "snapshot_container"
     }
   }
   ```

### 設定 Microsoft Azure Blob Storage

若要使用 Azure Blob Storage 作為快照儲存庫，請依照下列步驟操作：
1. 使用下列命令在所有節點上安裝 `repository-azure` 外掛程式：

   ```bash
   ./bin/opensearch-plugin install repository-azure
   ```

1. 安裝 `repository-azure` 外掛程式後，請在初始化節點之前定義您的 Azure Blob Storage 設定。首先，使用下列安全設定定義您的 Azure 儲存體帳戶名稱：

   ```bash
   ./bin/opensearch-keystore add azure.client.default.account
   ```

請從下列選項中擇一，設定您的 Azure Blob Storage 驗證認證資訊。

#### 使用 Azure Blob Storage 帳戶金鑰
   
使用下列設定指定您的 Azure 儲存體帳戶金鑰：
   
```bash 
./bin/opensearch-keystore add azure.client.default.key
```

#### 共用存取簽章
   
透過共用存取簽章 (shared access signature，SAS) 存取 Azure 時，請使用下列設定：
         
```bash
./bin/opensearch-keystore add azure.client.default.sas_token      
```

#### Azure 權杖認證資訊

您可以在 `opensearch.yml` 中設定權杖認證資訊驗證流程。此方法與連線字串驗證不同，後者需要 SAS 或帳戶金鑰。

如果您選擇使用權杖認證資訊驗證，則必須選擇一種權杖認證資訊類型。雖然 Azure 提供多種權杖認證資訊類型，但僅支援[受控識別](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview)。

若要使用受控識別，請使用 `managed` 或 `managed_identity` 值，將您的權杖認證資訊類型新增至 `opensearch.yml`。這表示使用受控識別來執行權杖認證資訊驗證：

```yml
azure.client.default.token_credential_type: "managed_identity"
``` 

使用 Azure 權杖認證資訊時，請注意下列事項：

- 在 `opensearch.yml` 中，權杖認證資訊支援預設為停用。
- 當設定了多個選項時，權杖認證資訊的優先順序高於 Azure Storage 帳戶金鑰或 SAS。

#### 傳輸調整
**於 3.10 版推出**
{: .label .label-purple }

您可以使用下列靜態設定來設定 Azure 快照的讀取與寫入作業。這些設定適用於每個具名的 Azure 用戶端。請在每個使用 Azure 用戶端的節點上，將這些設定新增至 `opensearch.yml`，並重新啟動受影響的節點。請將 `<name>` 替換為您的儲存庫所使用的用戶端名稱，例如 `default`。變更這些設定之前，請針對您的 blob 大小分布、網路及記憶體預算進行基準測試：

- `azure.client.<name>.read.block_size`（靜態，位元組單位）：Azure SDK 串流讀取的區塊大小，以及範圍讀取的偏好長度。有效值為 `-1` 或 `1b`–`2147483647b`。預設值為 `-1`（使用 Azure SDK 預設值）。

- `azure.client.<name>.write.block_size`（靜態，位元組單位）：分段上傳所使用的區塊大小。增加此值會增加上傳緩衝區的記憶體使用量。有效值為 `-1` 或 `1b`–`4194304000b`。預設值為 `-1`（使用 Azure SDK 預設值）。

- `azure.client.<name>.write.max_single_upload_size`（靜態，位元組單位）：以單一 `Put Blob` 請求上傳的最大 blob。較大的 blob 會使用分段區塊上傳。有效值為 `-1` 或 `1b`–`5242880000b`。預設值為 `-1`（使用 Azure SDK 預設值）。

- `azure.client.<name>.write.max_concurrency`（靜態，整數）：單一區塊上傳的最大並行請求數，而非整個節點的限制。每個進行中的上傳大約使用 `write.block_size * write.max_concurrency` 的上傳緩衝區記憶體。選擇這些值時，請考量並行上傳的總數。有效值為 `-1` 或任何至少為 `1` 的整數。預設值為 `-1`（使用 Azure SDK 預設值）。

如需有關靜態設定的詳細資訊，請參閱[設定 OpenSearch]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/)。

## 在叢集之間共用儲存庫

您可以在多個叢集上註冊同一個儲存庫，例如將快照從生產叢集還原至測試叢集。應僅由一個叢集寫入儲存庫。在其他每個叢集上，註冊儲存庫時請將 `readonly` 設定設為 `true`。唯讀儲存庫可以列出及還原快照，但無法建立快照。如果有多個叢集寫入同一個儲存庫，儲存庫內容可能會損毀：

```json
PUT /_snapshot/my-fs-repository
{
  "type": "fs",
  "settings": {
    "location": "/mnt/snapshots",
    "readonly": true
  }
}
```
{% include copy-curl.html %}

由於快照格式可能會在主要版本之間變更，我們建議您為 OpenSearch 的每個主要版本使用個別的儲存庫。

## 維護儲存庫

請使用下列 API 來維護快照儲存庫：

- [Verify Snapshot Repository API]({{site.url}}{{site.baseurl}}/api-reference/snapshots/verify-snapshot-repository/)：檢查所有節點是否都能存取儲存庫。OpenSearch 會在您註冊儲存庫時驗證儲存庫。若要略過此檢查，請將 `?verify=false` 新增至註冊請求，之後再使用 `POST /_snapshot/<repository>/_verify` 驗證儲存庫。
- [Cleanup Snapshot Repository API]({{site.url}}{{site.baseurl}}/api-reference/snapshots/cleanup-snapshot-repository/)：移除不再被任何快照參照的資料，例如失敗的快照作業所遺留的資料。
- [Delete Snapshot Repository API]({{site.url}}{{site.baseurl}}/api-reference/snapshots/delete-snapshot-repository/)：從叢集中移除儲存庫註冊。儲存庫中的快照不會被刪除。若要再次使用這些快照，請重新註冊儲存庫。

## 建立快照

建立快照時，您需要指定兩項資訊：

- 快照儲存庫的名稱
- 快照的名稱

下列快照包含所有索引及叢集狀態：

```json
PUT /_snapshot/my-repository/snapshot-1
```
{% include copy-curl.html %}

您也可以新增請求本文，以納入或排除特定索引，或指定其他設定。`metadata` 物件會將自訂資訊與快照一併儲存，例如由誰建立快照以及建立原因：

```json
PUT /_snapshot/my-repository/snapshot-2
{
  "indices": "opensearch_dashboards*,my-index*,-my-index-2016",
  "ignore_unavailable": true,
  "include_global_state": false,
  "partial": false,
  "metadata": {
    "taken_by": "ops-team",
    "reason": "Backup before upgrading to 3.9"
  }
}
```
{% include copy-curl.html %}

如需詳細資訊，請參閱 [Create Snapshot API]({{site.url}}{{site.baseurl}}/api-reference/snapshots/create-snapshot/)。

若要在快照名稱中包含日期，請在名稱中使用[日期運算]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/date/#date-math)並對其進行 URL 編碼。例如，下列請求會建立一個名為 `nightly-` 後接目前日期的快照，例如 `nightly-2026.10.12`。未編碼的名稱為 `<nightly-{now/d}>`：

```json
PUT /_snapshot/my-repository/%3Cnightly-%7Bnow%2Fd%7D%3E
```
{% include copy-curl.html %}

若要在啟動快照後立即檢查快照，請傳送下列請求：

```json
GET /_snapshot/my-repository/snapshot-2
```
{% include copy-curl.html %}

回應顯示快照仍在進行中：

```json
{
  "snapshots": [{
    "snapshot": "snapshot-2",
    "indices": [
      "opensearch_dashboards_sample_data_ecommerce",
      "my-index",
      "opensearch_dashboards_sample_data_logs",
      "opensearch_dashboards_sample_data_flights"
    ],
    "include_global_state": false,
    "state": "IN_PROGRESS",
    ...
  }]
}
```

如需詳細資訊，請參閱 [Get Snapshot API]({{site.url}}{{site.baseurl}}/api-reference/snapshots/get-snapshot/)。

如果您想等待快照完成後再繼續，請將 `wait_for_completion` 參數新增至您的請求。快照可能需要一段時間才能完成，因此請考量此選項是否符合您的使用案例：

```json
PUT _snapshot/my-repository/snapshot-3?wait_for_completion=true
```
{% include copy-curl.html %}

快照有下列狀態。

狀態 | 說明
:--- | :---
SUCCESS | 快照已成功儲存所有分片。
`IN_PROGRESS` | 快照目前正在執行。
PARTIAL | 至少有一個分片未能成功儲存。僅在建立快照時將 `partial` 設為 `true` 才會發生。
FAILED | 快照發生錯誤，未儲存任何資料。
INCOMPATIBLE | 快照與此叢集上執行的 OpenSearch 版本不相容。請參閱[衝突與相容性](#conflicts-and-compatibility)。

若要檢查所有執行中快照的狀態，請傳送下列請求：

```json
GET /_snapshot/_status
```
{% include copy-curl.html %}

若要檢視特定快照中每個分片的進度，請包含儲存庫與快照名稱。即使快照已完成，此請求仍會傳回詳細資訊：

```json
GET /_snapshot/my-repository/snapshot-2/_status
```
{% include copy-curl.html %}

如需詳細資訊，請參閱 [Get Snapshot Status API]({{site.url}}{{site.baseurl}}/api-reference/snapshots/get-snapshot-status/)。快照執行期間，Get Snapshot API 可能回應緩慢，因為它與快照作業使用相同的執行緒集區，因此請使用 Get Snapshot Status API 來監控進度。

當分片正被納入快照時，無法將其重新配置至其他節點。因此，執行中的快照可能會延遲分片重新平衡以及分片配置篩選的效果。
{: .note}

### 全域叢集狀態

當 `include_global_state` 為 `true` 時（這是建立快照時的預設值），快照會儲存全域叢集狀態。全域狀態包含下列叢集中繼資料：

- 永久性叢集設定。不包含暫時性叢集設定。
- 索引範本、可組合索引範本及元件範本。
- 資料匯入管線與搜尋管線。
- 已儲存的指令碼。
- 永久性工作。外掛程式會將永久性工作用於節點重新啟動後仍必須繼續執行的長時間工作，例如跨叢集複寫工作。

全域狀態不包含快照儲存庫的註冊資訊。無論 `include_global_state` 的值為何，快照中所包含資料串流的資料串流定義都會被儲存。

全域狀態不包含任何索引。`indices` 參數決定快照中包含哪些索引，系統索引與隱藏索引的處理方式與其他索引相同。若您省略 `indices`，快照會包含所有開啟的索引，包括系統索引與隱藏索引。儲存在系統索引中的外掛程式組態，例如 `.opendistro-ism-config` 索引中的 Index State Management (ISM) 政策，只有在快照包含這些索引時才會被備份。

只有在您於 `.opendistro-ism-config` 之前還原受管理的索引時，這些索引才會繼續執行其 ISM 政策。如需詳細資訊，請參閱[從快照還原 ISM]({{site.url}}{{site.baseurl}}/im-plugin/ism/restore/)。

## 還原快照

還原快照的第一步是擷取現有的快照。若要檢視所有快照儲存庫，請傳送下列請求：

```json
GET /_snapshot/_all
```
{% include copy-curl.html %}

若要檢視儲存庫中的所有快照，請傳送下列請求：

```json
GET /_snapshot/my-repository/_all
```
{% include copy-curl.html %}

接著，若要還原快照，請傳送下列請求：

```json
POST /_snapshot/my-repository/snapshot-2/_restore
```
{% include copy-curl.html %}

與建立快照時相同，您可以加入請求本文，以包含或排除特定索引，或指定其他設定：

```json
POST /_snapshot/my-repository/snapshot-2/_restore
{
  "indices": "opensearch_dashboards*,my-index*",
  "ignore_unavailable": true,
  "include_global_state": false,
  "include_aliases": false,
  "partial": false,
  "rename_pattern": "opensearch_dashboards(.+)",
  "rename_replacement": "restored_opensearch_dashboards$1",
  "index_settings": {
    "index.blocks.read_only": false
  },
  "ignore_index_settings": [
    "index.refresh_interval"
  ]
}
```
{% include copy-curl.html %}

如需詳細資訊，請參閱 [Restore Snapshot API]({{site.url}}{{site.baseurl}}/api-reference/snapshots/restore-snapshot/)。

還原快照時，`include_global_state` 的預設值為 `false`。若您將其設為 `true`，OpenSearch 會還原快照中儲存的全域叢集狀態，包括永久性叢集設定、可組合索引範本與元件索引範本、資料匯入管線與搜尋管線、已儲存的指令碼，以及永久性工作。還原的中繼資料會取代叢集中對應的中繼資料。例如，存在於叢集中但不存在於快照中的永久性工作會被移除，而快照中的索引範本會覆寫同名的現有範本。暫時性叢集設定與已註冊的快照儲存庫不包含在快照中，因此不會被還原。如需全域狀態中所包含中繼資料的清單，請參閱[全域叢集狀態](#global-cluster-state)。

### 監控還原作業

在還原索引的主要分片期間，索引健康狀態為 `yellow`，且索引沒有作用中的主要分片。主要分片還原完成後，OpenSearch 會配置副本分片，當所有副本都配置完成時，索引健康狀態會變為 `green`。若要監控還原進度，請使用 [CAT Recovery API]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-recovery/) 或 [Index Recovery API]({{site.url}}{{site.baseurl}}/api-reference/index-apis/recover/)。從快照還原的分片，其復原類型為 `snapshot`。


### 在使用遠端後端儲存空間的叢集之間還原快照

使用遠端後端儲存空間時，OpenSearch 會自動將索引分段與交易記錄檔 (translog) 備份至遠端儲存庫（通常為 Amazon S3）。若您要在**兩者皆使用遠端後端儲存空間**、但使用不同遠端儲存庫的叢集之間還原快照，則必須指定來源叢集的遠端儲存庫。

此程序僅適用於已啟用遠端後端儲存空間的叢集。對於未使用遠端後端儲存空間的標準 OpenSearch 叢集，請使用標準的快照還原程序，不需這些額外參數。
{: .note}

下列程序會將快照從叢集 A 還原至叢集 B，這兩個叢集都使用遠端後端儲存空間，但使用不同的 Amazon S3 儲存庫。

#### 先決條件

開始之前，請確認您已符合下列先決條件：

- 兩個叢集執行相同的 OpenSearch 版本。
- 您已從來源叢集的遠端儲存組態取得 Amazon S3 儲存貯體名稱、基礎路徑、AWS Key Management Service (KMS) 金鑰的 Amazon Resource Name (ARN)，以及網域 ARN。

#### 步驟

若要將快照從來源叢集還原至目標叢集，請完成下列步驟：

1. 在目標叢集上以唯讀方式註冊來源叢集的快照儲存庫：

   ```json
   PUT /_snapshot/source-cluster-snapshots
   {
     "type": "s3",
     "settings": {
       "bucket": "source-snapshot-bucket",
       "base_path": "snapshots",
       "region": "us-east-1",
       "readonly": true
     }
   }
   ```
   {% include copy-curl.html %}

2. 在目標叢集上以唯讀方式註冊來源叢集的遠端分段儲存庫：

   ```json
   PUT /_snapshot/source-remote-segment-repo
   {
     "type": "s3",
     "settings": {
       "bucket": "source-segment-bucket",
       "base_path": "remote-store/segments",
       "region": "us-east-1",
       "amazon_es_kms_enc_ctx": "domainARN=arn:aws:es:us-east-1:123456789012:domain/source-cluster",
       "amazon_es_kms_key_arn": "arn:aws:kms:us-east-1:123456789012:key/abcd1234-56ef-78gh-90ij-klmnopqrstuv",
       "amazon_es_encryption": "true",
       "remote_store_index_shallow_copy": "true",
       "readonly": true
     }
   }
   ```
   {% include copy-curl.html %}

3. 在目標叢集上以唯讀方式註冊來源叢集的遠端交易記錄檔 (translog) 儲存庫：

   ```json
   PUT /_snapshot/source-remote-translog-repo
   {
     "type": "s3",
     "settings": {
       "bucket": "source-translog-bucket",
       "base_path": "remote-store/translogs",
       "region": "us-east-1",
       "amazon_es_kms_enc_ctx": "domainARN=arn:aws:es:us-east-1:123456789012:domain/source-cluster",
       "amazon_es_kms_key_arn": "arn:aws:kms:us-east-1:123456789012:key/abcd1234-56ef-78gh-90ij-klmnopqrstuv",
       "amazon_es_encryption": "true",
       "remote_store_index_shallow_copy": "true",
       "readonly": true
     }
   }
   ```
   {% include copy-curl.html %}

4. 確認您可以列出來源快照儲存庫中的快照：

   ```json
   GET /_snapshot/source-cluster-snapshots/_all
   ```
   {% include copy-curl.html %}

5. 還原快照，並同時指定來源分段儲存庫與交易記錄檔儲存庫：

   ```json
   POST /_snapshot/source-cluster-snapshots/snapshot-1/_restore
   {
     "indices": "my-index",
     "source_remote_store_repository": "source-remote-segment-repo",
     "source_remote_translog_repository": "source-remote-translog-repo"
   }
   ```
   {% include copy-curl.html %}

目標叢集會從快照儲存庫還原索引，並將還原的索引設定為從來源叢集的遠端儲存庫讀取其遠端分段與交易記錄檔。

若您在還原期間遇到索引名稱衝突，請使用 `rename_pattern` 和 `rename_replacement` 參數重新命名索引，或在還原之前刪除發生衝突的索引。
{: .tip}

### 將快照還原至其他叢集

快照並不綁定於建立它的叢集。若要將快照還原至另一個叢集，請在該叢集上以唯讀方式註冊快照儲存庫，然後依一般方式還原快照。如需詳細資訊，請參閱[在叢集之間共用儲存庫](#sharing-a-repository-between-clusters)。目標叢集的大小或拓撲可以與來源叢集不同。請注意下列事項：

- 若目標叢集較小，請確定其有足夠的儲存空間容納還原的索引。若要降低所需容量，可使用 `indices` 參數僅還原部分索引，或使用 `index_settings` 參數減少副本數量，例如 `"index_settings": {"index.number_of_replicas": 0}`。
- 分片配置篩選設定（例如 `index.routing.allocation.require.*`）會隨每個索引一併還原。若目標叢集中沒有任何節點符合這些設定，還原的分片將維持未指派狀態。若要配置這些分片，請使用 `index_settings` 覆寫設定，或使用 `ignore_index_settings` 移除設定。
- 若快照的永續性叢集設定與目標叢集不相容，還原叢集狀態將會失敗。此時，請將 `include_global_state` 設為 `false`，在不含叢集狀態的情況下還原快照。

如需還原參數的詳細資訊，請參閱 [Restore Snapshot API]({{site.url}}{{site.baseurl}}/api-reference/snapshots/restore-snapshot/)。

### 衝突與相容性

還原索引時，避免索引名稱衝突的一種方法是使用 `rename_pattern` 和 `rename_replacement` 選項。之後，您可以視需要使用 `_reindex` API 將兩者合併。不過，在從快照還原之前，先刪除造成衝突的索引可能較為簡單。

同樣地，若要在還原具有別名的索引時避免別名名稱衝突，您可以使用 `rename_alias_pattern` 和 `rename_alias_replacement` 選項。

您可以在從快照還原之前，使用 `_close` API 關閉現有索引，但快照中的索引必須與現有索引具有相同的分片數量。

建議您在從快照還原之前，先停止對叢集的寫入請求，這有助於避免下列情況：

1. 您刪除某個索引，同時也刪除了其別名。
1. 對已刪除別名的寫入請求，建立了一個與該別名同名的新索引。
1. 快照中的別名因與新索引名稱衝突而無法還原。

相容性取決於建立快照中各索引的 OpenSearch 版本，而非建立快照的版本。每個索引都必須由目前的主要版本或前一個主要版本建立。若快照中有任何索引不相容，您就無法還原該快照。不支援將快照還原至較舊版本的 OpenSearch。

快照只向前相容一個主要版本。由較早 OpenSearch 版本建立的快照，即使在版本升級之後，仍可由原先建立該快照的 OpenSearch 版本繼續還原。例如，由 OpenSearch 2.11 或更早版本建立的快照，即使在升級至 2.12 之後，仍可由 2.11 叢集繼續還原。

若您有從較早 OpenSearch 主要版本建立的舊快照，可以將其還原至比快照版本新一個主要版本的中繼叢集，重新編製所有索引，建立新快照，然後重複此程序，直到達到所需的主要版本；不過，您可能會發現在新叢集中手動將資料編製索引更為簡單。

## 取消快照與還原作業

若要取消進行中的快照，請將其刪除。OpenSearch 會停止快照，並移除其已寫入儲存庫的資料：

```json
DELETE _snapshot/my-repository/my-snapshot
```
{% include copy-curl.html %}

還原作業會使用標準的分片復原程序，從快照復原每個索引。若要取消進行中的還原，請刪除正在還原的索引。這會刪除已還原至這些索引的所有資料：

```json
DELETE restored-index
```
{% include copy-curl.html %}

若要找出正在還原的索引，請使用 [CAT Recovery API]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-recovery/) 搭配 `active_only` 參數。從快照還原的分片，其復原類型為 `snapshot`：

```json
GET _cat/recovery?active_only=true&v&h=index,shard,type,stage,snapshot,bytes_percent
```
{% include copy-curl.html %}

## 叢集封鎖的影響

叢集封鎖（例如由 `cluster.blocks.read_only` 設定所設定的封鎖）會影響修改叢集中繼資料的快照與還原作業。在唯讀叢集封鎖生效時，下列作業會受到影響：

- 註冊或刪除儲存庫會失敗，因為這會寫入叢集中繼資料。
- 還原快照會失敗，因為這會寫入叢集中繼資料。
- 建立快照會成功，因為這只會讀取叢集中繼資料。
- 列出及刪除已註冊儲存庫中的快照會成功，因為儲存庫內容不屬於叢集中繼資料。

索引封鎖（例如 `index.blocks.write`）儲存在索引設定中，並會隨索引一併還原。若要移除已還原的封鎖，請在還原後更新索引設定，或使用 `ignore_index_settings` 參數排除該設定。

## 安全性考量

若您使用 Security 外掛程式，快照會有一些額外限制：

- 若要執行快照與還原作業，使用者必須具有內建的 `manage_snapshots` 角色。
- 您無法還原包含全域狀態或 `.opendistro_security` 索引的快照。

若快照包含全域狀態，您必須在執行還原時將其排除。若快照也包含 `.opendistro_security` 索引，請將其排除，或列出您要包含的所有其他索引：

```json
POST /_snapshot/my-repository/snapshot-3/_restore
{
  "indices": "-.opendistro_security",
  "include_global_state": false
}
```
{% include copy-curl.html %}

`.opendistro_security` 索引包含敏感資料，因此建議您在建立快照時將其排除。若確實需要從快照還原該索引，您必須在請求中加入管理員憑證：

```bash
curl -k --cert ./kirk.pem --key ./kirk-key.pem -XPOST 'https://localhost:9200/_snapshot/my-repository/snapshot-3/_restore?pretty'
```
{% include copy.html %}

強烈建議不要使用管理員憑證還原 `.opendistro_security`，因為這麼做可能會改變整個叢集的安全態勢。如需備份與還原 Security 外掛程式組態的建議程序，請參閱[注意事項]({{site.url}}{{site.baseurl}}/security/configuration/security-admin/#a-word-of-caution)。
{: .warning}

## 還原系統索引

外掛程式會將其組態與狀態儲存在[系統索引]({{site.url}}{{site.baseurl}}/security/configuration/system-indices/)中。例如，Alerting 會將其監視器儲存在 `.opendistro-alerting-config` 中。若要在其他叢集上復原外掛程式（例如在遺失原始叢集之後），請使用快照還原該外掛程式的系統索引與資料索引。某些外掛程式需要依特定順序還原其索引。如需詳細資訊，請參閱[外掛程式系統索引](#plugin-system-indexes)。

請將外掛程式系統索引還原至與建立快照之叢集執行相同 OpenSearch 版本的叢集。外掛程式可能會在不同版本之間變更其系統索引的格式，因此將其還原至不同版本可能無法正常運作。

若未啟用 Security 外掛程式，系統索引會像其他任何索引一樣進行還原。

### 誰可以還原系統索引

啟用 Security 外掛程式時，下列使用者可以還原系統索引：

- 使用[管理員憑證]({{site.url}}{{site.baseurl}}/security/configuration/tls/#configuring-admin-certificates)的超級管理員。
- 當 `plugins.security.system_indices.permission.enabled` 設為 `true` 時，具有可授予該索引 `system:admin/system_index` 權限之角色的使用者。如需詳細資訊，請參閱[系統索引權限]({{site.url}}{{site.baseurl}}/security/access-control/permissions/#system-index-permissions)。
- 對應至 `plugins.security.restapi.roles_enabled` 中所列角色的使用者（REST 管理員），適用於 [`plugins.security.system_indices.restore.indices` 設定](#restoring-system-indexes-as-a-rest-admin)中所列的系統索引。

我們建議您以 REST 管理員身分還原外掛程式系統索引。如需詳細資訊，請參閱[以 REST 管理員身分還原系統索引](#restoring-system-indexes-as-a-rest-admin)。

超級管理員以外的使用者也需要還原快照的權限，例如透過 `manage_snapshots` 角色取得。只有超級管理員可以還原 `.opendistro_security` 索引。如需詳細資訊，請參閱[安全性考量](#security-considerations)。

### 以 REST 管理員身分還原系統索引
**3.10 版推出**
{: .label .label-purple }

`plugins.security.system_indices.restore.indices` 設定會列出 REST 管理員可以還原的系統索引。根據預設，此清單包含已經過測試、可還原至新叢集的系統索引，且該新叢集執行的 OpenSearch 版本與原始叢集相同。若要檢視預設清單，請傳送下列請求：

```json
GET /_cluster/settings?include_defaults=true&filter_path=defaults.plugins.security.system_indices.restore.indices
```
{% include copy-curl.html %}

您設定的清單會取代預設清單，因此請納入您仍需要的預設項目。項目可以是索引名稱或萬用字元模式。只有 REST 管理員可以更新此清單。

若要變更清單，請依照下列步驟操作：

1. 在您要還原至的叢集中，於每個節點的 `opensearch.yml` 中將 `plugins.security.system_indices.restore.dynamic.enabled` 設為 `true`。此步驟只需執行一次。
1. 重新啟動節點。
1. 使用 [Cluster Settings API]({{site.url}}{{site.baseurl}}/api-reference/cluster-api/cluster-settings/) 更新清單。例如，下列請求允許 REST 管理員僅還原 Index State Management 組態索引：

   ```json
   PUT /_cluster/settings
   {
     "persistent": {
       "plugins.security.system_indices.restore.indices": [".opendistro-ism-config"]
     }
   }
   ```
   {% include copy-curl.html %}

即使 `.opendistro_security` 索引符合清單中的項目，也無法透過此清單還原。如需這些設定的詳細資訊，請參閱[安全性設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/security-settings/#expert-level-settings)。

當您使用此清單還原系統索引時，適用下列規則：

- 請求必須在 `indices` 參數中指定每個系統索引的名稱，或使用範圍不比清單中項目更廣的模式加以比對。例如，若清單包含 `.opendistro-alerting-alert-history-*`，請求可以使用該模式或 `.opendistro-alerting-alert-history-2026.10*`。範圍更廣的模式（例如 `.opendistro-*`）會遭到拒絕。
- 還原系統索引的請求無法使用 `rename_pattern` 和 `rename_replacement` 重新命名索引。
- 若請求中有任何系統索引不在清單中，OpenSearch 會以 `403 Forbidden` 錯誤拒絕整個請求。錯誤訊息會列出不在清單中的系統索引名稱。

### 將系統索引還原至另一個叢集

若要將外掛程式系統索引還原至另一個叢集，請依照下列步驟操作：

1. 將外掛程式設定、角色及角色對應從原始叢集複製到您要還原至的叢集。還原系統索引不會還原設定、角色或角色對應。若有值不相符，使用者可能會獲得或失去對還原資料的存取權，且 OpenSearch 不會回報錯誤。
1. 若您以 REST 管理員身分還原，請確認您要還原至的叢集上的 [REST 管理員可以還原的系統索引清單](#restoring-system-indexes-as-a-rest-admin)包含您計畫還原的系統索引。
1. 在該叢集上將快照儲存庫註冊為唯讀。如需詳細資訊，請參閱[將快照還原至不同叢集](#restoring-a-snapshot-to-a-different-cluster)。
1. 依照[外掛程式系統索引](#plugin-system-indexes)中各外掛程式的順序，還原資料索引和系統索引。依照[以 REST 管理員身分還原系統索引](#restoring-system-indexes-as-a-rest-admin)中的說明，在請求中指定每個系統索引的名稱，或使用模式加以比對。例如，下列請求會還原 `my-logs` 索引和警示索引：

   ```json
   POST /_snapshot/my-repository/snapshot-1/_restore
   {
     "indices": "my-logs,.opendistro-alerting-config,.opendistro-alerting-alerts,.opendistro-alerting-alert-history-*",
     "include_global_state": false
   }
   ```
   {% include copy-curl.html %}

1. 確認每個外掛程式的資料皆已還原，例如使用該外掛程式的 API 列出監視器或政策。

### 外掛程式系統索引

下表提供還原各外掛程式系統索引的相關資訊。

| 外掛程式 | 系統索引 | 還原順序及其他步驟 |
| :--- | :--- | :--- |
| Alerting | `.opendistro-alerting-config` 及其他警示索引 | 請參閱[從快照還原監視器和警示]({{site.url}}{{site.baseurl}}/observing-your-data/alerting/restore/)。 |
| Index State Management | `.opendistro-ism-config` | 請參閱[從快照還原 ISM]({{site.url}}{{site.baseurl}}/im-plugin/ism/restore/)。 |
| Learning to Rank | 每個具名特徵儲存區的 `.ltrstore` 和 `.ltrstore_<store name>` | 無。 |

## 索引編解碼器考量

如需索引編解碼器的考量事項，請參閱[索引編解碼器]({{site.url}}{{site.baseurl}}/im-plugin/index-codecs/#snapshots)。

## 相關文件

- [快照 API]({{site.url}}{{site.baseurl}}/api-reference/snapshots/)
