"""Build Windows resources from the same workbench client as Linux."""

import shutil
from pathlib import Path

root = Path(__file__).resolve().parent
out = root / "ui"
out.mkdir(exist_ok=True)
common = root.parent / "workbench"


def src(name):
    return (root / name).read_text()


def shared(name):
    return (common / name).read_text()


html = shared("index.html")
html = (
    html[: html.index('<section id="gate">')]
    + src("gate.html")
    + html[html.index('<div id="app"') :]
)
html = html.replace("网页不批准额外权限", "此客户端不批准额外权限")
js = shared("app.js").replace("请在桌面版选择账号", "请在工作站选择账号")
js = js.replace("?'私有工作站':'本机'", "?'Linux · 私有工作站':'已关联工作站'")
js = js.replace(
    "  readOnly=pairing.scope",
    """  $('logout').textContent=pairing.kind==='standalone'?'切换电脑':'断开关联';
  readOnly=pairing.scope""",
)
js = (
    js[: js.index("async function api(")] + src("bridge.js") + js[js.index("function controls()") :]
)
js = js.replace(
    "if(token)init().catch(e=>$('err').textContent=e.message);",
    "if(token)init().catch(async e=>{if(token){try{await api('logout')}catch{}}disconnect(e.message)});",
)
js = js.replace(
    "}catch(err){$('err').textContent=err.message}",
    """}catch(err){
    if(token){try{await api('logout')}catch{}store.clear();token=''}
    $('err').textContent=err.message;
  }""",
)
(out / "index.html").write_text(html)
(out / "app.js").write_text(js)
(out / "style.css").write_text(shared("style.css") + "\n" + src("desktop.css"))
(out / "brand.svg").unlink(missing_ok=True)
shutil.copyfile(common / "brand.png", out / "brand.png")
