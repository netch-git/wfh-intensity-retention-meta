# Deep Research ハンズオン用プロンプト集

Antigravity の利用量（usage）を節約しつつ、PRISMA 2020 に準拠した一次研究抽出・DOI実在確認・投稿規定調査・査読者目線レビューを進めるためのコピペ用プロンプト集です。

---

## Prompt 1: 一次研究リスト収集 & コーディング表ドラフト作成（PRISMA 2020）

ChatGPT Deep Research / Gemini Deep Research / Perplexity Deep Research にそのまま貼り付けて使用してください。

```text
あなたは組織行動学・労働経済学のメタ分析（PRISMA 2020準拠）を支援するリサーチアシスタントです。
以下の条件を満たす、2005年〜2026年出版の定量的実証研究（査読付き論文を中心に、主要ワーキングペーパーも可）を可能な限り網羅的に探索し、コーディング表を CSV 形式で出力してください。

【研究テーマ】
在宅勤務強度（ハイブリッド勤務: 週1〜3日 vs. フルリモート勤務: 週4〜5日 vs. 出社勤務）が以下に与える効果量：
1. job_satisfaction（職務満足度）
2. turnover_intention（離職意図）
3. retention（定着率・離職率低下。符号規約: positive = 定着改善）
4. work_family_conflict（ワークファミリー葛藤。符号規約: positive = 葛藤増加）
5. work_stress_burnout（ワークストレス・バーンアウト。符号規約: positive = 負荷増加）

【組み入れ基準】
- 2005〜2026年公表の定量的実証研究（RCT、縦断パネル、準実験、横断調査）
- 対象は雇用労働者（学生実験・無職者・質的研究・レビュー論文は除外）
- 在宅勤務の頻度・区分（hybrid 1-3日/週 vs full remote 4-5日/週 vs on-site 等）が識別可能
- 相関係数 r、Cohen's d、Hedges' g、t値、F値、Fisher's z のいずれかと標本サイズ N が本文・表から抽出可能

【重要制約（ハルシネーション厳禁）】
- 実在する DOI または公式URL が確認できた論文のみを含めること。記憶で書かないこと。
- 効果量・N が原文で明確に確認できない行は推測で埋めず、notes 列に「VERIFY_FROM_PDF」と明記して空欄にすること。
- 必須の先行研究（Bloom et al., 2024; Araki, 2025; Gajendran & Harrison, 2007 以降のポストコロナ研究）を起点に、引用連鎖（前方引用・後方引用）で欧米だけでなく東アジア（日本・中国・韓国）の研究も必ず含めること。

【出力CSVの厳密な列（config/coding_schema.yaml 準拠）】
study_id,effect_id,authors,year,doi,iso3_country_code,data_collection_year,region,era,mandate_type,study_design,wfh_category,wfh_days_per_week,outcome,effect_metric,effect_value,sample_size,n_treatment,n_control,notes

【許容値】
- region: Western | East_Asia | Other | Multi_Region
- era: pre_covid (<=2019) | forced_covid (2020-2021) | hybrid_rto (2022-2026)
- mandate_type: forced | voluntary | mixed | unknown
- study_design: rct | longitudinal | quasi_experimental | cross_sectional
- wfh_category: hybrid_low (1-2日) | hybrid_mid (2.5-3日) | hybrid_general (1-3日) | full_remote (4-5日) | continuous | binary_any_wfh
- outcome: job_satisfaction | turnover_intention | retention | work_family_conflict | work_stress_burnout
- effect_metric: r | hedges_g | cohens_d | t_stat | f_stat | m_sd_diff | fisher_z

まず 25〜40 行分のCSVブロックを出力し、続けて各論文の「除外判断が必要な曖昧点」「PDF本文で人間が最終確認すべき統計量」を箇条書きで報告してください。
```

---

## Prompt 2: 文献の追加収集（東アジア・RTO期・離職意図特化）

欧米・職務満足度に偏った場合の補完用プロンプトです。

```text
2020年〜2026年に出版された、以下のいずれかを満たす定量的実証研究を追加で15〜25本探索してください。
1. 日本・韓国・中国・台湾・シンガポール等の東アジア圏におけるテレワーク／ハイブリッド勤務と離職意図・職務満足度・WFCの実証研究（J-STAGE、SSRN、英語査読誌）
2. 2022年〜2026年の RTO（Return-to-Office）義務化や任意ハイブリッド制度の選択権と離職率・満足度を扱った RCT・準実験・縦断研究

出力は Prompt 1 と同じ20列の CSV 形式とし、すべての行に検証済みの DOI または公式URLを付与してください。効果量が不確実な場合は推測せず `notes` に `VERIFY_FROM_PDF` と記載してください。
```

---

## Prompt 3: 投稿候補ジャーナルの最新 Author Guidelines / APC / AI開示ポリシー監査

投稿先の最終決定前に実行してください。

```text
以下の投稿候補ジャーナルについて、公式サイト（Author Guidelines / Open Access / AI Policy ページ）の最新情報（2026年時点）を確認し、比較表で整理してください。

1. Journal of Applied Psychology (APA)
2. Human Resource Management Review (Elsevier)
3. Technological Forecasting and Social Change (Elsevier)
4. Journal of Business Research (Elsevier)
5. Social Science Japan Journal (Oxford Academic)

【確認項目】
- 購読型（Subscription / Hybrid Non-OA）で APC 0円 投稿が可能か
- 抄録（Abstract）の語数上限・構造化の要否
- 本文の語数上限またはページ制限
- ダブルブラインド査読（匿名化）の要否と匿名化対象（謝辞・GitHub URL・著者情報等）
- 引用スタイル（APA第7版 / Harvard / Vancouver 等）
- 生成AI利用開示ポリシー（どのセクションに・何を明記する必要があるか）
- メタ分析・システマティックレビューに対する追加提出物（PRISMAチェックリスト、コード・データ公開義務、事前登録推奨など）
- 各項目の根拠となる公式URL（必ず確認できたもののみ）
```

---

## Prompt 4: 想定査読者（Red-Team）レビュー

Google Colab で解析を回し、`manuscript/manuscript.qmd` に数値を反映した後の最終チェック用です。

```text
あなたは Journal of Applied Psychology / Social Science Japan Journal の厳格な査読者です。
以下の論文原稿（特に Methods・Results・Limitations）を精査し、リジェクト理由となり得る致命的リスクと、メジャーリビジョンで必ず問われる論点を指摘してください。

重点監査観点：
1. 2020–2021年（強制在宅期）と 2022–2026年（任意ハイブリッド／RTO期）のプール妥当性
2. 自己選択バイアスへの対処（RCT/準実験 vs 横断調査の層別比較は十分か）
3. 同一データセット・同一論文からの複数効果量の依存性（3水準モデル＋CR2補正の妥当性）
4. 単著でのスクリーニング信頼性・AI補助開示の透明性
5. 欧米公開マクロデータ（Eurostat lfsa_ehomp / SWAA）と一次研究効果量のクロスレベル生態学的誤謬（Ecological Fallacy）リスク
6. 効果量の符号規約（job_satisfaction vs turnover_intention vs retention vs WFC）の解釈ミスがないか

各指摘について「重要度（High/Medium/Low）」「具体的な該当箇所」「原稿修正案（英語1〜3文）」の形式で出力してください。

[ここに manuscript.qmd の該当本文を貼り付ける]
```

---

## Prompt 5: Crossref / OpenAlex 実在確認のワークフロー

Deep Research が出力した DOI は、**必ず** ローカルまたは Google Colab 上で以下を実行して100%実在確認してから `manuscript/references.bib` に登録してください。

```bash
python -m scripts.verify_doi 10.1093/ssjj/jyaf004 10.1038/s41586-024-07500-2
```
