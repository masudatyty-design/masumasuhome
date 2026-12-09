import streamlit as st
import requests
from datetime import datetime
from html import escape

# ==========================================
# 0. ページ設定 & Googleフォーム自動保存の設定
# ==========================================
st.set_page_config(page_title="偽MBTI性格診断 by 増田拓真", page_icon="🎭", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Shippori+Mincho:wght@500;700;800&family=Zen+Kaku+Gothic+New:wght@400;500;700&display=swap');

:root {
    --bg: #f4f1ec;
    --card: #fbfaf7;
    --ink: #1f1d1b;
    --sub: #7a756d;
    --line: #ddd6ca;
    --gold: #a98550;
    --gold-soft: #efe7d8;
    --serif: 'Shippori Mincho', 'Hiragino Mincho ProN', 'Yu Mincho', serif;
}

html, body, [class*="css"], .stApp {
    font-family: 'Zen Kaku Gothic New', 'Hiragino Sans', 'Noto Sans JP', sans-serif !important;
    color: var(--ink);
}
p, span, label, div { word-break: break-word !important; }

.stApp { background: var(--bg); }
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2.5rem !important; max-width: 680px; }

/* ヒーロー */
.hero { text-align: center; padding: 36px 0 12px; }
.hero-badge {
    display: inline-block; font-size: 10.5px; letter-spacing: .45em; font-weight: 500;
    color: var(--gold); padding: 0 0 10px; border-bottom: 1px solid var(--gold);
}
.hero h1 {
    font-family: var(--serif) !important; font-size: 2.7rem; font-weight: 800; line-height: 1.35;
    letter-spacing: .12em; margin: 22px 0 10px; padding: 0; color: var(--ink);
}
.hero-by { color: var(--sub); font-size: 12px; letter-spacing: .3em; }
.hero-note { margin: 22px auto 0; max-width: 480px; font-size: 12px; color: var(--sub); line-height: 2; }

/* 入力欄 */
.stTextInput label p { font-size: 13px !important; color: var(--sub) !important; letter-spacing: .08em; }
.stTextInput input {
    border-radius: 2px !important; border: 1px solid var(--line) !important;
    background: var(--card) !important; padding: 12px 14px !important; color: var(--ink) !important;
}
.stTextInput input:focus { border-color: var(--gold) !important; box-shadow: none !important; }

/* 質問カード */
[data-testid="stForm"] { border: none !important; padding: 0 !important; background: transparent !important; }
[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--card); border: 1px solid var(--line) !important; border-radius: 2px !important;
    box-shadow: none;
}
.q-no {
    display: inline-block; font-size: 11px; font-weight: 500; letter-spacing: .3em;
    color: var(--gold); margin-bottom: 8px;
}
.q-text { font-family: var(--serif); font-size: 16.5px; font-weight: 700; line-height: 1.8; color: var(--ink); margin-bottom: 8px; }

/* 選択肢 */
.stRadio div[role="radiogroup"] { gap: 6px; }
.stRadio div[role="radiogroup"] label {
    display: flex !important; align-items: flex-start !important;
    padding: 11px 14px; border: 1px solid var(--line); border-radius: 2px;
    background: transparent; transition: all .15s ease; cursor: pointer;
}
.stRadio div[role="radiogroup"] label:hover { border-color: var(--gold); background: var(--gold-soft); }
.stRadio div[role="radiogroup"] label:has(input:checked) {
    border-color: var(--ink); background: var(--ink);
}
.stRadio div[role="radiogroup"] label:has(input:checked) p { color: #f4f1ec !important; }
.stRadio div[role="radiogroup"] label p { margin: 0 !important; font-size: 14px !important; line-height: 1.7; color: var(--ink); }

/* 送信ボタン */
[data-testid="stFormSubmitButton"] button {
    border: 1px solid var(--ink) !important; border-radius: 2px !important; padding: 14px 0 !important;
    font-size: 14px !important; font-weight: 700 !important; letter-spacing: .3em; color: #f4f1ec !important;
    background: var(--ink) !important; box-shadow: none; transition: all .2s ease;
}
[data-testid="stFormSubmitButton"] button:hover { background: var(--gold) !important; border-color: var(--gold) !important; }

/* 結果カード */
.result-card {
    text-align: center; color: #f4f1ec; padding: 44px 26px 32px; border-radius: 2px; margin: 14px 0 8px;
    background: #1f1d1b; border: 1px solid #1f1d1b; outline: 1px solid var(--gold); outline-offset: -10px;
}
.result-label { font-size: 12px; color: #b9b2a5; letter-spacing: .2em; }
.result-code {
    font-family: var(--serif); font-size: 4rem; font-weight: 800; letter-spacing: .25em;
    line-height: 1.2; margin: 12px 0 8px; color: #d4b483; padding-left: .25em;
}
.result-type { font-family: var(--serif); font-size: 1.25rem; font-weight: 700; letter-spacing: .1em; margin-bottom: 20px; }
.result-desc {
    text-align: left; font-size: 13.5px; line-height: 2; color: #d9d3c7;
    border-top: 1px solid #3a3733; padding: 18px 6px 0;
}

/* セクション見出し */
.sec-title {
    font-family: var(--serif); font-size: 1.1rem; font-weight: 700; letter-spacing: .15em;
    color: var(--ink); margin: 38px 0 16px; padding-bottom: 10px; border-bottom: 1px solid var(--line);
}

/* 軸バー */
.axis { background: transparent; padding: 10px 0 14px; margin-bottom: 4px; border-bottom: 1px solid var(--line); }
.axis-title { font-size: 10.5px; font-weight: 500; letter-spacing: .3em; color: var(--gold); margin-bottom: 8px; }
.axis-head { display: flex; justify-content: space-between; font-size: 13.5px; color: var(--sub); margin-bottom: 8px; }
.axis-head b { color: var(--ink); font-family: var(--serif); font-size: 18px; font-weight: 700; }
.axis-track { height: 3px; background: var(--line); border-radius: 0; overflow: visible; position: relative; }
.axis-fill { height: 100%; background: var(--ink); border-radius: 0; position: relative; }
.axis-fill::after {
    content: ""; position: absolute; right: -4px; top: -3px; width: 9px; height: 9px;
    background: var(--gold); transform: rotate(45deg);
}

/* プロファイリング */
.prof { background: var(--card); border: 1px solid var(--line); border-left: 3px solid var(--gold); border-radius: 2px; padding: 14px 18px; margin-bottom: 10px; }
.prof-tag { font-size: 10.5px; font-weight: 500; letter-spacing: .3em; color: var(--gold); margin-bottom: 4px; }
.prof-text { font-size: 13.5px; line-height: 1.95; color: var(--ink); }

/* 早見表 */
.mbti-table { width: 100%; border-collapse: collapse; font-size: 11.5px; text-align: center; table-layout: fixed; }
.mbti-table th { background: transparent; color: var(--sub); font-weight: 500; padding: 10px 4px; border: 1px solid var(--line); letter-spacing: .05em; }
.mbti-table td { background: var(--card); padding: 10px 4px; border: 1px solid var(--line); color: var(--sub); line-height: 1.6; }
.mbti-table td strong { color: var(--ink); font-family: var(--serif); }
.mbti-table td.me { background: var(--ink); color: #d9d3c7; outline: 1px solid var(--gold); outline-offset: -4px; }
.mbti-table td.me strong { color: #d4b483; }
</style>
""", unsafe_allow_html=True)

def save_to_sheet(user_name, result_code, type_name, scores, user_answers):
    """Google Apps Script (GAS) 経由でスプレッドシートに直接書き込む"""
    
    # ⚠️ 下の "..." のところに、取得した長いURLをそのまま貼り付けてください
    url = "https://script.google.com/macros/s/AKfycbyDHVleoB8JLzDpsTM-ip-9pcF62ek-a-DEQX5LwXBmvAdl4KuX2bKISPSstgk4Xedb/exec"
    
    score_str = f"明:{scores['明']} 暗:{scores['暗']} ボ:{scores['ボ']} ツ:{scores['ツ']} 攻:{scores['攻']} 防:{scores['防']} 常:{scores['常']} 奇:{scores['奇']}"
    answer_str = " / ".join([f"Q{i+1}:{ans}" for i, ans in enumerate(user_answers)])
    
    payload = {
        "user_name": user_name if user_name else "匿名",
        "result_code": result_code,
        "type_name": type_name,
        "scores": score_str,
        "answers": answer_str
    }
    
    try:
        requests.post(url, json=payload)
    except Exception as e:
        pass

# ==========================================
# 1. 16タイプ解説データ
# ==========================================
TYPE_DESCRIPTIONS = {
    "1357": "【レインボー じゃんぼ】\n明るいボケ担当。大胆な発言も、しっかりとした計算に裏打ちされているはず。「愛され力」をコントロールする能力がある。",
    "1358": "【令和ロマン くるま】\n爆発的なテンションと予想外のユーモアで場を荒らし、盛り上げていく。計算力もありつつ、「面白い」に貪欲な姿勢もある。アウトな発言をして怒られたこと、あるんじゃない？",
    "1367": "【ネタのときのエバース佐々木】\n明るく天然なユーモアもあるが、実は初対面で自分からグイグイ行くのは苦手。抜けている雰囲気はあるが、人間関係の機微も感じ取ることができる。",
    "1368": "【ランジャタイ 国崎】\n攻撃性よりも自分の創造力のみでウケを取れる存在だが、ロジックは不明。独特の空気感があり、刺さる・刺さらないがはっきりしている。",
    "1457": "【有吉弘行】\n明るさと攻撃性を併せ持つ。本当に繊細な人間とは食い合わせが悪い。場を仕切ったり、話をまとめることもできるMCタイプ",
    "1458": "【霜降り明星　粗品】\n明るいがテンションの調節が可能なサイコパス。ワードセンスもあり、MCのように場をまとめることもできるので、あなたが起点のコミュニティがあるはず。",
    "1467": "【令和ロマン ケムリ】\nノリがよく、シンプルなワードでボケを拾ってくれる。グループの潤滑油的な存在であり、その優しさで上下から好かれる。しかし、腹を割って話すことができる人間が多いわけではない。",
    "1468": "【千鳥 ノブ】\n明るいが、ツッコミ気質なのでカウンターを狙っているタイプ。ワードセンスがあり、ツッコミが注目される人物。若干サイコパスな部分もあり、線引きをミスることも。",
    "2357": "【ハリウッドザコシショウ】\n落ち着いているが、実はボケを考え込んでいる。引き出してくれるタイプのツッコミといることで輝く。線引きがしっかりしているので、実はきちんと考えてから発言するタイプ。",
    "2358": "【真空ジェシカ 川北】\nテンションは低いが、他の追従を許さないセンスで頭角を現す。常人・奇人の線引きを持っておらず、個の感覚と頭の回転で生き抜いている。",
    "2367": "【MCのときの千鳥大吾】\nおとなしく真面目であるが、空気を読んで場を動かすことのできるタイプ。内面ではしっかりと状況を把握し、会話の種を蒔くことができる。",
    "2368": "【めぞん 吉野おいなりくん】\n静かで受け身ではあるが、発想がぶっ飛んでいる場合も多い。本人は真面目だが、他人にその感覚を理解してもらえることは多くない。",
    "2457": "【マツコ・デラックス】\nどんな場でも冷静に、的確かつ辛辣なツッコミをズバッと打ち込むリアリスト。一目置かれるブレない存在であり、カリスマ性がある。",
    "2458": "【ウエストランド井口】\n明るくないが、しっかりとひっかかりを溜め込んでいる。リミッターが解除されるととめどなく他人への攻撃が始まる。",
    "2467": "【トンツカタン 森本・ヒコロヒー】\n目立つことをするよりも、堅実に場を見て機会を伺う。常識的な感性を有しているからこそ、周りとのギャップに悩む。",
    "2468": "【真空ジェシカ ガク（ちなみに一番怖い）】\nおとなしいが、内面では独自の世界観を有する。落ち着いているので、的確なツッコミが可能だが、素直に物事を言うとなんかズレている場合もある。"
}

# ==========================================
# 2. 差分コメント
# ==========================================
DIFF_COMMENTS = {
    "明": [
        {"min_diff": 20, "text": "【かなりの主人公】明るいとか暗いとか気にしたことないんじゃないの。気にしててその明るさだったらお前は加害性のある太陽やね。"},
        {"min_diff": 10, "text": "【社交性の中にある】基本的にポジティブに振る舞うことができる。疲れることもあるだろうけど、場の雰囲気をしっかり見てテンションの出力ができるタイプなんじゃないかな。"},
        {"min_diff": 0,  "text": "【暗くは、ない】明るく振る舞うことも可能だけど、全然1人でいるときは落ち込むこともある。仲の良い人が大好きなだけ、なんじゃない？"}
    ],
    "暗": [
        {"min_diff": 20, "text": "【人間-社会性=お前（傷付いたらごめんけどこれそういうやつだからさ）】孤独・静寂といった具合ではある。落ち着いてるってわけではないよね。"},
        {"min_diff": 10, "text": "【君の色は鈍色やで】シャイで控えめ。他人は他人と割り切っているからこそ、別に他人にそこまで期待してない。"},
        {"min_diff": 0,  "text": "【内弁慶】身内にはめっちゃ喋る。昔よりも社会性が育ってきて、「内輪」みたいに話せる場が広がってきたな〜って感じ？"}
    ],
    "ボ": [
        {"min_diff": 20, "text": "【お前の担任はやりたくない】「面白い方」に行く意識が強く、人生もノリに乗ってきた感じ。自分のことを、面白いって思ってるかは置いといて、愉快な人間だろ？とは思ってる。"},
        {"min_diff": 10, "text": "【1番愛されてる】周りから可愛がられるユーモアが得意。あなたが持つ雰囲気で、笑いのハードルを下げることができる才能。"},
        {"min_diff": 0,  "text": "【思ったことはとりあえず言う】ボケベースの思考で、相手のボケにも敏感。バランス取れてるタイプ。場を回しつつウケを取りに行く姿勢もある。HRも上手くできそう。"}
    ],
    "ツ": [
        {"min_diff": 20, "text": "【なんか疲れてるでしょいつも】ひっかかり・言葉尻ハンター。アンテナ張りすぎてて疲れることも多い。気になってることばーっかり。"},
        {"min_diff": 10, "text": "【コミュニケーションにおけるリベロやね】場を見てしっかりツッコミできる。本当はもっともっと強い言葉で言いたいときもない？"},
        {"min_diff": 0,  "text": "【心の中の下書きが多いんじゃない？】心の中の下書きが多いけど送信しない。身内だとガシガシツッコんでいける。言いたいこと言える環境が好き。"}
    ],
    "攻": [
        {"min_diff": 20, "text": "【猪突猛進】場とかは気にしない。やりたいことはやりたいし言いたいことは言いたい。お前は死柄木弔だ。"},
        {"min_diff": 10, "text": "【なんか毎日忙しそう】バイタリティがある。やったことないことが好き。やることやりたいことやるべきことが多い。普通にマルチタスク失敗することもある。"},
        {"min_diff": 0,  "text": "【ちっちゃいパズルとかレゴとか好きだった？】とりあえず続けることが得意。授業も一応きちんと行けるタイプ。サブスクいっぱい入ってそう。"}
    ],
    "防": [
        {"min_diff": 20, "text": "【山山山山（防御値に振った武田信玄）】動かざること山の如し×4。大きな失敗はないから良い。だって大きな成功を求めてるわけじゃないからさ。"},
        {"min_diff": 10, "text": "【守備ってよりチキン】周囲の出方を観察できるのはお利口だけど、自分としてもチキンだな〜って思う？"},
        {"min_diff": 0,  "text": "【「まぁやるっすけど…」】受け身が基本だけど、順番が回ってきたら素直に前に立つ。自分に必要なのは勇気なのかな？それとも度胸？"}
    ],
    "常": [
        {"min_diff": 20, "text": "【一般人って普通にお前のことだからね】本当にまとも。この世にいればいるほど良いタイプ。奇人の存在も嫌いじゃないし、むしろ愉快だと思える。"},
        {"min_diff": 10, "text": "【ダメなことをしっかり分かってるから、やらない】線引きをしっかりできる人間。こだわりが強い部分もある。モラルがない人を見ると「ガッカリ」する。"},
        {"min_diff": 0,  "text": "【天然って言われない？言われなかったらごめん気にしないで】しっかりはしてるけど、ぶっ飛んだ発言も嫌いじゃない。もっと言いたいこと言いたい！"}
    ],
    "奇": [
        {"min_diff": 20, "text": "【自分のこと、別に普通とも変わってるとも思わない。】言いたいこと言ってるけど特段変だとも思わない。そのままでいてね。"},
        {"min_diff": 10, "text": "【面白かったらなんでもええねん？】人と違う視点を面白がることができるインプット重視派。もっと面白くなりたい、もっと色々考えられるようになりたい。"},
        {"min_diff": 0,  "text": "【もっと変になりたい】社交性もあるし常識人だとも思ってるけど、もっと突き抜けて変になりたい。自分のなりたい姿になるためにしていることがある。"}
    ]
}

def get_diff_comment(axis_winner, diff):
    for opt in DIFF_COMMENTS.get(axis_winner, []):
        if diff >= opt["min_diff"]:
            return opt["text"]
    return ""

# ==========================================
# 3. 質問データ（全15問）
# ==========================================
QUESTIONS_DATA = [
    {
        "question": "Q1. ユーモアにおいて最も重視する要素は？",
        "options": {
            "①文脈": {"明": 5, "暗": 8, "ボ": 3, "ツ": 7, "攻": 5, "防": 5, "常": 9, "奇": 4},
            "②意外性": {"明": 6, "暗": 6, "ボ": 7, "ツ": 4, "攻": 8, "防": 2, "常": 4, "奇": 7},
            "③ワードの強さ（攻撃性含む）": {"明": 7, "暗": 7, "ボ": 7, "ツ": 7, "攻": 8, "防": 5, "常": 5, "奇": 7},
            "④本気度（心からその言葉が出ているか）": {"明": 6, "暗": 5, "ボ": 8, "ツ": 4, "攻": 5, "防": 5, "常": 4, "奇": 7}
        }
    },
    {
        "question": "Q2. 自分の考え方や感情を表現するなら？",
        "options": {
            "①「深い」": {"明": 5, "暗": 7, "ボ": 5, "ツ": 5, "攻": 5, "防": 7, "常": 8, "奇": 5},
            "②「重い」": {"明": 3, "暗": 7, "ボ": 5, "ツ": 5, "攻": 3, "防": 7, "常": 5, "奇": 6},
            "③「さっぱり」": {"明": 8, "暗": 4, "ボ": 6, "ツ": 6, "攻": 7, "防": 4, "常": 8, "奇": 5},
            "④「ごちゃごちゃ」": {"明": 5, "暗": 7, "ボ": 7, "ツ": 4, "攻": 5, "防": 5, "常": 4, "奇": 7}
        }
    },
    {
        "question": "Q3. ピンチの場面（特にスポーツでの勝負がかかった場面）での価値観で最も近いものを教えてください",
        "options": {
            "①ピンチな場面、最も得意なプレイを狙って勝とうとする": {"明": 8, "暗": 2, "ボ": 7, "ツ": 5, "攻": 9, "防": 4, "常": 5, "奇": 8},
            "②最も堅実な流れを狙っていつも通りの流れを想像する": {"明": 7, "暗": 4, "ボ": 5, "ツ": 7, "攻": 4, "防": 8, "常": 7, "奇": 2},
            "③相手のミスを狙い、とりあえずケアレスミスをしないことを意識する": {"明": 3, "暗": 7, "ボ": 2, "ツ": 6, "攻": 3, "防": 8, "常": 6, "奇": 4},
            "④あえて何も考えない。感覚と流れに身をゆだねる。": {"明": 7, "暗": 5, "ボ": 7, "ツ": 5, "攻": 5, "防": 5, "常": 5, "奇": 8}
        }
    },
    {
        "question": "Q4. 落ち込んだらどうやって立ち直る？",
        "options": {
            "①楽しいことでストレスを発散して立ち直る": {"明": 7, "暗": 4, "ボ": 7, "ツ": 4, "攻": 7, "防": 4, "常": 6, "奇": 4},
            "②落ち込むし不貞腐れるけど、「まあそんなんよくあるしな」と思って立ち直る": {"明": 6, "暗": 6, "ボ": 6, "ツ": 6, "攻": 4, "防": 6, "常": 5, "奇": 5},
            "③一人で考え込む時間を取り、時間をかけて立ち直る": {"明": 3, "暗": 6, "ボ": 4, "ツ": 6, "攻": 4, "防": 6, "常": 6, "奇": 4},
            "④落ち込んだ原因を考え、理屈っぽく考えて半ばこじつけで気持ちを持ち直す": {"明": 6, "暗": 5, "ボ": 3, "ツ": 6, "攻": 4, "防": 6, "常": 7, "奇": 5}
        }
    },
    {
        "question": "Q5. この中で1番嫉妬する人は？",
        "options": {
            "①賢く、コロンブスの卵的な発想を連発できる人。ビジネスからクイズ的なものまで、あらゆる分野の「ひらめき」を得意とする。": {"明": 6, "暗": 5, "ボ": 4, "ツ": 7, "攻": 5, "防": 6, "常": 7, "奇": 4},
            "②言語的発想力に優れ、またその運用（説明や授業など話すこと全般）に長けている人。論理的な組み立て、説得力がずば抜けている。": {"明": 7, "暗": 5, "ボ": 6, "ツ": 6, "攻": 6, "防": 6, "常": 6, "奇": 6},
            "③文句のつけようがなく、顔が整っている人。顔だけでネットでバズってテレビ出れるレベル。": {"明": 5, "暗": 7, "ボ": 7, "ツ": 4, "攻": 7, "防": 3, "常": 4, "奇": 7},
            "④体格に加えて、身体感覚が優れている人。どんなスポーツでも、初心者の状態から3年程度練習すれば県大会上位レベルに到達する。": {"明": 7, "暗": 5, "ボ": 5, "ツ": 5, "攻": 7, "防": 4, "常": 5, "奇": 4}
        }
    },
    {
        "question": "Q6. 発狂するとき、どんな感じ？",
        "options": {
            "①大声を出す": {"明": 5, "暗": 6, "ボ": 7, "ツ": 5, "攻": 5, "防": 6, "常": 7, "奇": 5},
            "②物にあたる": {"明": 6, "暗": 5, "ボ": 5, "ツ": 7, "攻": 6, "防": 3, "常": 4, "奇": 6},
            "③人にあたる": {"明": 3, "暗": 6, "ボ": 4, "ツ": 7, "攻": 7, "防": 2, "常": 3, "奇": 8},
            "④言っちゃダメなこと言う": {"明": 4, "暗": 8, "ボ": 7, "ツ": 6, "攻": 9, "防": 7, "常": 4, "奇": 7}
        }
    },
    {
        "question": "Q7. あなたが恋愛を始めるとき、どんな感じ？",
        "options": {
            "①熱烈に惹かれ、すぐさま距離を詰めていく": {"明": 7, "暗": 6, "ボ": 6, "ツ": 5, "攻": 9, "防": 4, "常": 5, "奇": 7},
            "②想いを募らせて、機会を伺う": {"明": 5, "暗": 8, "ボ": 4, "ツ": 7, "攻": 4, "防": 8, "常": 8, "奇": 4},
            "③「3回目のデートで告白する」ことを見据えてデートを計画する": {"明": 4, "暗": 6, "ボ": 3, "ツ": 6, "攻": 3, "防": 9, "常": 6, "奇": 3},
            "④そんな経験はない": {"明": 0, "暗": 8, "ボ": 5, "ツ": 5, "攻": 5, "防": 5, "常": 5, "奇": 9}
        }
    },
    {
        "question": "Q8. 言われて気持ち良い言葉は？",
        "options": {
            "①頭が良い": {"明": 7, "暗": 8, "ボ": 4, "ツ": 8, "攻": 4, "防": 7, "常": 8, "奇": 4},
            "②仕事ができる": {"明": 6, "暗": 5, "ボ": 5, "ツ": 7, "攻": 5, "防": 6, "常": 8, "奇": 4},
            "③容姿に関する誉め言葉": {"明": 7, "暗": 8, "ボ": 4, "ツ": 7, "攻": 4, "防": 6, "常": 5, "奇": 8},
            "④面白い": {"明": 8, "暗": 6, "ボ": 8, "ツ": 7, "攻": 8, "防": 4, "常": 4, "奇": 8}
        }
    },
    {
        "question": "Q9. 好きな顔のパーツは？",
        "options": {
            "①目": {"明": 6, "暗": 5, "ボ": 5, "ツ": 7, "攻": 5, "防": 3, "常": 6, "奇": 2},
            "②鼻": {"明": 4, "暗": 7, "ボ": 4, "ツ": 6, "攻": 6, "防": 4, "常": 4, "奇": 6},
            "③唇": {"明": 6, "暗": 5, "ボ": 5, "ツ": 5, "攻": 5, "防": 4, "常": 5, "奇": 6},
            "④顎のライン": {"明": 6, "暗": 5, "ボ": 5, "ツ": 5, "攻": 5, "防": 4, "常": 4, "奇": 6}
        }
    },
    {
        "question": "Q10. 「永遠の命」を突然付与されたとき、どう思う？",
        "options": {
            "①「長生きできてラッキー」": {"明": 8, "暗": 4, "ボ": 5, "ツ": 5, "攻": 6, "防": 4, "常": 4, "奇": 6},
            "②孤独を想像し慄く": {"明": 4, "暗": 7, "ボ": 2, "ツ": 6, "攻": 2, "防": 8, "常": 8, "奇": 3},
            "③同じく永遠の命を持つ仲間を探す": {"明": 7, "暗": 5, "ボ": 7, "ツ": 4, "攻": 7, "防": 5, "常": 4, "奇": 7},
            "④永遠が「ガチ」かチャレンジする": {"明": 6, "暗": 4, "ボ": 7, "ツ": 4, "攻": 7, "防": 3, "常": 3, "奇": 7}
        }
    },
    {
        "question": "Q11. 人生のある地点に戻れるなら？",
        "options": {
            "①大失敗の直前": {"明": 4, "暗": 7, "ボ": 4, "ツ": 7, "攻": 3, "防": 8, "常": 6, "奇": 3},
            "②大成功の直後": {"明": 8, "暗": 3, "ボ": 8, "ツ": 7, "攻": 6, "防": 4, "常": 4, "奇": 7},
            "③最初から": {"明": 2, "暗": 9, "ボ": 4, "ツ": 4, "攻": 3, "防": 7, "常": 5, "奇": 6},
            "④別に戻らなくても良い": {"明": 8, "暗": 3, "ボ": 5, "ツ": 5, "攻": 5, "防": 5, "常": 4, "奇": 6}
        }
    },
    {
        "question": "Q12. 自分は人生の主人公だと思う？",
        "options": {
            "①自分の人生は自分視点でしか進まないから、自分は主人公だと思う": {"明": 4, "暗": 7, "ボ": 4, "ツ": 6, "攻": 4, "防": 8, "常": 7, "奇": 4},
            "②自分の能力的に、主人公に値すると考える": {"明": 8, "暗": 3, "ボ": 7, "ツ": 4, "攻": 7, "防": 4, "常": 4, "奇": 6},
            "③人生で報われない瞬間が多すぎて、自分を主人公だと思ったためしはない": {"明": 3, "暗": 7, "ボ": 4, "ツ": 6, "攻": 2, "防": 7, "常": 5, "奇": 4},
            "④主人公ではない気がするが、自分が納得できる主人公に出会えていないので暫定では自分は主人公だと思っている": {"明": 4, "暗": 6, "ボ": 7, "ツ": 6, "攻": 7, "防": 6, "常": 4, "奇": 7}
        }
    },
    {
        "question": "Q13. 人生で意味合いの重い受験は？",
        "options": {
            "①小学校受験": {"明": 4, "暗": 6, "ボ": 7, "ツ": 5, "攻": 4, "防": 6, "常": 3, "奇": 7},
            "②中学校受験": {"明": 5, "暗": 6, "ボ": 5, "ツ": 6, "攻": 6, "防": 5, "常": 7, "奇": 4},
            "③高校受験": {"明": 6, "暗": 3, "ボ": 5, "ツ": 5, "攻": 4, "防": 6, "常": 6, "奇": 3},
            "④大学受験": {"明": 6, "暗": 6, "ボ": 4, "ツ": 7, "攻": 5, "防": 5, "常": 8, "奇": 2}
        }
    },
    {
        "question": "Q14. 流行っているもの（ちいかわや鬼滅の刃）に対してどう思う？",
        "options": {
            "①普通に面白いから流行ってるのだと思う": {"明": 7, "暗": 4, "ボ": 6, "ツ": 4, "攻": 3, "防": 6, "常": 7, "奇": 4},
            "②過大評価されているだけだと思う": {"明": 4, "暗": 7, "ボ": 5, "ツ": 7, "攻": 6, "防": 4, "常": 6, "奇": 5},
            "③世間の感覚と自分はズレているから、自分には理解できない": {"明": 3, "暗": 7, "ボ": 4, "ツ": 6, "攻": 6, "防": 6, "常": 6, "奇": 6},
            "④時々見るけど、ガッツリ興味があるとかではない": {"明": 5, "暗": 5, "ボ": 8, "ツ": 6, "攻": 5, "防": 5, "常": 5, "奇": 6}
        }
    },
    {
        "question": "Q15. 人間関係についての価値観で、近いものを教えてください",
        "options": {
            "①多くの人間と出会い続け、網目を広げていくことを目標としている": {"明": 7, "暗": 4, "ボ": 6, "ツ": 5, "攻": 7, "防": 4, "常": 5, "奇": 5},
            "②決して広くはない人間関係の中で、感性が近い人間と喧嘩や衝突をすることなく過ごしていきたい": {"明": 4, "暗": 7, "ボ": 4, "ツ": 5, "攻": 3, "防": 7, "常": 5, "奇": 3},
            "③人間関係は何かしらのタイミングで切れてしまうことは分かっているが、それでも人と接する時間を大切にしたい": {"明": 7, "暗": 7, "ボ": 6, "ツ": 5, "攻": 6, "防": 7, "常": 5, "奇": 6},
            "④相互的に利益のある関係が何より大切であり、そういう意味では人間関係には上下があると考えている": {"明": 5, "暗": 6, "ボ": 3, "ツ": 6, "攻": 7, "防": 5, "常": 4, "奇": 6}
        }
    }
]

# ==========================================
# 4. Streamlit UI 構築
# ==========================================
TABLE_CELLS = {
    "1357": "レインボー<br>じゃんぼ", "1358": "令和ロマン<br>くるま",
    "1367": "エバース<br>佐々木（ネタ内）", "1368": "ランジャタイ<br>国崎",
    "1457": "有吉弘行", "1458": "霜降り明星<br>粗品",
    "1467": "令和ロマン<br>ケムリ", "1468": "千鳥<br>ノブ",
    "2357": "ハリウッド<br>ザコシショウ", "2358": "真空ジェシカ<br>川北",
    "2367": "千鳥<br>大吾(MC)", "2368": "めぞん<br>吉野",
    "2457": "マツコ<br>デラックス", "2458": "ウエストランド<br>井口",
    "2467": "トンツカタン<br>森本<br>ヒコロヒー", "2468": "真空ジェシカ<br>ガク",
}

def build_type_table(my_code=None):
    cols = [("57", "攻撃的な常人"), ("58", "攻撃的な奇人"), ("67", "防御的な常人"), ("68", "防御的な奇人")]
    rows = [("13", "明るいボケ"), ("14", "明るいツッコミ"), ("23", "暗いボケ"), ("24", "暗いツッコミ")]
    head = "".join(f"<th>{n}<br>({c})</th>" for c, n in cols)
    body = ""
    for rc, rn in rows:
        cells = ""
        for cc, _ in cols:
            code = rc + cc
            cls = ' class="me"' if code == my_code else ""
            cells += f"<td{cls}><strong>【{code}】</strong><br>{TABLE_CELLS[code]}</td>"
        body += f"<tr><th>{rn}<br>({rc})</th>{cells}</tr>"
    return f'<table class="mbti-table"><thead><tr><th></th>{head}</tr></thead><tbody>{body}</tbody></table>'

def axis_bar_html(title, left_label, right_label, left_pct):
    right_pct = 100 - left_pct
    return (
        f'<div class="axis"><div class="axis-title">{title}</div>'
        f'<div class="axis-head"><span>{left_label} <b>{left_pct}%</b></span>'
        f'<span><b>{right_pct}%</b> {right_label}</span></div>'
        f'<div class="axis-track"><div class="axis-fill" style="width:{left_pct}%"></div></div></div>'
    )

# ---- ヒーロー ----
st.markdown(
    '<div class="hero">'
    '<span class="hero-badge">PERSONALITY TEST</span>'
    '<h1>偽MBTI<br>性格診断</h1>'
    '<div class="hero-by">by 増田拓真</div>'
    '<div class="hero-note">※とんでもない結果が出たからといって、あなたの人格の素晴らしさは揺るがない。<br>これからも増田拓真をよろしく。</div>'
    '</div>',
    unsafe_allow_html=True,
)
st.write("")

user_name = st.text_input("👤 ニックネーム / お名前", placeholder="例: たくま、匿名希望 など")
st.write("")

user_answers = []
with st.form("diagnosis_form"):
    for idx, q_info in enumerate(QUESTIONS_DATA):
        # "Q1. ○○" を番号バッジと本文に分ける
        q_no, _, q_body = q_info["question"].partition(". ")
        with st.container(border=True):
            st.markdown(
                f'<span class="q-no">{escape(q_no)} / {len(QUESTIONS_DATA)}</span>'
                f'<div class="q-text">{escape(q_body)}</div>',
                unsafe_allow_html=True,
            )
            ans = st.radio(
                label="選択肢",
                options=list(q_info["options"].keys()),
                index=None,
                key=f"q_{idx}",
                label_visibility="collapsed",
            )
        user_answers.append(ans)

    submitted = st.form_submit_button("診断結果を判定する 🚀", use_container_width=True)

if submitted:
    if None in user_answers:
        st.error("⚠️ 未回答の質問があります。すべての質問に答えてから判定してください！")
    else:
        scores = {"明": 0, "暗": 0, "ボ": 0, "ツ": 0, "攻": 0, "防": 0, "常": 0, "奇": 0}
        for i, answer in enumerate(user_answers):
            for axis, val in QUESTIONS_DATA[i]["options"].get(answer, {}).items():
                scores[axis] += val

        win_1 = "明" if scores["明"] >= scores["暗"] else "暗"
        diff_1 = abs(scores["明"] - scores["暗"])
        win_2 = "ボ" if scores["ボ"] >= scores["ツ"] else "ツ"
        diff_2 = abs(scores["ボ"] - scores["ツ"])
        win_3 = "攻" if scores["攻"] >= scores["防"] else "防"
        diff_3 = abs(scores["攻"] - scores["防"])
        win_4 = "常" if scores["常"] >= scores["奇"] else "奇"
        diff_4 = abs(scores["常"] - scores["奇"])

        result_code = (
            ("1" if win_1 == "明" else "2")
            + ("3" if win_2 == "ボ" else "4")
            + ("5" if win_3 == "攻" else "6")
            + ("7" if win_4 == "常" else "8")
        )
        description = TYPE_DESCRIPTIONS.get(result_code, "【不明】\n解説が見つかりませんでした。")
        type_name = description.split("】")[0].replace("【", "")
        type_body = description.split("】")[1].strip()

        def to_pct(a, b):
            return max(0, min(100, 50 + int((scores[a] - scores[b]) * 1.5)))

        pct_m = to_pct("明", "暗")
        pct_b = to_pct("ボ", "ツ")
        pct_k = to_pct("攻", "防")
        pct_j = to_pct("常", "奇")

        save_to_sheet(user_name, result_code, type_name, scores, user_answers)

        display_name = f"{user_name} さん" if user_name else "あなた"

        # ---- 結果カード ----
        st.markdown(
            f'<div class="result-card">'
            f'<div class="result-label">{escape(display_name)} の性格コードは、、、</div>'
            f'<div class="result-code">{result_code}</div>'
            f'<div class="result-type">{escape(type_name)}</div>'
            f'<div class="result-desc">{escape(type_body).replace(chr(10), "<br>")}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        # ---- 4軸ステータス ----
        st.markdown('<div class="sec-title">4軸ステータス比率</div>', unsafe_allow_html=True)
        st.markdown(
            axis_bar_html("明暗軸", "根明", "根暗", pct_m)
            + axis_bar_html("ボツ軸", "ボケ", "ツッコミ", pct_b)
            + axis_bar_html("攻防軸", "攻撃", "防御", pct_k)
            + axis_bar_html("常奇軸", "常人", "奇人", pct_j),
            unsafe_allow_html=True,
        )

        # ---- プロファイリング ----
        st.markdown('<div class="sec-title">プロファイリング分析</div>', unsafe_allow_html=True)
        profs = [
            ("明暗", get_diff_comment(win_1, diff_1)),
            ("ボツ", get_diff_comment(win_2, diff_2)),
            ("攻防", get_diff_comment(win_3, diff_3)),
            ("常奇", get_diff_comment(win_4, diff_4)),
        ]
        st.markdown(
            "".join(
                f'<div class="prof"><div class="prof-tag">{tag}</div>'
                f'<div class="prof-text">{escape(text)}</div></div>'
                for tag, text in profs
            ),
            unsafe_allow_html=True,
        )

        # ---- 16タイプ早見表（自分のタイプが光る） ----
        st.markdown('<div class="sec-title">16タイプ分布早見表</div>', unsafe_allow_html=True)
        st.markdown(build_type_table(result_code), unsafe_allow_html=True)
