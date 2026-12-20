# Native Tool Execution Events

[All top-level calls](tool_calls.md) · [Interactive viewer](tool_chain.html) · [JSON](tool_chain.json)

4984 native events, including 4984 command executions and 0 file changes. Every event is retained in original source order. These events may be internal to an `exec` call or duplicate the execution of a direct top-level command; they must not be added to the top-level call count.

Command events are completion records. They do not necessarily record launch time. A command lasting across the notification is not classified as a new post-notice launch merely because it completed afterwards. `stdout`, `stderr`, exit status and reported duration are retained as recorded.

| Page | Native records | Source lines |
| :--- | :--- | :--- |
| [1](native_events/001.md) | N00001–N00100 | 17–128 |
| [2](native_events/002.md) | N00101–N00200 | 129–228 |
| [3](native_events/003.md) | N00201–N00300 | 229–344 |
| [4](native_events/004.md) | N00301–N00400 | 345–444 |
| [5](native_events/005.md) | N00401–N00500 | 445–544 |
| [6](native_events/006.md) | N00501–N00600 | 545–644 |
| [7](native_events/007.md) | N00601–N00700 | 645–750 |
| [8](native_events/008.md) | N00701–N00800 | 751–860 |
| [9](native_events/009.md) | N00801–N00900 | 861–960 |
| [10](native_events/010.md) | N00901–N01000 | 961–1060 |
| [11](native_events/011.md) | N01001–N01100 | 1061–1162 |
| [12](native_events/012.md) | N01101–N01200 | 1163–1264 |
| [13](native_events/013.md) | N01201–N01300 | 1265–1364 |
| [14](native_events/014.md) | N01301–N01400 | 1365–1464 |
| [15](native_events/015.md) | N01401–N01500 | 1465–1580 |
| [16](native_events/016.md) | N01501–N01600 | 1581–1680 |
| [17](native_events/017.md) | N01601–N01700 | 1681–1780 |
| [18](native_events/018.md) | N01701–N01800 | 1781–1880 |
| [19](native_events/019.md) | N01801–N01900 | 1881–1986 |
| [20](native_events/020.md) | N01901–N02000 | 1987–2144 |
| [21](native_events/021.md) | N02001–N02100 | 2145–2244 |
| [22](native_events/022.md) | N02101–N02200 | 2245–2378 |
| [23](native_events/023.md) | N02201–N02300 | 2379–2478 |
| [24](native_events/024.md) | N02301–N02400 | 2479–2598 |
| [25](native_events/025.md) | N02401–N02500 | 2599–2734 |
| [26](native_events/026.md) | N02501–N02600 | 2735–2834 |
| [27](native_events/027.md) | N02601–N02700 | 2835–2952 |
| [28](native_events/028.md) | N02701–N02800 | 2953–3052 |
| [29](native_events/029.md) | N02801–N02900 | 3053–3182 |
| [30](native_events/030.md) | N02901–N03000 | 3183–3282 |
| [31](native_events/031.md) | N03001–N03100 | 3283–3410 |
| [32](native_events/032.md) | N03101–N03200 | 3411–3510 |
| [33](native_events/033.md) | N03201–N03300 | 3511–3610 |
| [34](native_events/034.md) | N03301–N03400 | 3611–3741 |
| [35](native_events/035.md) | N03401–N03500 | 3742–3841 |
| [36](native_events/036.md) | N03501–N03600 | 3842–4009 |
| [37](native_events/037.md) | N03601–N03700 | 4010–4109 |
| [38](native_events/038.md) | N03701–N03800 | 4110–4209 |
| [39](native_events/039.md) | N03801–N03900 | 4210–4309 |
| [40](native_events/040.md) | N03901–N04000 | 4310–4413 |
| [41](native_events/041.md) | N04001–N04100 | 4414–4513 |
| [42](native_events/042.md) | N04101–N04200 | 4514–4613 |
| [43](native_events/043.md) | N04201–N04300 | 4614–4713 |
| [44](native_events/044.md) | N04301–N04400 | 4714–4815 |
| [45](native_events/045.md) | N04401–N04500 | 4816–4921 |
| [46](native_events/046.md) | N04501–N04600 | 4922–5021 |
| [47](native_events/047.md) | N04601–N04700 | 5022–5121 |
| [48](native_events/048.md) | N04701–N04800 | 5122–5221 |
| [49](native_events/049.md) | N04801–N04900 | 5222–5359 |
| [50](native_events/050.md) | N04901–N04984 | 5360–5448 |
