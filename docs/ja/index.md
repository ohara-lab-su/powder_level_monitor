# Powder Level Monitor

[![English](https://img.shields.io/badge/lang-en-red)](https://ohara-lab-su.github.io/powder_level_monitor/en/) [![日本語](https://img.shields.io/badge/lang-ja-yellow)](https://ohara-lab-su.github.io/powder_level_monitor/ja/)

[![GitHub](https://img.shields.io/badge/GitHub-repository-black)](https://github.com/ohara-lab-su/powder_level_monitor) [![GitHub Pages](https://img.shields.io/badge/GitHub-Pages-blue)](https://ohara-lab-su.github.io/powder_level_monitor/ja/) [![Ohara Lab](https://img.shields.io/badge/Ohara-Lab-green)](https://ohara-lab-su.github.io/ja/)

Webカメラの画像から瓶内の粉面を検出し、基準面（Baseline）からの変位を測定します。

## ローカルGUIで測定する

カメラを接続したPCで gRPC サーバーを起動せずに測定できます。
Python 3.10 以上でパッケージと依存関係を導入し、ソースのルートで実行します。

```bash
python examples/monitor_gui_local.py
```

1. 「ROI設定開始」を押し、左上、右上、右下、左下の順に四隅をクリックします。
2. 「ROI登録」を押します。登録すると前の基準面は解除されます。
3. 青い検出線が実際の粉面と一致したら「Baseline設定」を押します。
4. 「測定開始」を押し、赤い基準線からの変位を確認します。

「測定停止」で測定を止め、ウィンドウを閉じるとカメラを解放します。
緑線は登録済み、黄線は編集中の ROI です。粉面の低下を正とし、% は補正画像の高さ
720 px に対する変位の割合です。mm 表示には実寸に合う `measure_height_mm` が必要です。
検出に失敗した場合は表示値を使わず、検出状態と元画像を確認してください。

遠隔操作には従来の `examples/run_server.py` と `examples/monitor_gui.py` を使います。

## ソースからの導入

展開したソースのルートで実行します。

```bash
python -m pip install .
```

---
```{toctree}
:maxdepth: 2
:caption: 目次

tutorials
api/modules
```
---

## 主な機能

- OpenCV によるカメラ画像取得
- 四角形 ROI の設定と透視変換
- 粉面位置の検出
- Baseline の設定・取得・解除
- 粉面減少量の pixel・mm・比率による取得
- 測定開始・停止と状態取得
- `grpc_frame` による透過 RPC
- EventBus による JPEG 画像ストリーミング
- PySide6 による監視 GUI
- gRPC を使わないローカル実行


## 構成

```text
ローカル処理
    ImageStream
        └── カメラ接続・画像取得

    PowderControlDeviceClass
        └── ROI・Baseline・測定結果の管理と検出器の呼び出し

gRPC 公開層
    PowderLevelGrpcService
        ├── ImageStream
        └── PowderControlDeviceClass

クライアント
    PowderLevelGrpcClient
        ├── Control.Call による透過 RPC
        └── Events.Subscribe による画像購読
```

## 各クラスの責務

### `ImageStream`

カメラとの接続、フレーム取得、最新画像の保持、JPEG 変換および EventBus への画像配信を担当します。

カメラ取得自体は gRPC に依存しません。EventBus は `_set_event_bus()` で外部から設定された場合だけ使用されます。

### `PowderDetector`

`powder_detector.py` の `PowderDetector` は、画像と ROI、検出条件から粉面の位置を求める。
カメラの接続と画像取得は `ImageStream`、基準面と測定状態の管理は `PowderControlDeviceClass` が行う。

### `PowderControlDeviceClass`

次の粉面測定処理を担当します。

- ROI の保持
- `PowderDetector` の呼び出しと検出結果の受け取り
- Baseline の保持
- 測定開始・停止
- pixel から mm への換算
- 測定結果およびエラー状態の管理

画像は同一プロセス内の `ImageStream.get_latest_frame()` から直接取得します。測定処理のために画像を gRPC で送受信することはありません。

### `PowderLevelGrpcService`

`ImageStream` と `PowderControlDeviceClass` の公開メソッドを gRPC 経由で利用可能にするサービス層です。

このクラスは測定アルゴリズムを持たず、ローカル制御クラスへの委譲と EventBus の接続を担当します。

### `PowderLevelGrpcClient`

`grpc_frame.grpc_client.GrpcClient` を継承する同期クライアントです。

`PowderLevelGrpcService` の公開メソッドは、`grpc_frame` の自動ディスパッチによりクライアントから呼び出せます。

## 測定の流れ

```text
カメラ
  ↓
ImageStream
  ↓ get_latest_frame()
PowderControlDeviceClass
  ↓
ROI透視変換
  ↓
粉面検出
  ↓
Baselineとの差分計算
  ↓
get_measurement()
```

## 測定結果

`get_measurement()` は辞書を返します。主な項目は次のとおりです。

| キー | 内容 |
|---|---|
| `measuring` | 測定中かどうか |
| `current_detected` | 現在の粉面を検出できたか |
| `baseline_set` | Baseline が保持されているか |
| `baseline_detected` | Baseline の描画座標を保持しているか |
| `level_y` | 透視変換後の現在粉面位置 |
| `baseline_level_y` | 透視変換後の Baseline 位置 |
| `line_left` | 元画像上の現在粉面ライン左端 |
| `line_right` | 元画像上の現在粉面ライン右端 |
| `baseline_line_left` | 元画像上の Baseline ライン左端 |
| `baseline_line_right` | 元画像上の Baseline ライン右端 |
| `decrease_px` | Baseline からの減少量（pixel） |
| `decrease_mm` | Baseline からの減少量（mm） |
| `decrease_ratio` | 補正画像高さに対する減少比 |
| `last_error` | 直近の検出・操作エラー |

## サーバー起動

`examples/run_server.py` は、カメラ番号、待受アドレス、ポート、メッセージサイズを次の値で初期化する。

```python
GRPC_HOST = "0.0.0.0"
GRPC_PORT = 50051
CAMERA_ID = 0
MAX_MESSAGE_MB = 64
```

サーバーを起動します。

```bash
python examples/run_server.py
```

サーバー起動時にカメラ取得と粉面処理ループが開始されます。画像の EventBus 配信は、クライアントが `start_stream()` を呼ぶまで開始されません。

## gRPC GUI 起動

```bash
python examples/monitor_gui.py
```

GUI では次の操作を行えます。

- ROI 設定開始
- ROI 送信
- 未送信 ROI のクリア
- Baseline 設定
- Baseline クリア
- 測定開始
- 測定停止

ROI は、画像上で次の順序に4点を指定します。

```text
左上 → 右上 → 右下 → 左下
```

## CLI

操作ごとに独立したクライアントサンプルを使用します。

```text
status_client.py
measurement_client.py
set_roi_client.py
get_roi_client.py
set_baseline_client.py
get_baseline_client.py
start_measurement_client.py
stop_measurement_client.py
```

詳しい操作手順は [チュートリアル](tutorials.md) を参照してください。

## 依存関係

主要な依存パッケージは次のとおりです。

- OpenCV
- NumPy
- grpcio
- grpc_frame
- x_logger
- PySide6（GUI 使用時）

## バージョン

初期リリース: `v0.0.0`

## 0.0.x系と0.1.x系の設計変更

0.0.x系では測定制御クラスが画像認識の内部処理を直接持っていた。0.1.x系では認識処理を `PowderDetector` に分離し、測定制御は検出結果の管理とBaseline・変位計算に集中する。ローカルテストでは同じ制御クラスを直接呼び出し、本運転ではgRPCクライアントからサービスを介して呼び出す。遠隔操作には `grpc_frame` を使う。詳細はリポジトリのREADMEおよびCHANGELOGを参照。

## 責務と依存関係

```text
ローカル: 直接呼び出し ─┐
                       ├─> PowderControlDeviceClass ─> PowderDetector
本運転: gRPCクライアント ─> PowderLevelGrpcService ─┘           ↑
                                       │                       │
                                       └─> ImageStream ─> Webカメラ
```

- `ImageStream`（`image_stream.py`）はカメラに接続し、最新画像の取得、保持、配信を行う。
- `PowderControlDeviceClass`（`powder_monitor_ctrl.py`）は ROI、基準面、測定状態を保持し、検出位置から変位を計算する。
- `PowderDetector`（`powder_detector.py`）は BGR 画像の ROI を補正し、二値化と直線近似によって粉面を求める。
- `ControlValues`（`data_control_values.py`）は二値化の方式、閾値、解析範囲などの設定を保持する。
- `SurfaceDetection`（`data_surface_detection.py`）は解析領域で求めた直線の情報を保持する。
- `PowderLevelGrpcService` と `PowderLevelGrpcClient` は `grpc_frame` を介して操作と測定結果を受け渡す。

## 検出器の入出力契約

`PowderDetector.detect(frame, roi_points, controls)` は、BGRのNumPy画像、原画像上のROI四隅（左上→右上→右下→左下）、`ControlValues` を受け取り、
`(SurfaceDetection | None, 補正画像上の中心Y | None, 元画像上の左端点 | None, 元画像上の右端点 | None)` を返す。検出失敗時は `(None, None, None, None)` とする。

補正画像の高さ 720 px が `measure_height_mm` に相当する。
粉面が下がると変位は正になる。高さの換算には補正画像上の位置を、
元画像への描画には左右の端点を使う。曲線や領域から代表位置を求める場合も座標系は同じである。

## 現行 `PowderDetector` の画像認識アルゴリズム

0.1.0 で分離した検出器は、0.0.x と同じ手順で粉面を求める。
検出精度は照明、瓶の形状、粉体の色に依存する。実際の測定条件で画像と検出線の位置を照合する。

### 画像座標の補正と解析範囲

`detect(frame, roi_points, controls)` にBGR画像と原画像上のROI四隅を渡す。ROIは左上、右上、右下、左下の順とし、OpenCVの `getPerspectiveTransform()` と `warpPerspective()` で **幅360 px、高さ720 px** の矩形画像へ変換する。これはROI内を一定の解析座標系にそろえるためであり、透視変換だけで実寸の校正が完了するわけではない。さらに `margin_x_ratio`、`margin_y_ratio` に従って周囲を切り落とす。瓶の縁などを解析から外す狙いだが、実際の粉面が除外される可能性もある。

### 粉体候補領域の二値化

切り出したBGR画像をグレースケールへ変換し、CLAHE（局所ヒストグラム均等化）で局所コントラストを補正する。続いてGaussianBlurで平滑化する。`mode=0` はOtsu法の通常二値化、`mode=1` はOtsu法の反転二値化、`mode=2` は手動閾値の通常二値化、`mode=3` は手動閾値の反転二値化である。手動閾値は `manual_threshold`、平滑化カーネルは `blur` で設定する。

二値化した画像では、白（255）を粉体候補とみなす。`open_kernel` によるモルフォロジーのオープニングは小さな白ノイズの除去、`close_kernel` によるクロージングは白領域内の小さな欠損の補完を意図している。いずれもカーネル値が1以下なら適用しない。

### 粉面候補点の抽出と直線近似

まず、白画素の総数が `min_area` 未満なら棄却する。また、各行の白画素占有率の最大値が `row_ratio_threshold` 未満なら棄却する。次に各列を上から走査し、ある白画素を起点に最大 `stable_rows` 行の区間を調べ、区間の行数を n として白画素が `max(1, int(n × 0.7))` 個以上なら最初の該当Y座標を候補点とする。これは「粉体領域の上端が粉面」という仮定に基づく。70%は現行コードに直接記載された固定値である。

候補点が5点以上ある場合は、Y座標の中央値とMAD（median absolute deviation）で外れ値を除く。除外境界はMADが1未満なら8 px、それ以外は `max(8, 3×MAD)` である。残存点数が `max(12, 解析領域の幅×0.08)` 未満なら棄却する。最後に `cv2.fitLine()` のL2距離で候補点へ一本の直線を当てはめ、左右端点と中央Y座標を求める。中央Yは切り出し前の補正画像座標に戻し、表示用左右端点は逆透視変換で原画像座標へ戻す。

### 返値、測定制御との境界、制限

`detect()` は `(SurfaceDetection, current_level_y, line_left, line_right)` を返す。`SurfaceDetection.center_y` は**切り出した解析領域内**の座標、`current_level_y` は**360×720 pxの補正画像内**の中央Y、`line_left` と `line_right` は**元のカメラ画像内**の表示用端点である。検出不成立時は4要素とも `None` とする。Baselineとの比較、mmへの換算、測定状態の更新は検出器ではなく `PowderControlDeviceClass` の責務である。

粉面を一本の直線で近似するため、湾曲した粉面では中央の高さと実際の形状に差が生じる。
透明容器の反射、背景、白黒の反転、照明の変化によっても誤検出する場合がある。
白画素数が判定条件を満たしていても、検出線が粉面に重なるかを実画像で確認する。

## ローカルテストと本運転

ローカルではWebカメラをPCに接続し、`ImageStream` を `PowderControlDeviceClass(image_source=...)` に渡して直接 `connect()`、`set_roi_points()`、`process_once()`、`set_baseline()` 等を呼ぶ。`powder_monitor_ctrl.py` の `main()` はOpenCVの対話操作例（B:Baseline、S:開始停止、R:ROIリセット、Q:終了）。**通信もgRPCサーバーも不要**。

本運転では同じ2クラスを `PowderLevelGrpcService` が構築し、外部のgRPCクライアントが測定を指示する。検出処理と測定処理はローカルと共通で、画像配信はEventBusを利用する。

## 検出方式と測定値の関係

`powder_detector.py` の `detect()` が返す位置を、測定制御と GUI が共通に使う。
CLAHE、二値化、MAD による外れ値の除去、直線近似は検出器の内部処理である。
検出方式を比較するときは、同じ ROI と基準面で中央の高さと描画用の端点を比較する。
設定項目の互換性は `ControlValues` と遠隔操作用 API の両方に関係する。

検証は**Webカメラを使ったローカル接続**で行い、実際の瓶・粉体・照明条件でROI設定、Baseline設定、検出の成功・失敗、粉面低下時の正の変位、表示端点を確認する。その後、本運転のサーバー・クライアントと他機器の連携を確認する。

## 検出結果の確認

黒一色の画像でも Otsu 法で誤検出する場合があります。画像とフレーム ID は別々に取得します。
`current_detected` と実画像を照合し、検出失敗時には以前の値を使わないでください。

## 版別の変更点

v0.1.1 から、カメラを接続した PC で gRPC サーバーを介さずに GUI を使用できる。
