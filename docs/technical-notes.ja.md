# Course archive — Technical notes

[简体中文](technical-notes.zh-CN.md) · [English](technical-notes.en.md) · [日本語](technical-notes.ja.md) · [Overview](../README_JA.md)

## 版・出典・権利

授業ファイルの存在は完成システムを意味せず、複製版と後年整理版が共存する場合があります。独立プロジェクトの 2026 年の修正は自動的には反映せず、当時の導入の証明にもしません。

## 保守範囲

署名とパスから .vs 索引、プリコンパイル済みヘッダー、ログ、COFF オブジェクト、デバッグ DB、増分リンク生成物の 296 件を確認しました。索引だけを解除し、ローカルのバイト列を SHA-256 で照合。モデル、HDL、設定、レポート、重み、画像、デモを保持しました。整理版 SOH の current_dir 未定義を修正し、元の train_regressor.py は別の履歴版として保持しています。

- **カメラモデル。** [camera_undistort.py](../Year3-Junior-%E5%A4%A7%E4%B8%89/Sem2-%E5%A4%A7%E4%B8%89%E4%B8%8B-%E6%99%BA%E8%83%BD%E6%84%9F%E7%9F%A5%E4%B8%8E%E6%B5%8B%E6%8E%A7%E7%B3%BB%E7%BB%9F-Spring/01-%E8%AE%A1%E7%AE%97%E6%9C%BA%E8%A7%86%E8%A7%89-Computer-Vision/Source-%E8%A7%86%E8%A7%89%E7%AE%97%E6%B3%95%E6%BA%90%E7%A0%81/camera_undistort.py) は歪みを含む出力画素を `undistortPoints` で理想座標に戻し、`remap` でサンプリングします。600 × 600 の市松模様で k₁ = −0.25、k₂ = 0.05 とした場合、JPEG 圧縮前の有効画素 356,973 点における平均絶対誤差は補正により 70.54 から 2.62 に低下しました。
- **変調方式の分類。** [train_classifier.py](../Year3-Junior-%E5%A4%A7%E4%B8%89/Sem2-%E5%A4%A7%E4%B8%89%E4%B8%8B-%E6%99%BA%E8%83%BD%E6%84%9F%E7%9F%A5%E4%B8%8E%E6%B5%8B%E6%8E%A7%E7%B3%BB%E7%BB%9F-Spring/03-%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0-Machine-Learning/Project1-%E8%B0%83%E5%88%B6%E4%BF%A1%E5%8F%B7%E5%88%86%E7%B1%BB-Modulation-Classification/src/train_classifier.py) と [predict_classifier.py](../Year3-Junior-%E5%A4%A7%E4%B8%89/Sem2-%E5%A4%A7%E4%B8%89%E4%B8%8B-%E6%99%BA%E8%83%BD%E6%84%9F%E7%9F%A5%E4%B8%8E%E6%B5%8B%E6%8E%A7%E7%B3%BB%E7%BB%9F-Spring/03-%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0-Machine-Learning/Project1-%E8%B0%83%E5%88%B6%E4%BF%A1%E5%8F%B7%E5%88%86%E7%B1%BB-Modulation-Classification/src/predict_classifier.py) は同じディレクトリの `modulation_model.pth` を使用し、重みの SHA-256 を出力します。
- **USART1 エコー。** [main.c](../Year2-Sophomore-%E5%A4%A7%E4%BA%8C/Sem2-%E5%A4%A7%E4%BA%8C%E4%B8%8B-%E6%8E%A7%E5%88%B6%E7%90%86%E8%AE%BA%E4%B8%8E%E5%B5%8C%E5%85%A5%E5%BC%8F%E7%A1%AC%E4%BB%B6-Spring/02-%E5%BE%AE%E6%9C%BA%E4%B8%8E%E5%B5%8C%E5%85%A5%E5%BC%8F%E7%B3%BB%E7%BB%9F-Micro-Embedded-Systems/5DMAreceive-%E4%B8%B2%E5%8F%A3DMA%E6%8E%A5%E6%94%B6/Core/Src/main.c) は DMA 転送が完了するまで送信バッファを保持し、最大 50 バイトのフレームをもう 1 件保留します。満杯時は新しいフレームを破棄し、`droppedEchoes` を加算します。保存済みの ELF は修正前のものです。STM32F746 のプロジェクトと HAL ヘッダーを使って再ビルドしてください。

[Python テスト](../tests/test_course_examples.py)で歪みの生成と補正、重みのパスを確認します。[DMA テスト](../tests/test_dma_echo.py)では Clang、WebAssembly、Node.js を用い、模擬 HAL で実際のコールバックを実行します。

## 参考式と残る制限

パノラマ処理は OpenCV Stitcher を利用し、SIFT/ORB やカメラ最適化を全て独自実装したものではありません。増分 PID に抗ワインドアップが自動で付くわけではありません。過去の ML 曲線・数値は今回の再現結果ではありません。[untitled.m](../Year3-Junior-%E5%A4%A7%E4%B8%89/Sem2-%E5%A4%A7%E4%B8%89%E4%B8%8B-%E6%99%BA%E8%83%BD%E6%84%9F%E7%9F%A5%E4%B8%8E%E6%B5%8B%E6%8E%A7%E7%B3%BB%E7%BB%9F-Spring/04-%E6%A8%A1%E5%BC%8F%E8%AF%86%E5%88%AB-Pattern-Recognition/Docs-%E5%A4%A7%E4%BD%9C%E4%B8%9A3%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99-to-student/matlab/untitled.m) は合成データで線形 SVM と RBF カーネル SVM の決定境界を描画します。顔画像の分類には別のスクリプトと、互換性のある LIBSVM の MATLAB バイナリおよびデータが必要です。

[Reference formulas](reference-formulas.ja.md)
