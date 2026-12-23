# 論文投稿直前チェックリスト（Hands-on Workflow）

Antigravity の利用量を最小化しつつ、Deep Research + Google Colab で投稿直前まで進めるための最短手順です。

## Step 1: Deep Research で一次研究コーディング表を作成
1. [docs/deep_research_prompts.md](./deep_research_prompts.md) の **Prompt 1**（必要に応じ **Prompt 2**）を実行する。
2. 出力された CSV を [data/templates/study_coding_template.csv](../data/templates/study_coding_template.csv) の20列に合わせて保存する（ファイル名: `study_coding.csv`）。
3. `notes` 列に `VERIFY_FROM_PDF` が付いた行は、必ず原論文 PDF / 公開抄録で数値・サンプルサイズ・符号規約を目視確認する。

## Step 2: Google Colab で全パイプラインを実行
1. GitHub 上の [`notebooks/wfh_meta_analysis_colab.ipynb`](../notebooks/wfh_meta_analysis_colab.ipynb) を **Open in Colab** で開く。
2. 最初は `MODE = "pilot"` で疎通確認し、問題なければ `MODE = "full"` に切り替える。
3. Section 4 で `study_coding.csv` をアップロードする（`USE_SYNTHETIC_DEMO = False`）。
4. Section 5 で Crossref API による **全 DOI 実在確認** を通し、`exists == False` の行を修正または除外する。
5. Section 6〜7 を実行し、`audited_outputs/tables/` と `audited_outputs/figures/`（300 DPI）を出力する。
6. （任意）Section 8 の R `metafor` + `clubSandwich` CR2 RVE（3水準モデル）を実行する。
7. Section 9 で `audited_outputs_bundle.zip` をダウンロードし、リポジトリの `audited_outputs/` に展開する。

## Step 3: 文献DB（`references.bib`）と原稿の最終反映
1. 実在確認済みの新規文献を `manuscript/references.bib` に追記する（既存の3件は Crossref 照合済み）。
2. `audited_outputs/tables/` の確定数値と `audited_outputs/figures/` の図表番号を `manuscript/manuscript.qmd` に反映する（手計算や推測数値の記入厳禁）。
3. [docs/deep_research_prompts.md](./deep_research_prompts.md) の **Prompt 3**（最新投稿規定・APC 0円・AI開示ポリシー）と **Prompt 4**（査読者Red-Teamチェック）を実施する。

## Step 4: 投稿ゲート監査（ローカル or Colab）
```bash
# 1. 匿名査読用メタデータを適用
python -m scripts.apply_metadata --mode anonymous

# 2. 原稿品質・AI文体・匿名化チェック（issue_count == 0 になるまで修正）
python -m scripts.audit_manuscript --check-anonymized

# 3. 単体テスト全件パス
python -m unittest discover -s tests -v
```

## Step 5: 提出ビルド
Quarto がインストールされている環境（ローカル PC 等）で最終出力を生成する：
```bash
quarto render manuscript/manuscript.qmd --to docx
quarto render manuscript/manuscript.qmd --to pdf
```
（公開・プレプリント用に戻す場合は `python -m scripts.apply_metadata --mode camera_ready` を実行。）
