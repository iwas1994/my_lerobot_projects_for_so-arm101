# replay_controller

`replay_v0.py` は、`recode_controller/recode_v0.py` で記録した LeRobotDataset のエピソードを SO-ARM101 follower で再生します。データセットに保存された action を記録時と同じ既定の robot action processor に通し、データセットの FPS でロボットへ送信します。

## 設定

`configs/replay_default.yaml` を編集し、`dataset.repo_id` に再生するデータセットの repo ID、`dataset.episode` にエピソード番号を指定してください。`recode_v0.py` はベースの repo ID に日時を付加してデータセットを作成するため、実際に作成された repo ID を指定します。

`dataset.root` は任意です。データセットが既定の LeRobot データセットディレクトリにない場合は、ローカルのデータセットディレクトリを指定してください。`robot` のポート、ID、カメラ設定は使用する follower に合わせます。

## 実行方法

```bash
python replay_v0.py --config configs/replay_default.yaml
```

ロボットが記録された動作を実行します。周囲の安全を確認してから実行してください。
