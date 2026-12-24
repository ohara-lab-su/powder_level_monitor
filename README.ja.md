# Powder Level Monitor

[![English](https://img.shields.io/badge/lang-en-red)](README.md) [![日本語](https://img.shields.io/badge/lang-ja-yellow)](README.ja.md)

[![GitHub](https://img.shields.io/badge/GitHub-repository-black)](https://github.com/ohara-lab-su/powder_level_monitor) [![GitHub Pages](https://img.shields.io/badge/GitHub-Pages-blue)](https://ohara-lab-su.github.io/powder_level_monitor/ja/) [![Ohara Lab](https://img.shields.io/badge/Ohara-Lab-green)](https://ohara-lab-su.github.io/ja/)

Webカメラの画像から瓶内の粉面を検出し、基準面（Baseline）からの変位を測定します。

## ローカルGUIで測定する

v0.1.1 では、カメラを接続したPCで gRPC サーバーを起動せずに測定できます。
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

[導入・検出方式・制限事項](https://ohara-lab-su.github.io/powder_level_monitor/ja/) · [操作手順](https://ohara-lab-su.github.io/powder_level_monitor/ja/tutorials.html) · [変更履歴](CHANGELOG.ja.md)

## 作者

K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)

K.OHARA (ohara@mat.shimane-u.ac.jp)
