# ascii-wave-art (wavart)

Creative coding: turn audio into ASCII waveforms, spectrograms, terminal animations and generative SVG posters.

![screenshot](examples/poster.png)

- [日本語](#日本語) / [English](#english)

## 日本語

### 概要
音声を ASCII アートに変換するクリエイティブコーディング作品。波形・スペクトログラム（Goertzel フィルタバンク）・ターミナルアニメーション、そして音から生成する円形の SVG ポスターを作れます。標準ライブラリのみ。

### インストール
```bash
git clone https://github.com/morizometal5566-byte/ascii-wave-art.git
cd ascii-wave-art
python --version   # 3.9+ ; no third-party packages needed
```

### 使い方
```bash
python wavart.py demo -o demo.wav              # synthesize a test arpeggio
python wavart.py wave demo.wav
python wavart.py spectro demo.wav --cols 100
python wavart.py animate demo.wav              # Ctrl+C to stop (visual only)
python wavart.py poster demo.wav --title "my track" --seed 7 -o poster.svg
```


### 出力例
```text
  9922Hz      .                                            .             
  6870Hz      .                                            .       .     
  4757Hz      .                                    .       .       .     
  3294Hz      :       .                            .       :       :     
  2281Hz      :       :       .       .    .       .       :       :     
  1579Hz      -       :       .       .    .       :       -       -     
  1093Hz      -       -       :       :    :       -       -       -     
   757Hz      =  *=.  *+:     -       *=:  =+-     -       *+:   +-=     
   524Hz    #++       =     #++  #+:  -    -     #++  #*:  +       +  #+.
   363Hz      #+=#*=:.#*+*+-  =  . .*+#*+:.+*+*+=  =  .  *+#*+:. *+#+=.  
   251Hz **=%#*.      +  :. %##*=%#+:.-    -   . %#**+%#*:.=       *. %#+
   174Hz +:.  #       +  :    *-:  :  -    -  +    #-:     -  :    #     
   120Hz #:   # .    .=  =.   %..  : .-  :.:  #.   # .   ..-  +.   % .   
    83Hz %:=-:#-=-:.===:.#-=-:%:=-::-==:.+-=-.%.=-:#-=-:.==-:.#:=-:#-=-:.
    58Hz %#*+=+##*+-##*+=%#*+=###+==##*+=%#*+=%#*+=*##*+-##*+=@#*+=*##*=-
    40Hz %%*+=*%#*=-%#*+=%#*+=#%#+=-%#*+=%#*+=#%*+=*%#*=-%#*+=%%*+=*%#+=-
```

### テスト
```bash
python -m unittest discover -s tests
```

### メモ
- このリポジトリは AI アシスタントの支援を受けて作成し、テストを実行して動作を確認しています。
- ローカル専用ツールです。サーバー機能・待ち受けポートはありません。詳しくは [SECURITY.md](SECURITY.md)。

## English

### What it is
A creative-coding piece that turns audio into ASCII waveforms, spectrograms (Goertzel filter bank), animated terminal bars and radial generative SVG posters. Standard library only.

### Install
```bash
git clone https://github.com/morizometal5566-byte/ascii-wave-art.git
cd ascii-wave-art
python --version   # 3.9+ ; no third-party packages needed
```

### Usage
```bash
python wavart.py demo -o demo.wav              # synthesize a test arpeggio
python wavart.py wave demo.wav
python wavart.py spectro demo.wav --cols 100
python wavart.py animate demo.wav              # Ctrl+C to stop (visual only)
python wavart.py poster demo.wav --title "my track" --seed 7 -o poster.svg
```


### Example output
```text
  9922Hz      .                                            .             
  6870Hz      .                                            .       .     
  4757Hz      .                                    .       .       .     
  3294Hz      :       .                            .       :       :     
  2281Hz      :       :       .       .    .       .       :       :     
  1579Hz      -       :       .       .    .       :       -       -     
  1093Hz      -       -       :       :    :       -       -       -     
   757Hz      =  *=.  *+:     -       *=:  =+-     -       *+:   +-=     
   524Hz    #++       =     #++  #+:  -    -     #++  #*:  +       +  #+.
   363Hz      #+=#*=:.#*+*+-  =  . .*+#*+:.+*+*+=  =  .  *+#*+:. *+#+=.  
   251Hz **=%#*.      +  :. %##*=%#+:.-    -   . %#**+%#*:.=       *. %#+
   174Hz +:.  #       +  :    *-:  :  -    -  +    #-:     -  :    #     
   120Hz #:   # .    .=  =.   %..  : .-  :.:  #.   # .   ..-  +.   % .   
    83Hz %:=-:#-=-:.===:.#-=-:%:=-::-==:.+-=-.%.=-:#-=-:.==-:.#:=-:#-=-:.
    58Hz %#*+=+##*+-##*+=%#*+=###+==##*+=%#*+=%#*+=*##*+-##*+=@#*+=*##*=-
    40Hz %%*+=*%#*=-%#*+=%#*+=#%#+=-%#*+=%#*+=#%*+=*%#*=-%#*+=%%*+=*%#+=-
```

### Tests
```bash
python -m unittest discover -s tests
```

### Notes
- This project was built with AI assistance; the code is covered by tests that are run before each release.
- Local-only tool: no server, no listening ports. See [SECURITY.md](SECURITY.md).

## License
MIT - see [LICENSE](LICENSE).
