# Course archive — Setup

[简体中文](setup.zh-CN.md) · [English](setup.en.md) · [日本語](setup.ja.md) · [Overview](../README_JA.md)

## 工程の選択

科目の実ディレクトリを選び、IDE・ライブラリは工程設定を確認します。旧レポートから全ツールの互換性は推定しません。基板、有償シミュレーター、授業データが必要な場合があります。

- 02・06 · [Visual Studio のソリューション](../Year1-Freshman-%E5%A4%A7%E4%B8%80/Sem2-%E5%A4%A7%E4%B8%80%E4%B8%8B-%E5%B7%A5%E7%A8%8B%E7%BC%96%E7%A8%8B%E4%B8%8E%E6%A8%A1%E6%8B%9F%E7%94%B5%E8%B7%AF-Spring/02-C%E8%AF%AD%E8%A8%80%E7%A8%8B%E5%BA%8F%E8%AE%BE%E8%AE%A1-C-Programming-Labs/README.md)。v143 ツールセットと Windows SDK を使用します。隣接するソースディレクトリの配置を保ち、エントリーポイントは一つずつ選びます。
- 03・16 · [FPGA 電卓](../Year2-Sophomore-%E5%A4%A7%E4%BA%8C/Sem1-%E5%A4%A7%E4%BA%8C%E4%B8%8A-%E7%94%B5%E5%AD%90%E7%94%B5%E8%B7%AF%E4%B8%8E%E7%B3%BB%E7%BB%9F%E5%9F%BA%E7%A1%80-Fall/01-%E6%95%B0%E5%AD%97%E7%94%B5%E5%AD%90%E6%8A%80%E6%9C%AF%E4%B8%8EFPGA-Digital-Electronics-and-FPGA/Simple_Calculator_FPGA-%E7%AE%80%E6%98%93%E8%AE%A1%E7%AE%97%E5%99%A8/README.md)と[データ収集](../Year3-Junior-%E5%A4%A7%E4%B8%89/Sem2-%E5%A4%A7%E4%B8%89%E4%B8%8B-%E6%99%BA%E8%83%BD%E6%84%9F%E7%9F%A5%E4%B8%8E%E6%B5%8B%E6%8E%A7%E7%B3%BB%E7%BB%9F-Spring/02-%E6%95%B0%E6%8D%AE%E9%87%87%E9%9B%86%E4%B8%8E%E5%A4%84%E7%90%86-Data-Acquisition-and-Processing/Source-%E9%87%87%E9%9B%86%E4%B8%AD%E6%96%AD%E5%B7%A5%E7%A8%8B-epr2/adda_test_5_stu/adda_test_5/adda_test_5.xpr)。短いパスに配置し、Vivado で該当する `.xpr` を開き、必要に応じてベンダー IP を再生成します。学生用のデータ収集プロジェクトは教員用の ADC FIFO と ILA の設定を共有します。浮動小数点電卓と 74HC595 によるシリアル表示は試作段階の回路です。
- 04 · [DTMF 演習](../Year2-Sophomore-%E5%A4%A7%E4%BA%8C/Sem1-%E5%A4%A7%E4%BA%8C%E4%B8%8A-%E7%94%B5%E5%AD%90%E7%94%B5%E8%B7%AF%E4%B8%8E%E7%B3%BB%E7%BB%9F%E5%9F%BA%E7%A1%80-Fall/02-%E4%BF%A1%E5%8F%B7%E4%B8%8E%E7%B3%BB%E7%BB%9F-Signals-and-Systems/README.md)。標本化周波数は 8 kHz、各信号は 1,001 サンプルです。2,048 点 FFT でピークとの振幅差が 10 未満のビンを抽出し、同じスクリプトで生成したテンプレートと照合して合成音を再生します。
- 08 · [STM32F746 実験](../Year2-Sophomore-%E5%A4%A7%E4%BA%8C/Sem2-%E5%A4%A7%E4%BA%8C%E4%B8%8B-%E6%8E%A7%E5%88%B6%E7%90%86%E8%AE%BA%E4%B8%8E%E5%B5%8C%E5%85%A5%E5%BC%8F%E7%A1%AC%E4%BB%B6-Spring/02-%E5%BE%AE%E6%9C%BA%E4%B8%8E%E5%B5%8C%E5%85%A5%E5%BC%8F%E7%B3%BB%E7%BB%9F-Micro-Embedded-Systems/README.md)。科目のディレクトリで Python 3.9 以降を使い、`python export_f746.py <新規ディレクトリ>` を実行します。リポジトリ外の未作成のディレクトリを指定し、各プロジェクトを STM32CubeIDE に取り込みます。
- 13 · [直流電動機モデル](../Year3-Junior-%E5%A4%A7%E4%B8%89/Sem1-%E5%A4%A7%E4%B8%89%E4%B8%8A-%E5%85%88%E8%BF%9B%E6%8E%A7%E5%88%B6%E4%B8%8E%E9%A9%B1%E5%8A%A8%E7%BD%91%E7%BB%9C-Fall/03-%E7%94%B5%E6%9C%BA%E6%8B%96%E5%8A%A8%E4%B8%8E%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6-Motor-Drives-and-Motion-Control/README.md)。どちらも Specialized Power Systems が必要です。まず負荷係数が 20.46 の R2023b 版を使用します。配線演習用の R2016a 版には電動機の入力など未接続のポートがあります。R2016a 版で同じ条件を使うには MATLAB で先に `TeN = 20.46;` を実行します。全バイトがゼロの旧ファイルは記録用です。

## 実行と出力先

入口の音声再生、機器アクセス、長時間学習、作業ディレクトリへの出力を先に確認します。資源の相対パスを保ち、別の作業コピー・出力先を使います。変調方式の分類と 2 種類の SOH 推定は作業用コピーで学習と入力の確認を行い、元の重みと図を保持しました。

分類では学習前に 6 クラスのフォルダーを確認します。回帰課題の作業用コピーで `python preprocess_data.py`、`python train_regressor.py` の順に実行します。前処理が成功した場合にのみ `battery_data.npz` を置き換えます。学習前に 8 ファイルの SHA-256 を再計算するため、旧形式のキャッシュは再生成してください。

新しい SOH モデルではスケーリング用の値をリストで保存します。各スクリプトは一時ファイルを `weights_only=True` で読み戻し、テスト標本 1 件で予測を確認します。Project2 の旧モデルは元の NumPy 形式で保存されています。R² が未定義の場合、回帰課題では `regression_metrics.json` に `r2_score: null` と `r2_reason` を記録します。

## 今回の検証

SOH の読み込みテスト 3 件には合成した Excel ファイルを使用します。ほかに標本が 1 件の場合や目的変数が一定の場合、重みの再読み込み、不正な重み、分類出力の非有限値を検証します。過去の指標は当時の報告値を保持しています。
