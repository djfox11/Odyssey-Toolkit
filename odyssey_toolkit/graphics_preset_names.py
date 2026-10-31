"""English names for the game's graphics presets, grouped for the preset
picker.

The presets are named in Japanese by the game's artists (the game looks
them up by those names), so each one gets an English label and a section:
the kingdom whose stages use it, or cutscenes, the Odyssey and menus,
shared sublevel skies, and test presets. Sublevel presets reuse the stage
picker's sublevel names. A preset no stage, cutscene or the game's code
refers to is marked unused. Presets missing here (a modded ROMFS) are
listed under Other by their own names.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


PRESET_GROUPS = (
    ("Cap Kingdom", (
        ("帽子の里満月", "Full moon"),
        ("帽子の里満月Rsv", "Full moon (Rsv)"),
        ("帽子の里満月(雨)", "Full moon (rain)"),
        ("帽子満月空(塔の後ろ)", "Full-moon sky (behind the tower)"),
        ("帽子の里(塔内部)", "Inside Cap Tower"),
        ("帽子EX転がり", "Rolling Sublevel"),
        ("帽子の里EX毒波", "Poison Tide Sublevel"),
        ("帽子EX押し出しブロック", "Push-Block Sublevel"),
        ("帽子の里EXカエルの探し物", "Frog Pond Sublevel"),
    )),
    ("Cascade Kingdom", (
        ("平原青空", "Blue sky"),
        ("平原夜空", "Night sky"),
        ("平原青空(E3PV恐竜デモ)", "Blue sky (E3 trailer dinosaur scene)"),
        ("平原青空(制作テスト用)", "Blue sky (production test)"),
        ("平原EX帽子出現足場", "Mysterious Clouds Sublevel"),
        ("平原EX帽子出現足場(デフォルメ)", "Mysterious Clouds Sublevel (stylised)"),
        ("平原EXリフト2D", "Chasm Lifts Sublevel"),
        ("滝EX横向き上昇気流", "Gusty Bridges Sublevel"),
        ("平原EX恐竜とポップン", "Dinosaur Nest Sublevel"),
    )),
    ("Sand Kingdom", (
        ("砂漠朝", "Morning"),
        ("砂漠昼", "Day"),
        ("砂漠昼逆光", "Day, backlit"),
        ("砂漠昼逆光(2016_10映像用)", "Day, backlit (October 2016 trailer)"),
        ("砂漠曇り", "Cloudy"),
        ("砂漠夕方", "Evening"),
        ("砂漠夕方(逆光)", "Evening, backlit"),
        ("砂漠夜空", "Night sky"),
        ("砂漠氷地下", "Icy underground"),
        ("砂漠ボスナックル", "Knucklotec's chamber"),
        ("砂漠ボスナックルOmitDof", "Knucklotec's chamber (no depth of field)"),
        ("砂漠ピラミッド内部", "Inside the Inverted Pyramid"),
        ("砂漠コスチューム部屋", "Dance Room"),
        ("砂漠黄金部屋", "Golden room (secret sublevel)"),
        ("砂漠EXメガネー", "Invisible Maze Sublevel"),
        ("砂漠EXメガネーリフト", "Transparent Platform Sublevel"),
        ("砂漠EXスフィンクスラン", "Jaxi Ruins and Colossal Ruins Sublevels"),
        ("砂漠EXキラー", "Bullet Bill Maze Sublevel"),
        ("EX建物回転", "Strange Neighborhood Sublevel"),
        ("砂EXホウスイ水路", "Freezing Waterway Sublevel"),
        ("砂EX振動小部屋", "Rumbling Floor Sublevel"),
    )),
    ("Lake Kingdom", (
        ("湖昼", "Day"),
        ("湖(曇り)", "Cloudy"),
        ("湖夜", "Night"),
        ("湖夜(水中)", "Night (underwater)"),
        ("EXジッパー", "Zipper Chasm Sublevel"),
        ("EXジッパー(サブムーンエリア)", "Zipper Chasm Sublevel (side Moon area)"),
        ("EXジッパー(鍵取得後)", "Zipper Chasm Sublevel (after the key)"),
        ("湖EXトランポリンぶら下がり", "Ledge Climbing Sublevel"),
        ("湖カエル毒沼", "Waves of Poison Sublevel"),
        ("湖ゴトゴトン", "Puzzle Part Sublevel"),
    )),
    ("Wooded Kingdom", (
        ("森青空", "Blue sky"),
        ("森青空(森エリア)", "Blue sky (forest area)"),
        ("森青空(機械エリア)", "Blue sky (machine area)"),
        ("森青空(トンネル内)", "Blue sky (in the tunnel)"),
        ("森青空花咲き後(森エリア)", "Blue sky after the flowers bloom (forest area)"),
        ("森青空花咲き後(機械エリア)", "Blue sky after the flowers bloom (machine area)"),
        ("森青空花咲き後(トンネル内)", "Blue sky after the flowers bloom (in the tunnel)"),
        ("森曇り空(森エリア)", "Cloudy (forest area)"),
        ("森曇り空(機械エリア)", "Cloudy (machine area)"),
        ("森曇り空(トンネル内)", "Cloudy (in the tunnel)"),
        ("森夜空(共通)", "Night sky (shared)"),
        ("森夜空(森エリア)", "Night sky (forest area)"),
        ("森青空(ボス)", "Blue sky (boss)"),
        ("森青空(ブロックボス)", "Blue sky (block boss)"),
        ("森(樹海エリア)", "Deep Woods"),
        ("森樹海宝箱部屋", "Deep Woods treasure room"),
        ("森タワー内部", "Inside Sky Garden Tower"),
        ("森アスレチック報酬部屋", "Treasure Room"),
        ("森コスチューム部屋", "Costume room"),
        ("森EX羊飼い", "Herding Path Sublevel"),
        ("森EXキラーロード", "Breakdown Road Sublevel"),
        ("森EXシューティングエレベーター", "Elevator Shaft Sublevel"),
        ("森EXポイズンパックン", "Invisible Road Sublevel"),
        ("森EXレール生成", "Flower Road Sublevel"),
        ("森EX霧の山", "Foggy Sky Sublevel"),
        ("EX水中土管", "Flooding Pipeway Sublevel"),
        ("森EXセノビー雲ボーナス", "Cloud Lift Bonus Stage"),
    )),
    ("Cloud Kingdom", (
        ("雲昼空", "Day sky"),
        ("雲EXドットオンキューブ", "2D Cube Sublevel"),
        ("雲EX福笑い", "Goomba Picture Match Sublevel"),
    )),
    ("Lost Kingdom", (
        ("墜落朝空", "Morning sky"),
        ("墜落夜空", "Night sky"),
        ("墜落EXイモムーポイズン", "Poison Geyser Sublevel"),
        ("墜落EXジャンゴ", "Klepto Lava Pit Sublevel"),
    )),
    ("Metro Kingdom", (
        ("都市青空", "Blue sky"),
        ("都市青空(スタート地点：自動露出無し)", "Blue sky (start area, no auto exposure)"),
        ("都市昼雨空", "Rainy day"),
        ("都市夜空", "Night sky"),
        ("都市夜空(スタート地点)", "Night sky (start area)"),
        ("都市夜空明るめ", "Brighter night sky"),
        ("都市夜空明るめ(ワープ開始エリア)", "Brighter night sky (warp start area)"),
        ("都市夜空明るめ(地面付近2Dエリア)", "Brighter night sky (2D area near the ground)"),
        ("都市夜セレモニーライブ", "Night festival concert"),
        ("都市夜セレモニーライブ(ムーンゲット)", "Night festival concert (Power Moon get)"),
        ("都市コンサート会場", "Concert venue"),
        ("都市コンサート会場Rsv", "Concert venue (Rsv)"),
        ("都市青空(メインビジュアル)", "Blue sky (key art)"),
        ("都市青空(写真テスト)", "Blue sky (photo test)"),
        ("都市青空(プレイヤーライト検証)", "Blue sky (player light test)"),
        ("都市青空(DiverデモＡ)", "Blue sky (Diver scene A)"),
        ("都市青空(Diver静止画用)", "Blue sky (Diver still image)"),
        ("都市ビル内部昼", "City Hall interior, day"),
        ("都市ビル内部(昼)", "City Hall interior, day (unlisted copy)"),
        ("都市ビル内部夜", "City Hall interior, night"),
        ("都市地下工場(通路エリア)", "Power Plant (corridor area)"),
        ("都市地下工場(回転足場エリア)", "Power Plant (rotating platform area)"),
        ("都市地下工場(コアエリア)", "Power Plant (core area)"),
        ("都市ラジコン部屋", "RC Car Room Sublevel"),
        ("都市EX群衆", "Crowded Alleyway Sublevel"),
        ("都市EXバイク", "Vanishing Road Sublevel"),
        ("都市EX恐竜とバイク", "T-Rex Chase Sublevel"),
        ("都市EXシューティングシティー", "Siege Area Sublevel"),
        ("都市EX棒のぼり", "Bullet Bill Sublevel"),
        ("EX棒のぼり", "Bullet Bill Sublevel (unlisted copy)"),
        ("都市EXぶらさがり", "Swinging High-Rise Sublevel"),
        ("都市EXグラグラ鉄骨", "Swinging Scaffolding Sublevel"),
        ("都市EX2D試写室", "Projection Room Sublevel"),
        ("都市EX音符部屋", "Private Room 2D Sublevel"),
        ("都市EX電線", "Wiring Costume Sublevel"),
        ("EX帽子回転迷路", "Rotating Maze Sublevel"),
        ("ＥＸドンスケ", "Pitchblack Mountain Sublevel"),
    )),
    ("Snow Kingdom", (
        ("雪青空", "Blue sky"),
        ("雪曇り空(濃霧)", "Cloudy (thick fog)"),
        ("雪曇り空(明るい濃霧)", "Cloudy (bright thick fog)"),
        ("雪曇り空(ＧＫ戦)", "Cloudy (Broodal fight)"),
        ("雪室内", "Shiveria indoors"),
        ("雪室内(レース入場口)", "Shiveria indoors (race entrance)"),
        ("雪曇り空(サーキット)", "Cloudy (Bound Bowl)"),
        ("雪夜空(サーキット)", "Night sky (Bound Bowl)"),
        ("雪サーキット撮影用", "Bound Bowl (for captures)"),
        ("雪雲ボーナストランポリン", "Sky Bonus Sublevel"),
        ("雪EXアイスウォーカー", "Trace-Walking Cave Sublevel"),
        ("雪EXキラーレール生成", "Flower Road Sublevel"),
        ("雪EXドット円塔", "Cold Room Costume Sublevel"),
        ("雪EXビューゴーパズル", "Wooden Block Puzzle Sublevel"),
        ("雪EX氷ダッシュ", "Freezing Water Path Sublevel"),
        ("雪EX氷水ブロック", "Freezing Water Sublevel"),
        ("雪ＥＸツララ洞窟", "Icicle Cave Sublevel"),
        ("雪ＥＸビューゴー", "Ty-foo Sublevel"),
    )),
    ("Seaside Kingdom", (
        ("海青空", "Blue sky"),
        ("海青空Rsv", "Blue sky (Rsv)"),
        ("海夕焼け", "Sunset"),
        ("海夕焼け(水中なのでゴッドレイなし)", "Sunset (underwater, no god rays)"),
        ("海夜空", "Night sky"),
        ("海天気雨空(ボス再戦)", "Sun shower (Mollusque-Lanceur rematch)"),
        ("海洞窟", "Underwater Tunnel Sublevel"),
        ("海(小部屋)", "Small room"),
        ("海(水中小部屋)", "Sphynx's Underwater Vault"),
        ("海(振動小部屋)", "Rumbling Floor Sublevel"),
        ("海(コスチューム部屋)", "Beach House Costume Sublevel"),
        ("海EXコソコソくん部屋", "Flooded Cave Sublevel"),
        ("海EXホウスイ谷", "Narrow Valley Sublevel"),
        ("海EXホウスイ谷(谷底エリア)", "Narrow Valley Sublevel (valley floor)"),
        ("海EX帽子回転トゲゾー", "Spinning Maze Sublevel"),
        ("海EX雲海", "Cloud Sea Sublevel"),
        ("海青空EX反射爆弾", "Pokio Valley Sublevel"),
        ("海EXセノビータワー", "Uproot Tower Sublevels"),
    )),
    ("Luncheon Kingdom", (
        ("溶岩噴火前", "Before the eruption"),
        ("溶岩噴火前Rsv", "Before the eruption (Rsv)"),
        ("溶岩噴火前(影の向き調整用垂直ライト)", "Before the eruption (overhead light for shadows)"),
        ("溶岩噴火中", "Erupting"),
        ("溶岩噴火最中", "During the eruption"),
        ("溶岩噴火最中(影の向き調整用垂直ライト)", "During the eruption (overhead light for shadows)"),
        ("溶岩(風船シナリオ色変え)", "Balloon scenario recolour"),
        ("溶岩洞窟", "Lava cave"),
        ("溶岩宝箱部屋", "Treasure Room"),
        ("溶岩コスチューム部屋", "Simmering Room Costume Sublevel"),
        ("溶岩デモシナリオ1終了", "End of scenario 1 cutscene"),
        ("溶岩EX共通", "Sublevels (shared)"),
        ("溶岩EX溶岩クルーズ", "Volcano Cave Sublevel"),
        ("溶岩EX金網リフト", "Lava Islands Sublevel"),
        ("溶岩EXペチョの細道", "Magma Narrow Path Sublevel"),
        ("溶岩EX掘削", "Cheese Rock Sublevel"),
        ("溶岩EXクロック", "Spinning Athletics Sublevel"),
        ("溶岩EXガブゾウロック", "Rotating Gear Sublevel"),
        ("溶岩EXフォーク", "Fork Flickin' Mountain Sublevel"),
        ("溶岩EX浮き沈み", "Magma Swamp Sublevel"),
    )),
    ("Ruined Kingdom", (
        ("襲撃嵐空", "Stormy sky"),
        ("襲撃嵐空(演出重視)", "Stormy sky (cinematic)"),
        ("襲撃嵐空(ハイコントラスト)", "Stormy sky (high contrast)"),
        ("襲撃嵐空(クリア後ゴッドレイ消し)", "Stormy sky (after clearing, no god rays)"),
        ("襲撃嵐空(月の石デモのゴッドレイ消し)", "Stormy sky (Moon Rock cutscene, no god rays)"),
        ("襲撃嵐空(氷再戦)", "Stormy sky (ice rematch)"),
        ("襲撃嵐空(氷再戦ゴッドレイオフ)", "Stormy sky (ice rematch, no god rays)"),
        ("襲撃EXブルラン", "Chincho Army Sublevel"),
        ("襲撃EXドットタワー", "Roulette Tower Sublevel"),
    )),
    ("Bowser's Kingdom", (
        ("空青空", "Blue sky"),
        ("空曇り空", "Cloudy"),
        ("空曇り空(月の石解放デモ)", "Cloudy (Moon Rock cutscene)"),
        ("空夕焼け空", "Sunset sky"),
        ("空夜空", "Night sky"),
        ("空夜空(クリア後)", "Night sky (after clearing)"),
        ("空夜空(クリア後月の石解放デモ)", "Night sky (Moon Rock cutscene)"),
        ("空黄金空", "Golden sky"),
        ("空黄金部屋", "Bowser's Castle Treasure Vault"),
        ("空屏風部屋", "Folding Screen Costume Sublevel"),
        ("空EXツックンクライム", "Wooden Tower Sublevel"),
        ("空EXツックン回転", "Spinning Tower Sublevel"),
        ("空EXパタカロン", "Hexagon Tower Sublevel"),
        ("空EX地蔵", "Jizo Area Sublevel"),
        ("空EX雲ボーナス", "Sky Slope Bonus Stage"),
    )),
    ("Moon Kingdom", (
        ("月宇宙空", "Space sky"),
        ("月宇宙空(逆光)", "Space sky, backlit"),
        ("月教会内部", "Wedding Hall"),
        ("月宝箱部屋", "Treasure room"),
        ("月キャプチャパレード", "Underground Moon Caverns"),
        ("月EXキャプチャーパレード", "Underground Moon Caverns (zones)"),
        ("EXキャプチャーパレード", "Underground Moon Caverns (zones, unlisted copy)"),
        ("月崩落", "Crumbling cavern"),
        ("月崩落(中間エリア)", "Crumbling cavern (middle area)"),
        ("月崩落(最終エリア)", "Crumbling cavern (final area)"),
        ("月クッパ戦", "Bowser fight"),
        ("月クッパ戦(１ダメージ後)", "Bowser fight (after one hit)"),
        ("月クッパ戦(２ダメージ後)", "Bowser fight (after two hits)"),
        ("月クッパ戦(クリア後)", "Bowser fight (cleared)"),
        ("月クッパ戦Lv3", "Bowser fight, level 3"),
        ("月クッパ戦Lv3(１ダメージ後)", "Bowser fight, level 3 (after one hit)"),
        ("月クッパ戦Lv3(２ダメージ後)", "Bowser fight, level 3 (after two hits)"),
        ("月クッパ戦Lv3(クリア後)", "Bowser fight, level 3 (cleared)"),
        ("クッパ戦Lv3(クリア後)", "Bowser fight, level 3 (cleared, second copy)"),
        ("月EX月重力アスレチック", "Giant Swing Sublevel"),
    )),
    ("Mushroom Kingdom", (
        ("ピーチワールド(屋外)", "Outdoors"),
        ("ピーチワールド(青空)", "Blue sky"),
        ("ピーチワールド(屋外夜空)", "Outdoors, night sky"),
        ("ピーチワールド(屋外コンプリート用)", "Outdoors (completion)"),
        ("ピーチワールド(ピーチ城広間)", "Peach's Castle Interior"),
        ("ピーチワールド(小部屋ボス入口)", "Rematch painting rooms"),
        ("ピーチ城コスチューム部屋", "Castle costume room"),
        ("ピーチ(64中庭)", "SM64 Castle Courtyard Sublevel"),
        ("ピーチEXヨッシークラウド", "Yoshi Cloud Sublevel"),
        ("ピーチEX福笑い", "Mario Picture Match Sublevel"),
        ("ピーチ城ワールドEX高難度ドット", "Moving 2D Sublevel"),
    )),
    ("Dark Side", (
        ("月宇宙空(GK４連戦)", "Space sky (Broodal rematches)"),
        ("月裏GK4連戦ボス部屋", "Broodal rematch rooms"),
        ("月裏EXバイク", "Vanishing Road Sublevel"),
        ("月裏EXポイズンパックンEX", "Invisible Road Sublevel"),
        ("月裏EX浮き沈み", "Magma Swamp Sublevel"),
        ("月裏EXシューティングシティー", "Siege Sublevel, with Yoshi"),
        ("月裏EXギャラクシー2", "2D Galaxy Sublevel"),
    )),
    ("Darker Side", (
        ("月宇宙空真キャプチャパレード", "Space sky"),
        ("月裏真キャプチャ星雲宇宙空", "Nebula space sky"),
        ("月裏雲海", "Sea of clouds"),
        ("月キャプチャパレード(森)", "Course (forest)"),
        ("月キャプチャパレード(溶岩)", "Course (lava)"),
        ("月キャプチャパレード(滝)", "Course (waterfall)"),
        ("月キャプチャパレード(砂)", "Course (sand)"),
        ("月キャプチャパレード(都市)", "Course (city)"),
        ("月キャプチャパレード(真ベース)", "Course (main base)"),
        ("月キャプチャパレード(ThankYouエリア)", "Course (Thank You area)"),
    )),
    ("Cutscenes", (
        ("デモオープニング", "Opening"),
        ("デモオープニングRsv", "Opening (Rsv)"),
        ("デモキャップと出会い(クッパ)", "Meeting Cappy (Bowser)"),
        ("デモ初キャプチャー蛙の記憶", "First capture: the frog"),
        ("デモ初キャプチャー蛙の記憶(塔内部)", "First capture: the frog (inside the tower)"),
        ("デモ初キャプチャ(塔内部後半)", "First capture (inside the tower, later)"),
        ("デモ滝ワールドへ電線移動", "Wire ride to Cascade Kingdom"),
        ("デモ砂漠ボスナックル", "Knucklotec"),
        ("デモクッパ戦艦発見(雲昼空)", "Bowser's airship spotted (Cloud day sky)"),
        ("デモクッパ戦艦発見(ホーム内部カット)", "Bowser's airship spotted (Odyssey interior)"),
        ("デモクッパの攻撃ホーム転落(雲昼空)", "Bowser's attack, Odyssey falls (Cloud day sky)"),
        ("デモクッパの攻撃ホーム転落(ティアラアップ)", "Bowser's attack, Odyssey falls (Tiara close-up)"),
        ("デモ襲撃ボス攻撃", "Ruined Dragon attacks"),
        ("デモ風船ルイージ", "Luigi's Balloon World"),
        ("デモクッパキャプチャー", "Capturing Bowser"),
        ("デモエンディング月面", "Ending on the Moon"),
        ("デモエンディング月面Rsv", "Ending on the Moon (Rsv)"),
        ("デモエンディング月面飛び立ち", "Ending on the Moon, take-off"),
        ("デモエンディング月面(飛び立ちジャンプ)", "Ending on the Moon (take-off jump)"),
        ("デモエンディング月面(飛び立ちジャンプ)Rsv", "Ending on the Moon (take-off jump, Rsv)"),
        ("スタッフロール", "Credits"),
        ("デモワールドワープ", "World warp"),
        ("デモホーム移動(帰り)", "Odyssey flight (return)"),
        ("デモワールド移動(昼)", "Odyssey flight (day)"),
        ("デモワールド移動(曇り)", "Odyssey flight (cloudy)"),
        ("デモワールド移動(夕方)", "Odyssey flight (evening)"),
        ("デモワールド移動(夜)", "Odyssey flight (night)"),
        ("デモワールド移動(嵐)", "Odyssey flight (storm)"),
        ("デモワールド移動(宇宙)", "Odyssey flight (space)"),
        ("デモワールド移動(月と地球の間)", "Odyssey flight (between the Moon and Earth)"),
        ("デモワールド移動(ホーム内部)", "Odyssey flight (interior)"),
        ("デモダイバー白空間", "Diver white space"),
    )),
    ("Odyssey and Menus", (
        ("ホーム内部", "Odyssey interior"),
        ("ワールドマップ", "World map"),
        ("ショップ(暖色)", "Crazy Cap (warm)"),
        ("スロット部屋", "Slots room"),
        ("プレイヤーライト(ポーズ)", "Player light: pause menu"),
        ("プレイヤーライト(クローゼット)", "Player light: wardrobe"),
        ("プレイヤーライト(ショップ)", "Player light: shop"),
        ("プレイヤーライト(ムーンゲット)", "Player light: Power Moon get"),
        ("プレイガイド", "Play guide"),
        ("ヘルプ撮影用空間", "Help screen capture space"),
    )),
    ("Shared and Sublevel Skies", (
        ("Default", "Default"),
        ("ベース環境：夜", "Base environment: night"),
        ("ベース環境(夜)", "Base environment (night)"),
        ("ベース環境：室内暖色", "Base environment: warm interior"),
        ("ベース環境2D洞窟", "Base environment: 2D cave"),
        ("EX汎用暗空", "Sublevel dark sky"),
        ("EX異次元空(明るい)", "Sublevel void sky (bright)"),
        ("EX異次元空(暗い空)", "Sublevel void sky (dark)"),
        ("EX異次元空(青い空間)", "Sublevel void sky (blue)"),
        ("EX異次元空(パステル)", "Sublevel void sky (pastel)"),
        ("EX異次元空(グレイッシュ)", "Sublevel void sky (greyish)"),
        ("EX異次元空(シャンパンゴールド)", "Sublevel void sky (champagne gold)"),
        ("EX異次元空(ダルトーン)", "Sublevel void sky (dull tones)"),
        ("汎用EXキューブ(暗い)", "Sublevel cube (dark)"),
        ("ＥＸ暗闇(ファイバー)", "Sublevel darkness (fibre)"),
    )),
    ("Testing", (
        ("3DEditor確認用の白い空間", "White space for 3D editor checks"),
        ("多面図撮影用", "Model sheet captures"),
        ("テスト都市コンサート会場Rsv", "Metro concert venue test (Rsv)"),
        ("プログラマ確認用", "Programmer test"),
        ("プログラマ確認用その2", "Programmer test 2"),
        ("プログラマ確認用その3", "Programmer test 3"),
        ("プログラマ確認用その4", "Programmer test 4"),
        ("プログラマ確認用その5", "Programmer test 5"),
        ("プログラマ確認用その6", "Programmer test 6"),
        ("プログラマ確認用その7", "Programmer test 7"),
        ("プログラマ確認用(TREX実験)", "Programmer test (T-Rex experiment)"),
    )),
)

# Presets nothing in the game refers to: no stage, cutscene, light map or code.
UNUSED_PRESETS = frozenset({
    "3DEditor確認用の白い空間", "EXジッパー(鍵取得後)", "EX汎用暗空",
    "EX異次元空(グレイッシュ)", "EX異次元空(シャンパンゴールド)", "EX異次元空(パステル)",
    "EX異次元空(明るい)", "EX異次元空(暗い空)", "EX異次元空(青い空間)",
    "テスト都市コンサート会場Rsv", "デモエンディング月面飛び立ち", "デモワールド移動(ホーム内部)",
    "ピーチワールド(屋外コンプリート用)", "ピーチワールド(屋外夜空)", "ピーチ城コスチューム部屋",
    "プログラマ確認用", "プログラマ確認用(TREX実験)", "プログラマ確認用その2", "プログラマ確認用その3",
    "プログラマ確認用その4", "プログラマ確認用その5", "プログラマ確認用その6", "プログラマ確認用その7",
    "ヘルプ撮影用空間", "帽子の里満月(雨)", "平原EX帽子出現足場", "平原青空(E3PV恐竜デモ)",
    "平原青空(制作テスト用)", "月裏真キャプチャ星雲宇宙空", "森青空(ブロックボス)", "汎用EXキューブ(暗い)",
    "海夜空", "溶岩噴火中", "砂漠ボスナックルOmitDof", "砂漠夕方(逆光)", "砂漠朝", "空曇り空",
    "空曇り空(月の石解放デモ)", "襲撃嵐空(ハイコントラスト)", "都市夜空(スタート地点)",
    "都市青空(DiverデモＡ)", "都市青空(Diver静止画用)", "都市青空(プレイヤーライト検証)",
    "都市青空(メインビジュアル)", "都市青空(写真テスト)", "雪サーキット撮影用", "ＥＸ暗闇(ファイバー)",
    "ベース環境(夜)", "ベース環境2D洞窟", "都市ビル内部(昼)",
})

OTHER_SECTION = "Other"
UNUSED_SUFFIX = " (unused)"


@dataclass(slots=True, frozen=True)
class PresetEntry:
    name: str
    section: str
    english: str

    @property
    def unused(self) -> bool:
        return self.name in UNUSED_PRESETS

    def label(self, original: bool = False) -> str:
        """The name the picker shows: English, or the game's own."""
        label = self.name if original else self.english
        return label + UNUSED_SUFFIX if self.unused else label

    def full_label(self, original: bool = False) -> str:
        """The label with its section, for where the section isn't shown."""
        if self.section == OTHER_SECTION:
            return self.label(original)

        return f"{self.section}: {self.label(original)}"

    @property
    def description(self) -> str:
        return f"{self.name} ({self.english})"


_ENTRIES = {
    name: PresetEntry(name, section, english)
    for section, presets in PRESET_GROUPS
    for name, english in presets
}
SECTIONS = tuple(section for section, _ in PRESET_GROUPS) + (OTHER_SECTION,)


def preset_entry(name: str) -> PresetEntry:
    """A preset's entry; one missing from the table keeps its own name."""
    return _ENTRIES.get(name) or PresetEntry(name, OTHER_SECTION, name)


def preset_sections(
    names: Iterable[str],
) -> tuple[tuple[str, tuple[PresetEntry, ...]], ...]:
    """The presets in names, grouped in picker order: the table's sections
    and order within them, then Other sorted by name. Empty sections are
    left out."""
    order = {name: index for index, name in enumerate(_ENTRIES)}
    grouped: dict[str, list[PresetEntry]] = {}

    for name in names:
        entry = preset_entry(name)
        grouped.setdefault(entry.section, []).append(entry)

    return tuple(
        (
            section,
            tuple(
                sorted(
                    grouped[section],
                    key=lambda entry: (order.get(entry.name, len(order)), entry.name),
                )
            ),
        )
        for section in SECTIONS
        if section in grouped
    )
