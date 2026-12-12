"""Create standalone rehearsal and website demonstration scripts."""
from pathlib import Path
import json,html,base64

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'submission'
CSS='''body{max-width:980px;margin:36px auto;padding:0 28px;color:#202632;font:18px/1.9 "Times New Roman",SimSun,serif;background:#f5f6f8}article{background:#fff;padding:40px}h1,h2,h3{font-family:"Microsoft YaHei",SimHei,sans-serif;color:#a62d36}h1{font-size:30px}h2{font-size:24px;break-after:avoid}p{margin:16px 0}.cue{background:#f4f5f7;padding:14px 18px;font-family:"Microsoft YaHei",sans-serif;font-size:16px}.time{color:#a62d36;font-weight:bold}.speech{text-indent:2em;text-align:justify}img{width:100%;height:auto;border:1px solid #d9dde4}table{width:100%;border-collapse:collapse;font-size:16px}th,td{padding:10px;border:1px solid #d9dde4;text-align:left}a{color:#a62d36}@media print{body{margin:0;padding:0;background:white;font-size:12pt}article{padding:0}img{max-height:145mm;object-fit:contain}h2{break-before:auto}p{orphans:3;widows:3}.cue{break-inside:avoid}@page{size:A4;margin:18mm}}'''

def clock(n):return f'{n//60:02d}:{n%60:02d}'
def image(name):
    raw=(ROOT/'assets/presentation-screenshots'/f'{name}.png').read_bytes()
    return f'<img alt="网站实际运行截图 {name}" src="data:image/png;base64,{base64.b64encode(raw).decode()}">'
def save(title,name,body):
    (OUT/name).write_text(f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title><style>{CSS}</style><article><h1>{title}</h1>{body}</article></html>',encoding='utf-8')

def main():
    content=json.loads((ROOT/'scripts/presentation_content.json').read_text(encoding='utf-8'))
    intro='''<p>李晴　202400702062　深圳技术大学</p><div class="cue">PPT完整讲述目标为15分钟，网站实操另计约5分钟。时间包含指图、换页和停顿，语速按约220至260汉字/分钟估计，请至少彩排一次，以本人实际速度调整。备注中只朗读“照读正文”。“计时提示”“操作提示”“Sources”用于自己查看，不朗读。</div><p>PowerPoint普通视图下点击底部“备注”，或进入“视图→备注页”即可查看讲稿。演示时使用“幻灯片放映→使用演示者视图”，观众显示器只放幻灯片，本机显示备注。单屏彩排可按Alt+F5打开演示者视图。此处另附相同正文，方便打印和练习。</p>'''
    elapsed=0;body=intro;md=['# PPT逐页讲稿（约15分钟）','',content['timing_basis'],'','只朗读照读正文，操作提示和Sources不读。','']
    for i,s in enumerate(content['slides'],1):
        timing=f'{clock(elapsed)}—{clock(elapsed+s["seconds"])}（{s["seconds"]}秒）'
        body+=f'<h2>第{i}页　{html.escape(s["title"])}</h2><p class="time">{timing}</p><p class="speech">{html.escape(s["speech"])}</p><div class="cue">不朗读：{html.escape(s["action"])}</div>'
        md.extend([f'## 第{i}页 {s["title"]}',f'目标时间：{timing}','',s['speech'],'',f'【不朗读】{s["action"]}',''])
        elapsed+=s['seconds']
    body+='''<h2>如果老师要求PPT和网站合计15分钟</h2><p>采用PPT10分钟＋网站5分钟。PPT各页目标秒数依次为：25、40、55、45、55、50、65、70、35、75、45、40，合计600秒。每页保留开头与核心结论，删去实现细节和重复限定。第11页只讲演示顺序，立即切换网站，按另附5分钟稿操作。网站演示结束后返回第12页致谢。完整15分钟讲稿适合PPT单独汇报，不需要为了凑时长逐字重复。</p>'''
    save('Nasdaq Lens 汇报逐页讲稿（15分钟）','202400702062-李晴-PPT逐页讲稿-15分钟.html',body)
    (OUT/'PPT逐页讲稿-15分钟.md').write_text('\n'.join(md),encoding='utf-8')
    steps=[
      (0,35,'打开网站并确认研究范围','打开 http://127.0.0.1:8501。数据模式为“研究数据”，股票池保留默认，区间为2023-01-03至2025-12-31，勾选“仅使用区间内日期完整样本”。','接下来演示网站。左侧可以设置股票池和分析日期，我现在使用二零二三年至二零二五年的共同区间，并保留日期完整样本。这里显示六十三只股票。页面也提示行情是部分覆盖，这样用户可以先了解数据范围，再解释后面的图表。','overview'),
      (35,85,'市场概览：比较走势与风险','点击顶部“市场概览”。向下滚动，展示累计收益、右侧收益排名及下方风险收益散点。鼠标在一条曲线上短暂停留，再移开。保留默认比较股票即可。','市场概览把几只股票统一到同一起点，便于比较累计收益。鼠标悬停可以看到日期和数值，旁边是本次样本的收益排名。继续向下，可以看到行业分布和风险收益散点。这里希望展示的是多角度比较，排名靠前只说明这段历史区间的收益较高，还需要结合波动和回撤。','cumulative'),
      (85,145,'个股分析：看苹果K线与回撤','点击“个股分析”。下拉“个股”，确认AAPL。展示K线，然后缓慢向下滚动到“20日滚动年化波动”和“相对窗口内历史高点的回撤”。','这里选择苹果。上方K线采用原始价格，叠加二十日均线。下方还有成交量、日收益分布和月收益热力图。现在看滚动波动和回撤：波动表示近期价格变化是否剧烈，回撤表示距离窗口内此前高点下降了多少。两者关注不同风险，不能互相替代。页面中的收益和回撤采用前复权价格计算。','stock'),
      (145,195,'风险聚类：把K切换到2','点击“风险聚类”。将“分组数量K”滑块拖到最左侧2。等待轮廓系数显示0.489，再向下展示散点图和K值比较曲线。','这一页用收益、波动和最大回撤进行标准化聚类。我把分组数量切换到二，轮廓系数约为零点四八九。颜色表示分组，点大小表示最大回撤幅度。用户可以调整K值，观察分布和分组质量如何变化。分组只是当前历史窗口的相似性描述，组一和组二没有优劣顺序。','cluster'),
      (195,265,'中文问数：相关性与波动率','点击“智能问数”。在“你的问题”输入“与苹果近一年相关性最高的前5只股票”，点“分析问题”。结果出现后展开“查看解析条件和计算口径”，演示“下载本次结果CSV”。再输入“比较苹果和微软近三个月的波动率”，再次点分析，展示曲线。','接下来直接用中文提问。第一个问题查询与苹果相关性最高的股票。结果给出了排名、图表和数据，相关性按日收益计算，并剔除苹果自身。展开这里可以核查日期和参数，也可以下载CSV。再输入第二个问题，系统会返回苹果和微软的滚动波动率曲线。近一年、近三个月都以左侧结束日为基准。当前采用规则解析，对支持范围内的问题执行固定计算。','query-result'),
      (265,300,'来源核查与结束','点击“数据与口径”。展示各股票覆盖情况，展开“查看原始采集清单与请求来源”。如有余时，点“导出当前分析指标”。最后返回PPT第12页。','最后查看数据来源。这里可以看到行情提供方、各证券覆盖日期和采集清单，也可以导出当前分析指标。网站随提交包附带真实缓存，安装依赖后可以离线展示。整个演示从确定研究范围开始，到图表、模型和中文查询，最后回到数据依据，形成一个可以复核的分析流程。','provenance')
    ]
    body='''<p>李晴　202400702062　深圳技术大学</p><div class="cue">目标5分钟，包含点击、输入、等待与讲解。灰色框为操作提示，不朗读；正文可以照读。建议把这份稿子放在手机或打印纸上，浏览器单独展示给观众。</div><h2>演示前准备</h2><ol><li>提前启动程序并打开 <a href="http://127.0.0.1:8501">本地网站</a>。如果服务尚未启动，用PowerShell进入程序目录，运行 .\运行系统.ps1。首次安装依赖需网络，现场不要重新下载行情。</li><li>保持研究数据、全区间和完整样本筛选，确认顶部显示63只、75.7%、34.2%、−35.1%。如果数字不同，先检查日期和股票池，不要照读旧数字。</li><li>提前试跑两条中文问题，确认结果可显示；另开一页用于演示，停在市场概览顶部。浏览器缩放建议100%，使用最大化窗口。</li><li>把两条问题复制到记事本备用。演示时不要点击股票池中的清空按钮，也不要现场更换数据源。</li></ol>'''
    for start,end,title,action,speech,shot in steps:
        body+=f'<h2>{clock(start)}—{clock(end)}　{title}</h2><div class="cue">操作：{html.escape(action)}</div><p class="speech">{html.escape(speech)}</p><details><summary>展开查看对应真实截图</summary>{image(shot)}</details>'
    body+='''<h2>现场卡顿时怎样衔接</h2><p>页面等待超过五秒，可以说：“这里读取的是本地缓存，我先结合实际运行截图说明结果。”随后切回PPT对应页继续。不要反复点击分析按钮。出现空图时先检查日期、股票池和输入是否与稿子一致。</p><p>如果老师只给三分钟展示，保留研究范围20秒、个股40秒、聚类40秒、第一条中文问数60秒和来源20秒，省略第二条问题与CSV下载。</p><h2>两条问题原文</h2><p class="cue">与苹果近一年相关性最高的前5只股票<br>比较苹果和微软近三个月的波动率</p>'''
    save('Nasdaq Lens 网站功能演示稿（5分钟）','202400702062-李晴-网站功能演示稿.html',body)
    (OUT/'网站功能演示稿.md').write_text('# 网站功能演示稿（约5分钟）\n\n'+ '\n\n'.join(f'## {clock(a)}—{clock(b)} {t}\n\n【操作，不朗读】{o}\n\n{v}' for a,b,t,o,v,_ in steps),encoding='utf-8')
    print(f'Created slide-by-slide script: {elapsed} seconds; website demonstration: 300 seconds')

if __name__=='__main__':main()
