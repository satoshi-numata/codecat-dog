# codecat-dog

`codecat-dog` は、複数のソースコードやテキストファイルを 1 つのテキストにまとめ、あとから元のファイル構成へ復元するための小さな CLI ツール集です。

ChatGPT などの AI に複数ファイルの内容をまとめて渡したいときや、AI から返ってきた編集済みテキストをファイルとして戻したいときに使うことを想定しています。

## 特長

- 複数ファイルを、ファイルパス付きのテキスト形式にまとめる
- まとめたテキストから、元のディレクトリ構成を復元する
- サブディレクトリを含めた再帰的な収集に対応
- デスクトップへのタイムスタンプ付き出力に対応
- 復元時に危険なパスを拒否し、指定フォルダー外への書き込みを防止

## コマンド

このプロジェクトには、次の 2 つのコマンドがあります。

| コマンド | 説明 |
| --- | --- |
| `codecat` | 複数のファイルを、ファイルパス見出し付きで 1 つのテキストにまとめます。 |
| `codedog` | `codecat` 形式のテキストから、元のファイル構成を復元します。 |

## 仕組み

たとえば、次のようなファイル群があるとします。

```text
src/main.py
src/utils/helper.py
README.md
```

`codecat` は、それらを次のような 1 つのテキストにまとめます。

```text
--- codecat:file path="src/main.py" ---
print("hello")

--- codecat:file path="src/utils/helper.py" ---
def add(a, b):
    return a + b

--- codecat:file path="README.md" ---
# サンプルプロジェクト
```

`codedog` はこのテキストを読み取り、マーカーに書かれたパスを使って元のファイル構成へ復元します。

## なぜ作ったのか

AI にソースコードを渡すとき、複数ファイルをまとめて共有したい場面があります。

しかし、単純に `cat` で連結すると、どこからどこまでがどのファイルなのか分かりにくくなります。`codecat` は各ファイルの前に次のようなマーカーを挿入し、人間にも AI にもファイルの区切りが分かりやすい形式にします。

```text
--- codecat:file path="relative/path/to/file.py" ---
```

さらに、`codedog` はこのマーカーを使って、あとからファイルとして復元できます。

## インストール

現時点では、Python スクリプトとして直接実行します。

```bash
python codecat.py
python codedog.py
```

パッケージ化や `pip install` 対応は、今後検討予定です。

## 使い方

### 現在のフォルダー直下のファイルをまとめる

```bash
python codecat.py
```

結果は標準出力に表示されます。ファイルに保存する場合は、リダイレクトします。

```bash
python codecat.py > combined.txt
```

### サブフォルダーも含めてまとめる

```bash
python codecat.py -r
```

または:

```bash
python codecat.py --recursive
```

再帰モードでは、ファイル見出しに相対パスが表示されます。

```text
--- codecat:file path="src/main.py" ---
```

### デスクトップに出力する

```bash
python codecat.py -d
```

または:

```bash
python codecat.py --desktop
```

次のようなファイルが `~/Desktop` に作成されます。

```text
~/Desktop/codecat_20260430_143522.txt
```

サブフォルダーも含めてデスクトップに出力する場合は、オプションを組み合わせます。

```bash
python codecat.py -r -d
```

### ファイルを復元する

`codedog` に、`codecat` で作成したファイルを指定します。

```bash
python codedog.py codecat_20260430_143522.txt
```

現在のフォルダーに、次のようなフォルダーが作成されます。

```text
codedog_20260430_153012/
```

復元されたファイルは、その中に保存されます。

```text
codedog_20260430_153012/
├── README.md
└── src/
    ├── main.py
    └── utils/
        └── helper.py
```

## 対象ファイル

`codecat` は、一般的なソースコードやテキストベースのプロジェクトファイルを対象にします。

```text
.py .js .ts .tsx .jsx
.java .c .h .cpp .hpp
.cs .go .rs .rb .php
.swift .kt .kts .scala
.sh .bash .zsh .fish .ps1
.pl .pm .r .lua .sql
.html .css .scss .sass
.xml .json .yaml .yml .toml
.ini .cfg .md .txt
```

## 除外フォルダー

次のフォルダーは、既定で対象外にします。

```text
.git
.hg
.svn
__pycache__
.venv
venv
node_modules
dist
build
.idea
.vscode
```

## ファイルマーカー形式

各ファイルの先頭には、次の形式のマーカーを入れます。

```text
--- codecat:file path="relative/path/to/file" ---
```

終了マーカーはありません。次の `codecat:file` マーカーが現れたところで、新しいファイルの開始とみなします。

## 安全性

`codedog` は、復元先として現在のフォルダー内に `codedog_日時` フォルダーを作成します。復元されるファイルは、必ずその中に書き出されます。

また、次のような危険なパスは拒否します。

```text
/path/to/file.py
../outside.py
```

これにより、`codecat` 形式のテキストが、意図せず復元フォルダーの外にファイルを書き出すことを防ぎます。

## 利用例

AI にプロジェクトのコードを渡すため、再帰的にまとめてデスクトップに出力します。

```bash
python codecat.py -r -d
```

生成された `codecat_日時.txt` を、ChatGPT などの AI に渡します。

あとから編集済みの `codecat` 形式テキストを受け取り、ファイルに戻します。

```bash
python codedog.py codecat_20260430_143522.txt
```

## 将来のプロジェクト構成

将来的にパッケージ化する場合は、次の構成を想定しています。

```text
codecat-dog/
├── README.md
├── LICENSE
├── pyproject.toml
├── .gitignore
├── src/
│   └── codecatdog/
│       ├── __init__.py
│       ├── codecat.py
│       ├── codedog.py
│       └── common.py
└── tests/
    ├── test_codecat.py
    └── test_codedog.py
```

## ライセンス

このプロジェクトは、[CC0 1.0 Universal](LICENSE) のもとで公開します。

許可を得ることなく、複製、改変、配布、商用利用を含む任意の目的で利用できます。
