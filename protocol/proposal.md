# 研究テーマ提案シート：在宅勤務強度（ハイブリッド vs. フルリモート）と離職意図・職務満足・WFC

* **ID**: `004`
* **作成日**: 2026年12月20日
* **ステータス**: `spun-out`（個別リポジトリ移行完了）
* **スピンアウト先リポジトリ**: [`netch-git/wfh-intensity-retention-meta`](https://github.com/netch-git/wfh-intensity-retention-meta)
* **前提条件**: **追加アンケート・独自実験・有料DBは一切不要**（0円運用可能な多層メタ分析＋欧米公開パネルデータ統合検証）
* **基本ルール**: [`netch-git/paper-template`](https://github.com/netch-git/paper-template) 準拠

---

## 1. 仮タイトルと投稿候補ジャーナル（個人単著・追加費用0円前提）

* **仮タイトル（日本語）**：ハイブリッド勤務とフルリモート勤務は離職意図・職務満足・ワークファミリー葛藤に異なる効果をもたらすか：在宅勤務強度を軸とした多層メタ分析と欧米公開パネルデータの統合検証
* **仮タイトル（英語）**：*Does Work-From-Home Intensity Drive Divergent Effects on Retention, Job Satisfaction, and Work-Family Conflict? A Multilevel Meta-Analysis Integrated with Cross-National Remote-Work Open Data*

| ジャーナル名（出版社） | 方法論・スコープ適合性 | 出版形態・APC目安 |
| :--- | :--- | :--- |
| **Journal of Applied Psychology** / **Human Resource Management Review** | 組織行動・Teleworkの中核誌。Gajendran & Harrison (2007) をポストコロナ・ハイブリッド勤務時代（2020–2026年）へ更新する位置づけが明確に評価される。 | **ハイブリッド**（購読型は **APC 0円**） |
| **Technological Forecasting and Social Change** / **Journal of Business Research**（Elsevier） | 働き方のデジタル化・地域/産業別の不均質性・ジェンダーや雇用形態による格差を扱う実証研究と好相性。 | **ハイブリッド**（購読型は **APC 0円**） |
| **Social Science Japan Journal**（Oxford Academic） | 日本・東アジア文脈（正規 vs. 非正規、ジェンダー規範）を軸にする場合の有力候補。Araki (2025) の直接的な発展研究として位置づけやすい。 | **ハイブリッド**（購読型は **APC 0円**） |

（※APCや最新のOA規定・AI利用開示ポリシーは投稿前に各誌の公式Author Guidelinesで確認すること。）

---

## 2. 新規性・リサーチギャップ、RQと仮説モデル

### リサーチギャップと新規性
1. **「在宅勤務の有無」から「強度（週1–2日 vs. 週3–5日）」への理論転換**：古典的メタ分析（Gajendran & Harrison, 2007）は週2.5日を境に同僚関係への負の影響が現れると示したが、コロナ前サンプルが対象。近年の大規模RCT（Bloom et al., 2024）では週2日のハイブリッド勤務が業績を損なわず離職率を約3分の1低減した一方、フルリモート勤務による孤独・心理的負荷の増加や、ポストコロナ期の「柔軟性喪失（RTO義務化）」をめぐる知見が交錯している。
2. **雇用形態・ジェンダー・文化圏による効果逆転**：日本のパネル分析（Araki, 2025）では、2020年から2023年にかけてテレワークが職務満足に与える正の効果が全体として縮小（ATT: 0.693 → 0.181）した一方、非正規労働者では逆に大きな正の効果が発現した。こうした「時期 × 制度 × 労働者属性」の異質性を、国際公開データ（Eurostat / SWAA）と横断メタ回帰で統合検証した研究は限られている。

### リサーチクエスチョン（RQ）
* **RQ1（強度・非線形効果）**：在宅勤務の頻度（ハイブリッド vs. フルリモート）は、職務満足度・離職意図・ワークファミリー葛藤（WFC）・ワークストレスに対して非線形（逆U字または閾値型）の統合効果量を持つか。
* **RQ2（時期・文脈による変動）**：2020–2021年（強制在宅期）と2022–2026年（任意・ハイブリッド定着期／RTO期）で、在宅勤務から職務満足・離職意図への効果量は有意に変化したか。
* **RQ3（マクロ整合性）**：欧米各国の在宅勤務普及率の推移（Eurostat `lfsa_ehomp` / WFH Research SWAA）と、各一次研究の調査国・調査年における効果量の異質性はどのように対応するか。

### 主要仮説
* **H1**：ハイブリッド勤務（週1–3日）は、フルリモート勤務（週4–5日）と比較して、職務満足の向上・離職意図の低下に対してより一貫した正の効果を示す。
* **H2**：ワークファミリー葛藤（WFC）への効果は地域・文化圏（欧米 vs. 東アジア）によって方向が異なり、東アジア圏では境界の曖昧化による葛藤増幅が生じる。
* **H3**：強制在宅期（2020–2021年）に比べ、任意選択・ハイブリッド定着期（2022–2026年）では在宅勤務の満足度向上効果が縮小する一方、自律性・選択権を伴う研究ほど正の効果量を維持する。

---

## 3. オープンデータ × メタ分析のデータ設計

### オープンデータ（すべて無料公開・CSV/Excel取得可）

| データセット名（提供機関） | 公式URL | 観測単位・期間 | 用途 |
| :--- | :--- | :--- | :--- |
| **Eurostat: Employed persons working from home by professional status (`lfsa_ehomp`)** | https://ec.europa.eu/eurostat/databrowser/view/lfsa_ehomp/default/table | 欧州各国の年次パネル（総就業者に占める在宅勤務者比率、通常/時々別、雇用形態別、2026年12月更新） | メタ回帰における国×年レベルの在宅勤務普及率（常態化指標）として結合 |
| **U.S. Survey of Working Arrangements and Attitudes (SWAA / WFH Research)** | https://wfhresearch.com/data/ | 米国における月次在宅勤務率・希望日数・雇用主計画の時系列データ（毎月5日更新、Excel/JSON無料DL可、匿名化ミクロデータも登録制取得可） | コロナ禍〜RTO期の「強制 vs. 希望・選択の乖離」を時系列ベンチマークとして検証 |

### メタ分析設計（PRISMA 2020準拠・0円運用）
* **検索データベース**：OpenAlex API、Semantic Scholar、PubMed/PMC、Crossref、J-STAGE、PsyArXiv（有料DB非アクセスによる網羅性の限界は Limitations に明記）。
* **英語検索クエリ例**：
  ```text
  ("telework*" OR "telecommut*" OR "remote work" OR "work from home" OR "hybrid work")
  AND
  ("job satisfaction" OR "turnover" OR "retention" OR "work-family conflict" OR "burnout")
  AND
  ("survey" OR "experiment" OR "RCT" OR "longitudinal" OR "correlation")
  ```
* **組み入れ基準**：(1) 2005–2026年公表の定量的実証研究（RCT・縦断・横断調査）、(2) 雇用労働者を対象とし在宅勤務の頻度・区分が判別可能であること、(3) 相関係数 $r$、平均・標準偏差、または変換可能な $t$ / $F$ / 回帰係数と標本サイズ $N$ が報告されていること。
* **除外基準**：質的研究・レビュー論文、学生課題・無職者対象、同一データセットの重複報告、統計量欠損で補完不可の研究。

---

## 4. 統計解析プロトコル（Python / R 再現設計・Colab CPU対応）

1. **3水準メタ分析と非線形モデレーター検定（R `metafor` + `clubSandwich`）**
   * Fisher の $z$（相関）または Hedges' $g$（群間比較：ハイブリッド vs. 出社、フルリモート vs. 出社）に統一し、REML推定による3水準ランダム効果モデル＋CR2補正を適用。
   * モデレーター：在宅勤務日数（カテゴリおよび連続量・二乗項）、調査時期（プレコロナ／2020–2021／2022–2026）、強制性（強制 vs. 任意）、地域（欧米 vs. 東アジア）、雇用形態・研究デザイン（RCT/縦断 vs. 横断）。
   * 異質性・出版バイアス検証：$Q$ 検定、水準別 $I^2$、$\tau^2$、95%予測区間、Contour-enhanced Funnel Plot、多層対応 Egger 検定、Trim-and-Fill法、査読区分別感度分析。
2. **マクロ指標とのクロスレベル結合**
   * 欧州研究は `lfsa_ehomp` の該当国・年データ、米国研究は SWAA の月次平均在宅勤務率と突合し、「社会全体で在宅勤務が普及すると個人の満足度プレミアムが減衰するか（希薄化仮説）」を検定する。

---

## 5. 裏取り済みの主要先行研究（APA第7版準拠）

1. Araki, S. (2025). Heterogeneous effects of telework on job satisfaction across gender and employment precarity: Evidence from postpandemic Japan. *Social Science Japan Journal*, *28*(1), jyaf004. https://doi.org/10.1093/ssjj/jyaf004
2. Bloom, N., Han, R., & Liang, J. (2024). Hybrid working from home improves retention without damaging performance. *Nature*, *630*(8018), 920–925. https://doi.org/10.1038/s41586-024-07500-2
3. Gajendran, R. S., & Harrison, D. A. (2007). The good, the bad, and the unknown about telecommuting: Meta-analysis of psychological mediators and individual consequences. *Journal of Applied Psychology*, *92*(6), 1524–1541. https://doi.org/10.1037/0021-9010.92.6.1524

---

## 6. 想定される査読者の指摘と事前対策

* **「2020–2021年の強制ロックダウン研究と、近年の任意ハイブリッド研究を混ぜてよいのか？」**
  → 時期 × 強制性（Forced vs. Voluntary）のサブグループ解析を主結果に据え、プール値だけでなく層別効果量を並記する。
* **「自己選択バイアス（もともと満足度の高い職種・層ほど在宅勤務を選びやすい）」**
  → 研究デザイン（RCT／縦断・PSM等の準実験 vs. 横断調査）をコーディングして層別比較し、因果推定デザインのみに絞った感度分析を提示する。
* **「個人単著でのスクリーニング信頼性は確保されているか？」**
  → 事前登録した組み入れ基準によるAI補助の一次判定＋著者本人の全件目視確認＋2週間間隔の再コーディングによる自己一致率（Intra-rater reliability）を明記し、AI利用は投稿誌の開示ポリシーに沿って簡潔に記載する。

---

## 7. 最初の一歩（今週着手できる3ステップ）

- [ ] **オープンデータ取得テスト**：Eurostat `lfsa_ehomp` と WFH Research SWAA（Excel/JSON）をダウンロードし、国・年別の在宅勤務率推移グラフを1枚出力する。
- [ ] **先行メタ分析との差分表作成**：Gajendran & Harrison (2007) がカバーしていない「2020–2026年・ハイブリッド区分・強制性フラグ」を軸に、OSF事前登録用のコーディングシート（Excel/CSV）を固める。
- [ ] **パイロット抽出（20本）**：OpenAlex API から上記クエリで候補論文を取得し、Bloom et al. (2024) と Araki (2025) を含む代表20本で効果量変換（$r$ / Hedges' $g$）の欠損率を確認する。
