---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "搭配 Reporting CLI 使用環境變數"
nav_order: 35
parent: Reporting using the CLI
grand_parent: Reporting
redirect_from:
  - /reporting/rep-cli-env-var/
  - /dashboards/reporting-cli/rep-cli-env-var/
---

# 搭配 Reporting CLI 使用環境變數

您可以將值設定為環境變數，而不必在命令列上提供這些值。如需具有對應環境變數的選項清單，請參閱 [Reporting CLI 選項]({{site.url}}{{site.baseurl}}/dashboards/reporting/rep-cli-options/)。

您可以使用下列任一方式設定環境變數：

- 在您的 shell 中匯出環境變數，例如 `export OPENSEARCH_FROM=reports@example.com`。
- 將環境變數儲存在名為 `.env` 的檔案中，並將該檔案放在您執行 Reporting CLI 的目錄。Reporting CLI 只會從目前目錄讀取 `.env` 檔案。

在 `.env` 檔案中，請使用 `NAME=VALUE` 格式，每行一個變數。以 `#` 開頭的行為註解。若要在值中包含 `#`、`'` 或 `!` 等字元，請以雙引號括住該值。引號不會包含在值中。

當同一個值在多個位置設定時，Reporting CLI 會依照下列優先順序：

1. 命令列選項
1. 在 shell 中匯出的環境變數
1. `.env` 檔案中的變數

例如，若 `.env` 檔案設定了 `OPENSEARCH_FILENAME=test`，而您執行命令時使用了 `--filename report` 選項，則報表會儲存為 `report.pdf`。

## 範例：使用 .env 檔案請求報表

下列 `.env` 檔案指定了 URL、報表檔案名稱及認證資訊：

```
OPENSEARCH_URL="<dashboards-url>"
OPENSEARCH_FILENAME=daily-traffic
OPENSEARCH_USERNAME=<username>
OPENSEARCH_PASSWORD=<password>
```

若要使用 `.env` 檔案中的值請求 PNG 報表，請在包含該檔案的目錄中執行下列命令：

```bash
opensearch-reporting-cli --format png --auth basic
```
{% include copy.html %}

報表會儲存至目前目錄，檔名為 `daily-traffic.png`。

## 使用 SMTP 透過電子郵件傳送報表

若要使用 SMTP 透過電子郵件傳送報表，請在您的 `.env` 檔案中設定下列變數：

```
OPENSEARCH_TRANSPORT=smtp
OPENSEARCH_SMTP_HOST=<smtp-host>
OPENSEARCH_SMTP_PORT=<smtp-port>
OPENSEARCH_SMTP_SECURE=true
OPENSEARCH_SMTP_USERNAME=<smtp-username>
OPENSEARCH_SMTP_PASSWORD=<smtp-password>
OPENSEARCH_FROM=<sender-email>
OPENSEARCH_TO=<recipient-email>
```

接著執行下列命令：

```bash
opensearch-reporting-cli --url '<dashboards-url>'
```
{% include copy.html %}

若您的 SMTP 伺服器不需要驗證，請省略 `OPENSEARCH_SMTP_USERNAME` 和 `OPENSEARCH_SMTP_PASSWORD`。

## 使用 Amazon SES 請求附有報表的電子郵件

若要使用 Amazon SES 作為電子郵件傳輸方式，須符合下列先決條件：

- 寄件者的電子郵件地址必須經過 [Amazon SES](https://aws.amazon.com/ses/) 驗證。
- Reporting CLI 會從您的 AWS 組態讀取 AWS 認證資訊及 AWS 區域。若要使用 [AWS 命令列介面 (AWS CLI)](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-welcome.html) 設定這些項目，請參閱《AWS 命令列介面使用者指南》中的[設定 AWS CLI 的設定](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html)。
- AWS 認證資訊必須授予 `ses:SendRawEmail` 權限：

  ```json
  {
    "Statement": [
      {
        "Effect": "Allow",
        "Action": "ses:SendRawEmail",
        "Resource": "*"
      }
    ]
  }
  ```

下列命令會請求一封附有報表的電子郵件：

```bash
opensearch-reporting-cli --url '<dashboards-url>' --transport ses --from <sender-email> --to <recipient-email>
```
{% include copy.html %}

或者，您也可以在 `.env` 檔案中設定 `OPENSEARCH_TRANSPORT`、`OPENSEARCH_FROM` 和 `OPENSEARCH_TO`，然後只提供 URL：

```bash
opensearch-reporting-cli --url '<dashboards-url>'
```
{% include copy.html %}

## 自訂電子郵件

若要變更電子郵件的主旨與內文，請使用 `--subject` 和 `--note` 選項，或使用 `OPENSEARCH_EMAIL_SUBJECT` 和 `OPENSEARCH_EMAIL_NOTE` 變數。若要變更電子郵件的版面配置，請編輯 Reporting CLI 安裝目錄中的 `src/views/index.hbs` 範本。

## 疑難排解

若要解決 **MessageRejected: Email address is not verified** 錯誤，請參閱 AWS 知識中心的[為什麼我從 Amazon SES 收到 400「message rejected」錯誤，並顯示「Email address is not verified」訊息？](https://repost.aws/knowledge-center/ses-554-400-message-rejected-error)。
