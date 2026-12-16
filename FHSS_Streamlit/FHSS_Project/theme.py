"""theme.py (Member 4) - the first 'day' look: palette, Streamlit CSS, plot style."""
import matplotlib.pyplot as plt

P = dict(bg="#f6efe0", card="#fffaf0", edge="#e4d8bd", text="#3d4f4b", dark="#2c4642", lime="#8fcf6a",
         sky="#4aa3d8", teal="#5aa392", gold="#e6c84e", coral="#e8736b", violet="#9b6bc0")
FONTS = "https://fonts.googleapis.com/css2?family=Fredoka:wght@400;500;600&display=swap"
SANS = "'Fredoka',system-ui,sans-serif"


def apply_plot_style():
    plt.rcParams.update({
        "figure.facecolor": P["card"], "axes.facecolor": P["card"], "savefig.facecolor": P["card"],
        "axes.edgecolor": P["edge"], "axes.labelcolor": P["text"], "text.color": P["text"],
        "xtick.color": P["text"], "ytick.color": P["text"], "grid.color": "#efe6cf",
        "axes.prop_cycle": plt.cycler(color=[P["teal"], P["sky"], P["gold"], P["coral"]]),
        "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 3,
        "axes.titleweight": "bold", "axes.titlecolor": P["dark"],
        "legend.facecolor": P["card"], "legend.edgecolor": P["edge"], "legend.labelcolor": P["text"],
    })


def _c(s):
    for k, v in {**P, "FONTS": FONTS, "SANS": SANS}.items():
        s = s.replace("@" + k + "@", v)
    return s


# our own HTML pieces (chips, cards, rows...) - same classes as the HTML studio
COMPONENTS = _c("""
.fh,.fh *{box-sizing:border-box;font-family:@SANS@;color:@text@}
.topbar{display:flex;gap:10px;flex-wrap:wrap;background:@card@;border:2px solid @edge@;border-radius:999px;padding:8px 12px;box-shadow:0 4px 0 @edge@;align-items:center}
.chip{display:flex;align-items:center;gap:8px;background:@bg@;border-radius:999px;padding:6px 14px 6px 6px;font-weight:500}
.chip i{font-style:normal;width:24px;height:24px;border-radius:50%;display:grid;place-items:center;background:@sky@}
.chip i svg{width:14px;height:14px;stroke:#fff;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.chip.ok i{background:@teal@} .chip.bad i{background:@coral@} .chip.vio i{background:@violet@}
.fh .glass{margin-bottom:14px}
.glass{background:@card@;border:2px solid @edge@;border-radius:22px;padding:14px 18px;box-shadow:0 4px 0 @edge@}
.lqh{display:flex;justify-content:space-between;font-weight:500;margin-bottom:8px}.lqh b{font-weight:600;font-size:20px;color:@dark@}
.lq{height:16px;border-radius:999px;background:@bg@;border:2px solid @edge@;overflow:hidden}
.lq i{display:block;height:100%;border-radius:999px;background:linear-gradient(90deg,@coral@,@gold@,@lime@)}
.rw{display:flex;align-items:center;gap:12px;background:@card@;border:2px solid @edge@;border-radius:16px;padding:10px 14px;margin-bottom:8px;font-weight:500}
.rw.sel{background:@lime@;border-color:#6fb24a}.rw.sel .nm{color:@dark@}
.rw .ic{width:34px;height:34px;border-radius:10px;background:@bg@;display:grid;place-items:center;color:@teal@}
.rw .ic.jm{color:@coral@} .rw .ic svg{width:19px;height:19px;stroke:currentColor;fill:none;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
.rw .nm{flex:1}.rw .ber{background:@gold@;color:@dark@;border-radius:10px;padding:3px 12px;font-weight:600}
.detail{position:relative;margin-top:16px}.detail h4{margin:0 0 6px;color:@dark@;font-weight:600;font-size:20px}.detail p{margin:0;line-height:1.5}
.detail .tg{position:absolute;right:14px;top:-12px;background:@sky@;color:#fff;border-radius:10px;padding:2px 12px;font-weight:600}
.info{display:inline-grid;place-items:center;width:20px;height:20px;border-radius:50%;background:@teal@;color:#fff !important;font-size:12px;font-weight:600;cursor:help;position:relative;margin-left:6px}
.info:hover::after{content:attr(data-tip);position:absolute;left:26px;top:-6px;width:220px;background:@dark@;color:#fff;padding:8px 10px;border-radius:10px;font-weight:400;line-height:1.4;z-index:60}
""")

CSS = _c("""<style>
@import url('@FONTS@');
.stApp,.stApp *{font-family:@SANS@}
.stApp{color:@text@}
.material-symbols-rounded,[data-testid="stIconMaterial"]{font-family:'Material Symbols Rounded' !important}
.block-container{padding-top:1.4rem;max-width:1100px}
h1,h2,h3,h4{color:@dark@ !important;font-weight:600}
[data-testid="stSidebar"]{background:@card@;border-right:2px solid @edge@}
[data-testid="stSidebar"] label p{font-size:14px !important;font-weight:500;color:@text@ !important}
[data-testid="stSidebar"] [data-baseweb="slider"] div[role="slider"]{background:@teal@;border-color:@teal@}
.stDownloadButton>button{border-radius:14px;border:0;border-bottom:4px solid #3f8272;background:@teal@;color:#fff;font-weight:600;font-size:15px;padding:.3rem 1rem}
.stDownloadButton>button:hover{background:@lime@;border-bottom-color:#6fb24a}.stDownloadButton>button:hover *{color:@dark@}
[data-testid="stDecoration"]{display:none}
.stButton>button{border-radius:18px;border:0;border-bottom:5px solid #2f7fb0;background:@sky@;color:#fff;padding:.5rem 1.4rem;font-weight:600;font-size:16px;transition:.1s}
.stButton>button *,.stDownloadButton>button *{color:#fff}
.stButton>button:hover{background:@lime@;border-bottom-color:#6fb24a;color:@dark@}.stButton>button:hover *{color:@dark@}
.stButton>button:active{transform:translateY(4px);border-bottom-width:1px}
.st-key-nav{background:@card@;border:2px solid @edge@;border-radius:24px;padding:6px 10px;box-shadow:0 4px 0 @edge@;margin-bottom:6px}
.st-key-nav .stButton>button{background:transparent;border:0;box-shadow:none;border-radius:16px;font-weight:500;padding:.35rem 1rem}
.st-key-nav .stButton>button *{color:@text@}
.st-key-nav .stButton>button:hover{background:@bg@}
.st-key-nav .stButton>button[kind="primary"],.st-key-nav .stButton>button[data-testid="stBaseButton-primary"]{background:@lime@;border-bottom:0}
.st-key-nav .stButton>button[kind="primary"] *{color:@dark@}
[data-testid="stMetric"]{background:@card@;border:2px solid @edge@;border-radius:20px;padding:14px 20px;box-shadow:0 4px 0 @edge@}
[data-testid="stMetricLabel"] p{font-size:14px;color:@text@}
[data-testid="stMetricValue"]{font-weight:600;color:@teal@;font-size:34px}
[data-testid="stMetric"]{margin-bottom:6px}
.stApp [data-testid="stSidebar"] [data-testid="stSliderThumbValue"],.stApp [data-testid="stSidebar"] [data-testid="stSliderTickBarMin"],.stApp [data-testid="stSidebar"] [data-testid="stSliderTickBarMax"]{color:@teal@;font-weight:600}
button[data-variant="segmented_control"],button[data-variant="pills"]{border-radius:14px !important;border:2px solid @edge@ !important;background:@bg@ !important;margin-right:4px;color:@text@ !important;font-weight:500;min-height:0;padding:2px 13px}
button[data-variant="segmented_control"] *,button[data-variant="pills"] *{color:@text@ !important;font-size:14px}
button[data-variant="segmented_control"]:hover,button[data-variant="segmented_control"][aria-checked="true"],button[data-variant="segmented_control"][aria-pressed="true"],button[data-variant="pills"]:hover,button[data-variant="pills"][aria-checked="true"]{background:@lime@ !important;border-color:#6fb24a !important}
button[data-variant="segmented_control"]:hover *,button[data-variant="segmented_control"][aria-checked="true"] *,button[data-variant="segmented_control"][aria-pressed="true"] *,button[data-variant="pills"]:hover *,button[data-variant="pills"][aria-checked="true"] *{color:@dark@ !important}
[data-testid="stRadio"] label p{color:@dark@;font-weight:500}
.stPyplot img,[data-testid="stImage"] img{border-radius:20px;border:2px solid @edge@}
[data-testid="stMain"] [data-testid="stCaptionContainer"]{opacity:1 !important;background:@card@;border:2px solid @edge@;border-radius:14px;padding:6px 14px;display:inline-block}
[data-testid="stCaptionContainer"] p{color:@dark@;font-size:14px}
.ring{position:fixed;border:2px solid @teal@;border-radius:50%;pointer-events:none;width:12px;height:12px;transform:translate(-50%,-50%);animation:rp .95s ease-out forwards;z-index:9999}
@keyframes rp{to{width:170px;height:170px;opacity:0}}
""" + COMPONENTS + "</style>")

HOME_CSS = _c("""<style>
.ttl{margin:1vh 0 14px}.ttl h1{font-size:clamp(44px,6vw,72px) !important;line-height:1 !important;margin:1vh 0 0;padding:0;color:@dark@;text-shadow:0 4px 0 @card@,0 0 18px @card@}
.ttl h1 em{color:@teal@;font-style:normal}
.ttl .q{font-size:22px;font-weight:500;margin:14px 0 6px;text-shadow:0 2px 0 @card@}
.ttl p{font-size:16px;line-height:1.5;margin:6px 0 0;max-width:430px;text-shadow:0 2px 0 @card@}
.ttl > span{display:inline-block;margin:14px 0 6px;background:@gold@;color:@dark@;border-radius:10px;padding:3px 14px;font-size:14px;font-weight:600}
.or{margin:14px 4px 8px;font-weight:600;color:@dark@;text-shadow:0 2px 0 @card@}
.st-key-play .stButton>button{width:100%;min-height:62px;font-size:24px;font-weight:500;background:@card@;color:#3f8272;border:5px solid @teal@;border-bottom-width:9px;border-radius:30px;box-shadow:0 8px 18px rgba(44,70,66,.25)}
.st-key-play .stButton>button *{color:#3f8272}
.st-key-play .stButton>button p{font-size:24px !important;font-weight:500}
.st-key-cards .stButton>button p{font-size:17px !important;font-weight:500}
.st-key-play .stButton>button:hover,.st-key-cards .stButton>button:hover{background:@lime@;border-color:#6fb24a}
.st-key-play .stButton>button:hover *,.st-key-cards .stButton>button:hover *{color:@dark@}
.st-key-cards .stButton>button{width:100%;min-height:54px;font-size:17px;font-weight:500;justify-content:flex-start;background:@card@;border:4px solid #7fb6a6;border-bottom-width:7px;border-radius:30px;box-shadow:0 8px 18px rgba(44,70,66,.2)}
.st-key-cards .stButton>button *{color:@dark@}
</style>""")
