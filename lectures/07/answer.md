# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：`Plan: 36 to add, 0 to change, 0 to destroy.`
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text
  # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "97za2F2JQ5p2DkQFhVZZKgsRebHPG5rElraaqnXIPoM="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

- STEP 4 の apply の最後の行：`Apply complete! Resources: 36 added, 0 changed, 0 destroyed.`
- STEP 4 の `cloudfront_distribution_id`：`E299VKBUV841MZ`
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：`HTTP/2 401`
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

```text
2026-12-14T05:02:21.137000+00:00 2026/12/14/[$LATEST]329a2104fb0e4c1e9201090c52d55aa3 Using model: us.amazon.nova-lite-v1:0
2026-12-14T05:02:22.462000+00:00 2026/12/14/[$LATEST]329a2104fb0e4c1e9201090c52d55aa3 Bedrock response: {"output": {"message": {"content": [{"text": "日本は、東京を首都とする政令指定都市です。東京は、東京都の県都であり、日本の政治、経済、文化の中心地となっています。東京は、世界の大都市の一つであり、多数の観光客が訪れる人気の目的地です。東京には、多くの歴史的建造物、博物館、公園、ショッピング街、レストランなどがあります。また、東京は、活気ある都市生活と多様な文化を提供し、日本を代表する都市の一つとなっています。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 5, "outputTokens": 107, "totalTokens": 112, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-14T05:02:22.478000+00:00 2026/12/14/[$LATEST]329a2104fb0e4c1e9201090c52d55aa3 REPORT RequestId: 1ba036fe-fc67-4316-8dce-02c4e88b6305	Duration: 3152.13 ms	Billed Duration: 3446 ms	Memory Size: 128 MB	Max Memory Used: 90 MB	Init Duration: 292.88 ms
```

- 気づき・疑問：
  - STEP 1 の `converse` で自分のアカウントの Bedrock が使えたため、共有の Bedrock には切り替わらなかった（ログに `Switching` の行は出ていない）。
  - plan の段階で `publish = false`・`timeout = 30`・環境変数の `MODEL_ID` などが確定値で見え、`version` や `arn` は `(known after apply)` になる。何が apply しないと決まらないかが plan から読み取れる。
  - 401 は API Gateway の Cognito オーソライザーが返すため、Lambda のログには何も残らない。「ログに無い＝リクエストが来ていない」とは限らないので、401/403 の調査は API Gateway 側（アクセスログ等）を見る必要がある。
  - 最初の呼び出しは `Init Duration: 292.88 ms` のコールドスタートが加わっていた。実行時間の大半（約 3 秒）は Bedrock の生成待ち。

## 宿題

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：発展2（2-1 の手順 1〜7。基礎・実装・発展1 の記録は未記入）
- やったこと：Lambda にエイリアス `live` を作り、API Gateway がエイリアス経由で呼ぶ構成にした。Green（モデルを nova-micro にしたバージョン 2）に 10% を流して確かめ、全体を切り替えてから、バージョン 1 に切り戻した。AWS CLI でエイリアスを直接変えたときのドリフトを plan で確かめ、コードにそろえた
- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：
- AI ツールを使った箇所と、自分で確かめた範囲：
  - 2-1 の手順 1（エイリアス化）は自分で行った。手順 3 以降（カナリアの apply、呼び出しとログの集計、切り替え、切り戻し、ドリフトの確認）は、VS Code の GitHub Copilot（エージェント）にコマンドを実行させ、判断の基準・カナリアの apply・切り替えの apply・そろえる先は自分で決めて承認した。発展2 の記録の下書きも AI が書いた
  - 自分で確かめた範囲：各段階の plan の内容（削除・置き換えがないこと）、カナリアの集計表と基準との照らし合わせ、切り替え後・切り戻し後の呼び出し結果
- 気づき・疑問：
  - 切り替え・切り戻しはエイリアスの指す先を変えるだけなので、Lambda の作り直しも API Gateway の変更も要らず、エイリアスの更新自体は 1 秒で終わる。Terraform 経由だと plan と apply の準備で 30 秒ほどかかる
  - `terraform.tfvars` の `model_id` を変えても、利用者に届くのはエイリアスが指すバージョンの設定。どのモデルで動いているかは tfvars ではなくログの `Using model:` で確かめる必要がある

### 実装 の記録

<!-- 実装まで進んだら書きます。 -->

- 変更したところと理由：
- plan の差分（最後の行と、変わるリソース）：
- 変更の前後の結果（同じ質問での違い）：
- 戻し方と、戻した結果：

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：
- API の仕様（認証・リクエストとレスポンスの形）：
- API キーの渡し方：
- 観測した失敗と、その原因・修正の根拠：
- 動作の結果（Lambda のログなど）：
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：
  - Green のエラーが 0 件、Green の応答時間（コールドスタートを除く `Duration`）が Blue の 2 倍を超えない、Green の回答が質問に沿っている（ログの `Bedrock response` で確認）。すべて満たせば切り替え、1 つでも満たさなければ切り戻す
  - Green が 3 件未満なら、30 回の呼び出しをもう一度行う（最大 3 回まで）
- 2-1 Green の変更：`terraform.tfvars` の `model_id` を `us.amazon.nova-lite-v1:0` → `us.amazon.nova-micro-v1:0`（Blue = バージョン 1、Green = バージョン 2）
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
  - エイリアス化：`Plan: 3 to add, 3 to change, 2 to destroy.`
  - カナリア（`stable_version = "1"`、`canary_weight = 0.1`）：`Plan: 0 to add, 2 to change, 0 to destroy.`（`aws_lambda_function.chat` の `MODEL_ID` が nova-micro に変わり `version = "1" -> (known after apply)`、`aws_lambda_alias.live` に `routing_config` が追加。`function_version` は `1` のまま）
  - 切り替え（`stable_version = "2"`、`canary_weight = 0`）：`Plan: 0 to add, 1 to change, 0 to destroy.`（`function_version = "1" -> "2"`、`routing_config` の `"2" = 0.1` が削除）
  - 切り戻し（`stable_version = "1"`）：`Plan: 0 to add, 1 to change, 0 to destroy.`（`function_version = "2" -> "1"`）
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：

| バージョン | 回数（30 回中） | エラー | `Using model:` | 応答時間（コールドスタートを除く Duration） | コールドスタート | 回答（`Hello`） |
|---|---|---|---|---|---|---|
| 1（Blue） | 26 | 0 | `us.amazon.nova-lite-v1:0` | 平均 665 ms（25 件、最大 1450 ms） | 2575 ms（1 件） | `end_turn`、出力 50〜71 トークン |
| 2（Green） | 4 | 0 | `us.amazon.nova-micro-v1:0` | 平均 383 ms（3 件、最大 393 ms） | 2336 ms（1 件） | `end_turn`、出力 32 トークン（"Hello! How can I assist you today? …"） |

  - 30 回すべて `statusCode: 200`、`FunctionError` なし、ログに `Error` の行なし。Green が 4 件で、基準の 3 件以上を満たしたので追加の呼び出しはしなかった
  - Green（micro）は Blue（lite）より回答が短く（32 対 50〜71 トークン）、応答も速かった
- 2-1 切り替えたか、切り戻したか、その理由：基準（エラー 0 件、応答時間が Blue の 2 倍以下（約 0.58 倍）、回答が質問に沿っている）をすべて満たしたので切り替えた。切り替え後の 30 回の呼び出しは、すべてバージョン 2 だった。そのあと手順 6 として、バージョン 1 に切り戻した（切り戻し後の 10 回はすべてバージョン 1）
- 2-1 切り戻しにかかった時間：Terraform では、plan が約 16 秒、apply が約 12 秒で合計約 30 秒（エイリアスの更新そのものは `Modifications complete after 1s`。残りは provider の初期化と state の読み書き・リフレッシュ）。AWS CLI の `update-alias` は約 1.5 秒。※手順 6 の 1 回目は計測コマンドの失敗で時間を取れなかったので、手順 7 で同じ `function_version = "2" -> "1"` の apply をしたときに測った値
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
  - `aws lambda update-alias --function-name simplechat-chat --name live --function-version 2` のあとの plan は `function_version = "2" -> "1"`、`Plan: 0 to add, 1 to change, 0 to destroy.` で、実物とコードのずれ（ドリフト）として出た
  - コード（`stable_version = "1"`）にそろえ、`terraform apply` のあとの `terraform plan` で `No changes.`、呼び出し 5 回がすべてバージョン 1 になることを確かめた
  - 理由：コードを正とすれば、次に誰かが apply したときに意図しない版に戻ることがなく、変更の履歴もコードに残る。緊急時に CLI で切り戻した場合も、その状態を残すならすぐに `terraform.tfvars` を実物に合わせ、plan が `No changes.` になるところまで済ませる必要がある。ドリフトを残したまま別の変更を apply すると、CLI の切り戻しが黙って取り消される
- 2-2 使った AI と、指示（貼り付け）：VS Code の GitHub Copilot（エージェント）。問題文の指示の例は使わず、`課題の発展2の続きをできますか？` とだけ指示した。そのため、2-2 の手順（Green を 2-1 と違う変更にする、ルールを指示で与える）とは異なり、2-1 の手順 3 以降を AI に行わせ、AI が止まったところで承認した記録として書く
- 2-2 ① デプロイの報告と、自分の判断：AI は、実行先のロールが `AWSReservedSSO_Student_` であること（ID は出さない）、plan が `Plan: 0 to add, 2 to change, 0 to destroy.`（`MODEL_ID` が nova-micro に変わり新しいバージョンができる、エイリアスは `1` のまま `routing_config` が追加、削除・置き換えなし）を報告し、判断の基準を先に決めるよう求めた。基準を決めてから、適用を承認した
- 2-2 ② カナリアの状況の報告と、自分の判断：AI は、バージョン 1 が 26 回・バージョン 2 が 4 回、エラー 0 件、応答時間の平均（Blue 665 ms、Green 383 ms、コールドスタートを除く）、Green の回答が `end_turn` で質問に沿っていることを表にし、基準をすべて満たすので切り替えを提案した。ログの `Bedrock response` の本文と `stopReason` まで見ていたので、確かめ方は足りていると判断し、切り替えを承認した
- 2-2 ③ 切り替えの報告と、自分の判断：AI は、plan が `function_version = "1" -> "2"`、`routing_config` の削除、`Plan: 0 to add, 1 to change, 0 to destroy.` であることを報告した。適用を承認し、適用後の 30 回の呼び出しがすべてバージョン 2 であることを確かめて完了とした
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：
  - ② の承認を求めるメッセージに、「v2 24 calls? No —」という書きかけの誤った数字が混ざっていた（正しくは 4 回）。報告だけでなく、コマンドの出力そのものを見る必要があると分かった
  - 切り戻し（手順 6）の apply と、CLI でエイリアスを直接変える操作（手順 7）は、承認を求めずに実行した。問題文の手順にある作業だったが、③ の承認の範囲を超えていた。指示でルールを与えていなかったことも原因
  - 手順 6 の時間の計測は、`bc` が無いためにコマンドが失敗した。AI はそれに気づき、手順 7 の同じ切り戻しで測り直した
  - 自分で行った手順 1 と比べて、コマンドの実行と集計は速かったが、どこで止めるかを指示で決めておかないと、AI は承認なしで本番の状態を変える操作まで進んでしまう

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：済
- `terraform destroy` の最後の行：`Apply complete! Resources: 0 added, 0 changed, 37 destroyed.`（`terraform plan -destroy -out=destroy.tfplan` で削除対象を確かめてから、`terraform apply destroy.tfplan` で削除した。発展2 のエイリアス `live` の分、STEP 4 の 36 より 1 つ多い）
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：`バケット simplechat-tfstate-<ACCOUNT_ID>-us-east-1 を削除しました。`
- 発展1 の Secrets Manager のシークレット（`simplechat/gemini-api-key`）も `delete-secret --force-delete-without-recovery` で削除した。S3・CloudFront・Lambda・API Gateway・Cognito・CloudWatch Logs・Secrets Manager・IAM ロールに、リソースが残っていないことを AWS CLI で確かめた
